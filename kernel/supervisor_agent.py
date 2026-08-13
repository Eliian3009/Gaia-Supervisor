"""
kernel/supervisor_agent.py — Volume 11 : Pattern Supervisor.

Chef d'orchestre multi-agents : reçoit un objectif complexe, le DÉCOUPE en
sous-tâches (planificateur), les DÉLÈGUE à des exécutants (worker pool),
collecte les résultats, fait relire par un relecteur (reviewer) et itère
(boucle plan → act → observe) jusqu'à un budget maximal d'itérations.

Contrats (norme Gaia) :
- AUCUN chemin/port/IP en dur — tout vient de la config (kernel.config).
- Journal progressif publié sur le bus : événement 'supervisor.progress'
  avec {run_id, done, total, percent, iteration, max_iterations, status}.
- Budget borné : si la boucle n'aboutit pas dans max_iterations tours,
  retourne l'état PARTIEL (sous-tâches réussies + reason), jamais une
  boucle infinie ni une délégation orpheline.

Rôles (injectables, pattern 2026) :
  planner     — découpe l'objectif en sous-tâches (callable goal -> list)
  worker      — exécute une sous-tâche (callable subtask -> result)
  reviewer    — relit les résultats (callable results, iteration -> (ok, reason))
  synthesizer — assemble le résultat final (callable run -> str)
Les 4 ont des implémentations par défaut ; le worker par défaut délègue au
dispatcher GaiaAgent (kernel/gaia.py) s'il est disponible, sinon échoue
honnêtement (jamais de crash).
"""

import re
import threading
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Callable, Optional

from .service import KernelService
from .config import get as cfg

# ── Limites par défaut (config, jamais en dur) ─────────────────
DEFAULT_MAX_ITERATIONS = 5      # budget de la boucle plan→act→observe
DEFAULT_MAX_SUBTASKS = 8        # sweet spot 3-8 agents (référence 2026)

# Séparateurs du planificateur heuristique (déterministe, sans LLM).
# Ordre d'essai : listes numérotées → puces → conjonctions/phrases.
_SPLIT_NUMBERED = re.compile(r"\s+\d+[\)\.]\s+")
_SPLIT_BULLET = re.compile(r"\s+(?:[-*•])\s+")
_SPLIT_JOIN = re.compile(
    r"\s+(?:et|puis|ensuite|alors|ainsi que)\s+|[,;]\s+|(?<=[.!?])\s+|(?:\r?\n)+",
    re.IGNORECASE,
)

# Mots-clés de rôle pour une sous-tâche (défaut : exécutant).
_REVIEWER_KEYWORDS = ("vérif", "verif", "relit", "relecture", "test", "contrôle", "controle", "audit")


@dataclass
class SupervisorSubtask:
    """Une sous-tâche découpée par le planificateur.

    Cycle : pending → running → success/failed.
    role : 'exécutant' (défaut) ou 'relecteur' (vérification).
    """
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:10])
    goal: str = ""
    role: str = "exécutant"
    status: str = "pending"     # pending → running → success/failed
    result: Any = None
    error: str = ""


@dataclass
class SupervisorRun:
    """Trace complète d'une exécution supervisor (rejouable)."""
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    goal: str = ""
    status: str = "planned"     # planned → running → done / partial / failed
    reason: str = ""
    iteration: int = 0
    max_iterations: int = DEFAULT_MAX_ITERATIONS
    subtasks: list[SupervisorSubtask] = field(default_factory=list)
    journal: list[str] = field(default_factory=list)   # "N/total — X% — statut"
    started: float = field(default_factory=time.time)
    finished: float = 0.0

    @property
    def results(self) -> list[dict]:
        return [{
            "id": s.id, "goal": s.goal, "role": s.role,
            "status": s.status, "result": s.result, "error": s.error,
        } for s in self.subtasks]

    def done_count(self) -> int:
        return sum(1 for s in self.subtasks if s.status == "success")

    def to_dict(self) -> dict:
        return {
            "id": self.id, "goal": self.goal, "status": self.status,
            "reason": self.reason, "iteration": self.iteration,
            "max_iterations": self.max_iterations,
            "subtasks": self.results, "journal": list(self.journal),
            "started": round(self.started, 1),
            "finished": round(self.finished, 1) if self.finished else 0.0,
        }


class SupervisorAgent(KernelService):
    """Superviseur multi-agents (Volume 11) — un KernelService.

    Point d'entrée : supervise(goal, ...) → dict complet {ok, run_id,
    status, reason, iterations, subtasks, journal, result}.

    La délégation se fait par hook injectable (worker) — par défaut via le
    dispatcher GaiaAgent si le service 'gaia' est présent, sinon échec
    honnête. Le budget d'itérations (max_iterations) borne TOUJOURS la
    boucle : à épuisement, statut 'partial' + reason.
    """

    name = "supervisor"
    depends = ["config"]
    _abstract = False

    def __init__(self):
        super().__init__()
        self._runs: dict[str, SupervisorRun] = {}
        self._lock = threading.Lock()
        self._max_iterations = self._cfg_int("supervisor_max_iterations", DEFAULT_MAX_ITERATIONS)
        self._max_subtasks = self._cfg_int("supervisor_max_subtasks", DEFAULT_MAX_SUBTASKS)

    @staticmethod
    def _cfg_int(key: str, default: int) -> int:
        try:
            return max(1, int(cfg(key, default)))
        except (TypeError, ValueError):
            return int(default)

    # ── Cycle de vie ────────────────────────────────────────────

    def on_start(self):
        self.bus.emit("supervisor.ready", {
            "max_iterations": self._max_iterations,
            "max_subtasks": self._max_subtasks,
        })

    def on_stop(self):
        self.bus.emit("supervisor.stopped", {"runs": len(self._runs)})

    # ── API principale ──────────────────────────────────────────

    def plan(self, goal: str, max_subtasks: Optional[int] = None) -> list[dict]:
        """Planificateur : découpe un objectif en sous-tâches (≥1).

        Heuristique déterministe (aucun LLM requis) :
          1. listes numérotées ("1) … 2) …")  → une sous-tâche par item
          2. puces ("- …", "* …")             → une sous-tâche par item
          3. conjonctions/phrases ("X et Y", "X, Y", points) → segments
          4. objectif atomique                → 1 sous-tâche (boucle seule)
        Le rôle 'relecteur' est affecté aux segments de vérification.
        """
        cap = max(1, max_subtasks or self._max_subtasks)
        parts = self._split_goal(goal)
        subtasks: list[dict] = []
        for p in parts:
            p = p.strip().strip(".,;:!? ")
            if not p or p.lower() in ("et", "puis", "ensuite"):
                continue
            role = "relecteur" if any(k in p.lower() for k in _REVIEWER_KEYWORDS) else "exécutant"
            subtasks.append({"goal": p, "role": role})
            if len(subtasks) >= cap:
                break
        if not subtasks:
            subtasks = [{"goal": goal.strip(), "role": "exécutant"}]
        return subtasks

    @staticmethod
    def _split_goal(goal: str) -> list[str]:
        """Segmente l'objectif selon les séparateurs, du plus structuré au moins."""
        g = goal.strip()
        if not g:
            return [g]
        # 1. listes numérotées / puces : découpe directe sur les marqueurs
        if re.search(_SPLIT_NUMBERED, g) or re.search(_SPLIT_BULLET, g):
            parts = re.split(r"\s+\d+[\)\.]\s+|\s+(?:[-*•])\s+", g)
            if len(parts) >= 2:
                return [p for p in parts if p.strip()]
        # 2. conjonctions / phrases
        parts = re.split(_SPLIT_JOIN, g)
        if len(parts) >= 2:
            return parts
        return [g]

    def supervise(self, goal: str,
                  max_iterations: Optional[int] = None,
                  planner: Optional[Callable[[str], list[dict]]] = None,
                  worker: Optional[Callable[[dict], Any]] = None,
                  reviewer: Optional[Callable[[list[dict], int], tuple]] = None,
                  synthesizer: Optional[Callable[[SupervisorRun], str]] = None) -> dict:
        """Boucle complète : plan → act → observe → itère (budget borné).

        Args:
            goal: objectif complexe (chaîne libre).
            max_iterations: budget de la boucle (défaut : config, 5).
            planner: goal → list[{goal, role}]. Défaut : self.plan.
            worker: subtask dict → résultat. Défaut : dispatch GaiaAgent.
            reviewer: (results, iteration) → (ok: bool, reason: str).
                     Défaut : toutes les sous-tâches réussies.
            synthesizer: run → texte final. Défaut : synthèse par concaténation.

        Returns:
            dict {ok, run_id, status, reason, iterations, subtasks, journal,
                  result, budget} — jamais d'exception ni de boucle infinie.
        """
        budget = max(1, int(max_iterations or self._max_iterations))
        plan_fn = planner or self.plan
        work_fn = worker or self._default_worker
        review_fn = reviewer or self._default_reviewer
        synth_fn = synthesizer or self._default_synthesizer

        plan_items = plan_fn(goal)
        if not plan_items:
            plan_items = [{"goal": goal, "role": "exécutant"}]

        run = SupervisorRun(
            goal=goal,
            max_iterations=budget,
            subtasks=[SupervisorSubtask(**p) for p in plan_items],
        )
        with self._lock:
            self._runs[run.id] = run
        total = len(run.subtasks)

        self.bus.emit("supervisor.run.started", {
            "run_id": run.id, "goal": goal[:80], "subtasks": total,
            "max_iterations": budget,
        })
        run.status = "running"
        self._progress(run, "démarrage")

        ok = False
        reason = ""
        for iteration in range(1, budget + 1):
            run.iteration = iteration
            for st in run.subtasks:
                if st.status == "success":
                    continue  # acquis aux tours précédents — pas de re-travail
                self._execute_one(run, st, work_fn)
            ok, reason = self._review(run, review_fn, iteration)
            if ok:
                break
            # itération suivante : seules les sous-tâches échouées sont rejouées ;
            # si tout a réussi mais que le relecteur rejette (qualité insuffisante),
            # on re-tourne sans re-travail — le budget borne toujours la boucle.
            failed = [s for s in run.subtasks if s.status != "success"]
            if not failed:
                self._progress(run, "relecture insuffisante — re-tour")
                continue
            if iteration < budget:
                self._progress(run, f"re-tentative {len(failed)} sous-tâche(s)")

        if ok:
            run.status = "done"
            run.reason = reason or "toutes les sous-tâches ont abouti"
        elif run.done_count() > 0:
            run.status = "partial"
            run.reason = reason or (f"budget de {budget} itérations épuisé "
                                    f"avec {run.done_count()}/{total} sous-tâches réussies")
        else:
            run.status = "failed"
            run.reason = reason or f"aucune sous-tâche n'a abouti en {budget} itérations"

        run.finished = time.time()
        run.result = synth_fn(run)
        self._progress(run, f"terminé ({run.status})")
        self.bus.emit("supervisor.run.finished", {
            "run_id": run.id, "status": run.status,
            "iterations": run.iteration, "done": run.done_count(), "total": total,
            "reason": run.reason[:200],
        })

        return {
            "ok": run.status == "done",
            "run_id": run.id,
            "status": run.status,
            "reason": run.reason,
            "iterations": run.iteration,
            "budget": budget,
            "subtasks": run.results,
            "journal": list(run.journal),
            "result": run.result,
        }

    # ── Boucle interne ──────────────────────────────────────────

    def _execute_one(self, run: SupervisorRun, st: SupervisorSubtask,
                     work_fn: Callable[[dict], Any]) -> None:
        st.status = "running"
        try:
            outcome = work_fn({"id": st.id, "goal": st.goal, "role": st.role})
        except Exception as e:  # noqa: BLE001 — un worker ne doit jamais tuer la boucle
            st.status = "failed"
            st.error = str(e)
            self._progress(run, f"échec « {st.goal[:40]} » : {str(e)[:80]}")
            return
        if isinstance(outcome, dict) and outcome.get("ok") is False:
            st.status = "failed"
            st.error = outcome.get("error") or str(outcome.get("result") or "échec worker")
        else:
            st.status = "success"
            st.result = outcome
        self._progress(run, f"{st.role} « {st.goal[:40]} » → {st.status}")

    def _review(self, run: SupervisorRun,
                review_fn: Callable[[list[dict], int], tuple],
                iteration: int) -> tuple:
        """Relecture : (ok, reason). Défaut = toutes les sous-tâches réussies."""
        try:
            ok, reason = review_fn(run.results, iteration)
            return bool(ok), str(reason or "")
        except Exception as e:  # noqa: BLE001 — le relecteur ne tue jamais la boucle
            return False, f"relecture en échec : {e}"

    # ── Implémentations par défaut (hooks) ──────────────────────

    def _default_worker(self, subtask: dict) -> Any:
        """Exécute une sous-tâche via le dispatcher GaiaAgent (si présent).

        Délégation honnête : si 'gaia' n'est pas démarré, retourne un échec
        structuré {ok: False, error: ...} — jamais d'exception ni de silence.
        """
        try:
            from .gaia import get_gaia_agent
            agent = get_gaia_agent()
            res = agent.dispatch_task(subtask["goal"])
            if isinstance(res, dict) and res.get("ok"):
                return res.get("result") or res.get("reply") or res
            return res
        except Exception as e:
            return {"ok": False,
                    "error": f"worker indisponible (gaia non démarré) : {e}"}

    @staticmethod
    def _default_reviewer(results: list[dict], iteration: int) -> tuple:
        """Relecteur par défaut : tout doit être réussi."""
        failed = [r for r in results if r["status"] != "success"]
        if not failed:
            return True, ""
        return False, f"{len(failed)} sous-tâche(s) en échec (itération {iteration})"

    @staticmethod
    def _default_synthesizer(run: SupervisorRun) -> str:
        """Synthèse finale : entête + une ligne par sous-tâche."""
        lines = [f"Résultat final (Supervisor) — objectif : {run.goal}"]
        for st in run.subtasks:
            if st.status == "success":
                val = st.result
                if isinstance(val, dict):
                    val = val.get("result") or val.get("reply") or val.get("error") or str(val)
                lines.append(f"- [{st.role}] {st.goal} : {str(val)[:200]}")
            else:
                lines.append(f"- [{st.role}] {st.goal} : ÉCHEC — {st.error[:200]}")
        return "\n".join(lines)

    # ── Journal progressif (bus) ────────────────────────────────

    def _progress(self, run: SupervisorRun, statut: str) -> None:
        """Publie 'supervisor.progress' + mémorise la ligne "N/total — % — statut".

        Le journal progressif suit le format demandé : « N/total — X% — statut ».
        """
        total = len(run.subtasks)
        done = run.done_count()
        percent = int(round(100.0 * done / total)) if total else 100
        entry = f"{done}/{total} — {percent}% — {statut}"
        run.journal.append(entry)
        self.bus.emit("supervisor.progress", {
            "run_id": run.id,
            "goal": run.goal[:80],
            "done": done,
            "total": total,
            "percent": percent,
            "iteration": run.iteration,
            "max_iterations": run.max_iterations,
            "status": run.status,
            "subtask": statut,
            "journal": entry,
        })

    # ── Consultation ────────────────────────────────────────────

    def run(self, run_id: str) -> Optional[dict]:
        r = self._runs.get(run_id)
        return r.to_dict() if r else None

    def runs_list(self, limit: int = 10) -> list[dict]:
        runs = sorted(self._runs.values(), key=lambda r: r.started, reverse=True)
        return [r.to_dict() for r in runs[:limit]]

    def status(self) -> dict:
        last = None
        if self._runs:
            last = sorted(self._runs.values(), key=lambda r: r.started, reverse=True)[0].to_dict()
        return {
            "runs": len(self._runs),
            "last": last,
            "budget": {
                "max_iterations": self._max_iterations,
                "max_subtasks": self._max_subtasks,
            },
        }

    def health_check(self) -> dict:
        base = super().health_check()
        base.update({"runs": len(self._runs), "last_status": self.status()["last"]})
        return base


# ── Singleton ──────────────────────────────────────────────────
_agent: Optional[SupervisorAgent] = None


def get_supervisor_agent() -> SupervisorAgent:
    global _agent
    if _agent is None:
        _agent = SupervisorAgent()
    return _agent


def reset_supervisor_agent() -> None:
    global _agent
    _agent = None
