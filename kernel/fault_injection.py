"""
kernel/fault_injection.py — Volume 20 : Survie multi-agents.

Résister aux pannes d'interaction (principale cause d'échec en production) :

  - FaultInjector            : outil de TEST — simule des pannes d'agents
                               (agent muet, réponse corrompue, agent lent,
                               exception simulée). Chaque injection est
                               ENREGISTRÉE (id) et DÉSACTIVABLE.
  - run_with_fault_tolerance : exécute un workflow avec les pannes injectées ;
                               tout échec d'agent déclenche le filet de
                               sécurité on_agent_failure(agent, error)
                               (défaut : log + continue — Trust=0).
  - safe_run                 : filet de sécurité borné — capture et COMPTE
                               les échecs d'agents ; au-delà de max_faults →
                               abandon propre {ok: False, faults, reason}.
  - run_isolated             : isolation — un agent qui boucle ne bloque pas
                               les autres (thread + timeout ; au délai →
                               {ok: False, error: 'timeout'}).
  - incident_report          : rapport post-incident {cause, impact, correctif}.

Contrats (norme Gaia) :
- AUCUN chemin/port/IP en dur — module autonome, aucune config requise.
- Trust=0 : le filet de sécurité ne remplace jamais une décision humaine ;
  en cas de doute il abandonne proprement avec un rapport, il ne force pas.
- Un agent ne doit JAMAIS tuer le workflow : toute exception d'agent est
  capturée, comptée, rapportée — le workflow continue tant que le budget
  de pannes le permet.
- Ce module est un outil de test et de survie : il ne modifie aucun agent.
"""

import logging
import threading
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Callable, Optional

log = logging.getLogger("gaia.fault")

# ── Types de pannes injectables ─────────────────────────────────
FAULT_MUTE = "mute"        # agent muet : réponse vide (None), sans crash
FAULT_CORRUPT = "corrupt"  # réponse corrompue par corruption_fn
FAULT_TIMEOUT = "timeout"  # agent lent : délai ajouté → timeout possible
FAULT_RAISE = "raise"      # agent qui lève une exception (panne simulée)

_CAUSE = {
    FAULT_MUTE: "agent muet (aucune réponse)",
    FAULT_CORRUPT: "réponse corrompue (validation échouée)",
    FAULT_TIMEOUT: "délai dépassé (agent trop lent)",
    FAULT_RAISE: "exception levée par l'agent",
}
_IMPACT = {
    FAULT_MUTE: "résultat manquant — sous-tâche incomplète",
    FAULT_CORRUPT: "données inutilisables — résultat faussé",
    FAULT_TIMEOUT: "blocage partiel du workflow — attente dépassée",
    FAULT_RAISE: "échec de l'appel — sous-tâche perdue",
}
_CORRECTIF = {
    FAULT_MUTE: "re-demander la réponse / re-planifier la sous-tâche",
    FAULT_CORRUPT: "re-valider les entrées / rejouer l'appel / schéma de sortie",
    FAULT_TIMEOUT: "augmenter le timeout / isoler l'agent / paralléliser",
    FAULT_RAISE: "corriger l'agent / rejouer l'appel / filet de sécurité",
}


@dataclass
class InjectedFault:
    """Une panne injectée — enregistrée (id) et désactivable (active=False)."""

    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    agent: str = ""
    kind: str = FAULT_RAISE
    fn: Optional[Callable] = None   # corruption_fn (kind 'corrupt')
    delay: float = 0.0              # secondes (kind 'timeout')
    error: str = ""                 # message (kind 'raise')
    active: bool = True
    triggered_at: float = 0.0

    def to_dict(self) -> dict:
        return {
            "id": self.id, "agent": self.agent, "kind": self.kind,
            "delay": self.delay, "error": self.error,
            "active": self.active,
            "triggered_at": round(self.triggered_at, 3) if self.triggered_at else 0.0,
        }


class FaultInjector:
    """Injecteur de pannes (outil de TEST, Volume 20).

    Usage :
        inj = FaultInjector()
        inj.mute_agent("alpha")                          # agent muet → None
        inj.corrupt_response("beta", lambda r: r + "X")  # réponse corrompue
        inj.timeout_agent("gamma", delay=5.0)            # agent lent
        inj.fail_agent("delta", "panne simulée")         # exception simulée
        inj.deactivate(fault_id) / inj.clear()           # désactivation
        inj.wrap("alpha", fn)                            # agent enveloppé
    Chaque injection est enregistrée et désactivable ; les déclenchements
    sont consultables via triggered().
    """

    def __init__(self, faults: Optional[list] = None):
        self._faults: dict[str, InjectedFault] = {}
        self._lock = threading.Lock()
        for f in faults or []:
            self.add(f)

    # ── Enregistrement ──────────────────────────────────────────

    def _register(self, agent: str, kind: str, **kw) -> str:
        f = InjectedFault(agent=agent, kind=kind, **kw)
        with self._lock:
            self._faults[f.id] = f
        return f.id

    def mute_agent(self, agent: str) -> str:
        """Agent muet : ses appels retournent None (silence) sans crash."""
        return self._register(agent, FAULT_MUTE)

    def corrupt_response(self, agent: str, corruption_fn: Callable) -> str:
        """Réponse corrompue : le résultat passe par corruption_fn."""
        return self._register(agent, FAULT_CORRUPT, fn=corruption_fn)

    def timeout_agent(self, agent: str, delay: float = 5.0) -> str:
        """Agent lent : ajoute `delay` secondes à chaque appel (→ timeout)."""
        return self._register(agent, FAULT_TIMEOUT, delay=max(0.0, float(delay)))

    def fail_agent(self, agent: str, error: str = "panne simulée") -> str:
        """Agent en panne : ses appels lèvent une exception simulée."""
        return self._register(agent, FAULT_RAISE, error=error)

    def add(self, fault: Any) -> str:
        """Importe une panne depuis un dict {agent, kind, fn?, delay?, error?}
        ou un InjectedFault — format accepté par run_with_fault_tolerance."""
        if isinstance(fault, InjectedFault):
            with self._lock:
                self._faults[fault.id] = fault
            return fault.id
        d = dict(fault or {})
        return self._register(
            d.get("agent", ""),
            d.get("kind", FAULT_RAISE),
            fn=d.get("fn"), delay=d.get("delay", 0.0),
            error=d.get("error", "panne simulée"),
        )

    def deactivate(self, fault_id: str) -> bool:
        """Désactive une injection (elle reste enregistrée). True si trouvée."""
        with self._lock:
            f = self._faults.get(fault_id)
            if f is None:
                return False
            f.active = False
            return True

    def clear(self) -> int:
        """Désenregistre toutes les injections. Retourne le nombre retiré."""
        with self._lock:
            n = len(self._faults)
            self._faults.clear()
        return n

    def active(self) -> list[dict]:
        with self._lock:
            return [f.to_dict() for f in self._faults.values() if f.active]

    def triggered(self) -> list[dict]:
        with self._lock:
            return [f.to_dict() for f in self._faults.values() if f.triggered_at]

    # ── Application ─────────────────────────────────────────────

    def _find(self, agent: str) -> Optional[InjectedFault]:
        with self._lock:
            for f in self._faults.values():
                if f.active and f.agent == agent:
                    return f
        return None

    def apply(self, agent: str, result: Any) -> Any:
        """Applique la panne active sur le résultat d'un agent.

        'mute' → None (silence) ; 'corrupt' → corruption_fn(result) ;
        'timeout' → sleep(delay) puis résultat inchangé ;
        'raise' → lève RuntimeError (simule une exception d'agent).
        """
        f = self._find(agent)
        if f is None:
            return result
        f.triggered_at = time.time()
        if f.kind == FAULT_MUTE:
            return None
        if f.kind == FAULT_CORRUPT:
            return f.fn(result) if f.fn else result
        if f.kind == FAULT_TIMEOUT:
            time.sleep(f.delay)
            return result
        raise RuntimeError(f.error or f"agent « {agent} » en panne simulée")

    def wrap(self, agent: str, fn: Callable) -> Callable:
        """Enveloppe un agent : exécute fn, puis applique la panne éventuelle."""
        def _wrapped(*args, **kwargs):
            result = fn(*args, **kwargs)
            return self.apply(agent, result)
        return _wrapped


class _FaultBudgetExceeded(Exception):
    """Levée par le filet quand le budget de pannes est dépassé (abandon propre)."""

    def __init__(self, agent: str, error: BaseException):
        super().__init__(f"budget de pannes dépassé sur « {agent} » : {error}")
        self.agent = agent
        self.error = error


class _WorkflowContext:
    """Contexte remis au workflow : tous les appels d'agents passent par lui.

    call(agent, fn, *args, **kwargs) :
      - applique la panne injectée (si l'agent en a une) ;
      - capture toute exception → filet de sécurité on_agent_failure(agent, error),
        puis retourne {"ok": False, "error": ...} pour que le workflow continue.
    """

    def __init__(self, injector: FaultInjector,
                 on_agent_failure: Optional[Callable] = None):
        self.injector = injector
        self.failures: list[dict] = []
        self._handler = on_agent_failure or _default_failure_handler

    def call(self, agent: str, fn: Callable, *args, **kwargs) -> Any:
        try:
            return self.injector.wrap(agent, fn)(*args, **kwargs)
        except _FaultBudgetExceeded:
            raise  # l'abandon propre remonte jusqu'à safe_run
        except Exception as e:  # noqa: BLE001 — un agent ne tue jamais le workflow
            self._record(agent, e)
            return {"ok": False, "error": str(e)}

    def _record(self, agent: str, error: BaseException) -> None:
        self.failures.append({"agent": agent, "error": str(error)})
        try:
            self._handler(agent, error)
        except _FaultBudgetExceeded:
            raise
        except Exception:  # noqa: BLE001 — le filet ne doit jamais planter le workflow
            log.exception("filet de sécurité en échec pour « %s »", agent)


def _default_failure_handler(agent: str, error: BaseException) -> None:
    """Filet de sécurité par défaut : log + continue (Trust=0, jamais de crash)."""
    log.warning("[fault] agent « %s » en échec : %s — le workflow continue",
                agent, error)


# ── Filet de sécurité : exécution tolérante aux pannes ──────────

def run_with_fault_tolerance(workflow_fn: Callable, faults: Optional[list] = None,
                             on_agent_failure: Optional[Callable] = None,
                             **kwargs) -> Any:
    """Exécute un workflow avec les pannes injectées (filet de sécurité).

    Args:
        workflow_fn: callable(ctx, **kwargs) — reçoit un contexte dont
                     ctx.call(agent, fn, *args) fait passer chaque appel
                     d'agent par l'injecteur de pannes.
        faults: liste de pannes — dicts {agent, kind, fn?, delay?, error?}
                ou InjectedFault (produits par FaultInjector.mute_agent /
                corrupt_response / timeout_agent / fail_agent).
        on_agent_failure: filet de sécurité — callable(agent, error), appelé
                à chaque échec d'agent. Défaut : log + continue.
        **kwargs: transmis à workflow_fn (en plus de ctx).

    Returns:
        Le résultat du workflow. Les échecs d'agents sont contenus :
        l'appel fautif retourne {"ok": False, "error": ...} et le workflow
        continue — jamais d'exception qui remonte de l'intérieur du workflow.
    """
    injector = FaultInjector(faults or [])
    ctx = _WorkflowContext(injector, on_agent_failure)
    return workflow_fn(ctx, **kwargs)


def safe_run(workflow_fn: Callable, max_faults: int = 3,
             faults: Optional[list] = None,
             on_agent_failure: Optional[Callable] = None,
             **kwargs) -> dict:
    """Filet de sécurité borné : capture et COMPTE les échecs d'agents.

    - Tant que le nombre d'échecs ≤ max_faults : le workflow continue.
    - Dès qu'un échec dépasse max_faults : abandon propre avec rapport
      {ok: False, faults: max_faults, reason: ...} — jamais de boucle
      infinie, jamais de résultat partiel présenté comme un succès.
    - Succès : {ok: True, faults: n, result: ...}.

    on_agent_failure (optionnel) est appelé à chaque échec avant le comptage
    d'abandon — observabilité maximale, décision humaine toujours possible.
    """
    max_faults = max(1, int(max_faults))
    counter = {"n": 0}

    def _filet(agent: str, error: BaseException) -> None:
        counter["n"] += 1
        if on_agent_failure:
            try:
                on_agent_failure(agent, error)
            except Exception:  # noqa: BLE001 — le filet externe ne tue pas le run
                log.exception("on_agent_failure en échec pour « %s »", agent)
        if counter["n"] > max_faults:
            raise _FaultBudgetExceeded(agent, error)

    try:
        result = run_with_fault_tolerance(workflow_fn, faults=faults,
                                          on_agent_failure=_filet, **kwargs)
        return {"ok": True, "faults": counter["n"], "result": result}
    except _FaultBudgetExceeded as ex:
        return {"ok": False,
                "faults": min(counter["n"], max_faults),
                "reason": str(ex)}
    except Exception as e:  # noqa: BLE001 — abandon propre, jamais de crash
        return {"ok": False,
                "faults": min(counter["n"], max_faults),
                "reason": f"workflow en échec : {e}"}


# ── Isolation : un agent qui boucle ne bloque pas les autres ────

def run_isolated(fn: Callable, timeout: float = 5.0, *args, **kwargs) -> dict:
    """Exécute un agent en isolation (thread + timeout).

    Un agent qui boucle (ou traîne) ne bloque PAS les autres : au-delà de
    `timeout` secondes, retourne {ok: False, error: 'timeout'} et rend la main.
    Exception de l'agent → {ok: False, error: <message>}.
    Succès → {ok: True, result: <résultat>}.
    """
    timeout = max(0.0, float(timeout))
    box: dict = {}

    def _target():
        try:
            box["ok"] = True
            box["result"] = fn(*args, **kwargs)
        except Exception as e:  # noqa: BLE001 — l'isolation contient tout
            box["ok"] = False
            box["error"] = str(e)

    t = threading.Thread(target=_target, name="run_isolated", daemon=True)
    t.start()
    t.join(timeout)
    if t.is_alive():
        return {"ok": False, "error": "timeout"}
    return box


# ── Rapport post-incident ───────────────────────────────────────

def incident_report(faults_triggered: list) -> dict:
    """Rapport post-incident : résumé {cause, impact, correctif}.

    faults_triggered : liste d'entrées de panne déclenchées — dicts
    {agent, kind, ...} (ex: injector.triggered() ou ctx.failures).

    Returns:
        dict {incidents, details, cause, impact, correctif} — les trois
        derniers sont le résumé exigé (cause racine agrégée, impact sur le
        workflow, correctif recommandé).
    """
    details: list[dict] = []
    by_kind: dict[str, int] = {}
    for entry in faults_triggered or []:
        kind = entry.get("kind", FAULT_RAISE) if isinstance(entry, dict) else FAULT_RAISE
        agent = entry.get("agent", "?") if isinstance(entry, dict) else "?"
        by_kind[kind] = by_kind.get(kind, 0) + 1
        details.append({
            "agent": agent,
            "kind": kind,
            "cause": _CAUSE.get(kind, f"cause inconnue ({kind})"),
            "impact": _IMPACT.get(kind, "impact inconnu"),
            "correctif": _CORRECTIF.get(kind, "diagnostic manuel requis"),
        })
    if not details:
        return {"incidents": 0, "details": [],
                "cause": "aucun incident",
                "impact": "aucun",
                "correctif": "aucun"}
    top_kind = max(by_kind, key=by_kind.get)
    parts = ", ".join(f"{n}x{k}" for k, n in
                      sorted(by_kind.items(), key=lambda kv: -kv[1]))
    return {
        "incidents": len(details),
        "details": details,
        "cause": f"{len(details)} incident(s) — {parts}",
        "impact": _IMPACT.get(top_kind, "impact inconnu"),
        "correctif": _CORRECTIF.get(top_kind, "diagnostic manuel requis"),
    }
