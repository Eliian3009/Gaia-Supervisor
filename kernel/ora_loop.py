"""
kernel/ora_loop.py — Boucle ORA : observe → reason → act → verify (Volume 19, M14).

Autonomie contrôlée : le LOOP orchestre, il n'implémente pas les étapes.
Chaque phase est un callable injectable fourni par l'appelant :
- observe_fn(state) -> observation           (lire l'état du monde)
- reason_fn(state, observation) -> decision  (choisir la prochaine action)
- act_fn(state, decision) -> (state, resultat)  (exécuter, retourner le
  NOUVEL état et le résultat de l'action)
- verify_fn(state) -> bool                   (objectif atteint ?)
- approve_fn(decision) -> bool               (validation humaine simulée)

Garde-fous :
- Budget d'actions : max_actions (défaut 10) — la boucle n'exécute jamais
  plus de max_actions actions ; à l'épuisement elle retourne l'état partiel
  + une reason explicite.
- Niveau d'autonomie (Trust 0-3) :
    * trust=0 : CHAQUE action est soumise à approve_fn (fail-closed : un
      refus stoppe la boucle proprement, l'action refusée n'est pas exécutée).
    * trust 1-2 : approbation optionnelle (appliquée si approve_fn fourni).
    * trust>=3 : aucune validation, approbation ignorée.
- Budget intégré (facultatif) : si un kernel.budget.Budget est fourni, le
  quota horaire d'appels est respecté avant chaque action.

Journal : history contient une entrée par cycle exécuté :
{step, ts, observation, decision, action, resultat, approuvee, objectif_atteint}
— complet et rejouable (on peut réappliquer chaque decision sur l'état
initial pour reconstruire l'état final).

NORME : aucun chemin/port/IP en dur ; Trust=0 par défaut ; logging via
core.logger si dispo (import tolérant, jamais d'ImportError au chargement).

Usage :
    loop = ORALoop(observe_fn=..., reason_fn=..., act_fn=...,
                   verify_fn=..., approve_fn=..., max_actions=5,
                   trust_level=0)
    result = loop.run(initial_state)
    result == {"ok": bool, "steps": int, "history": [...],
               "reason": str, "state": ...}
"""

from __future__ import annotations

import logging
import time
from typing import Any, Callable, Dict, List, Optional, Tuple

try:
    from core.logger import get_logger
except Exception:  # kernel exécutable sans core sur sys.path
    def get_logger(name: str) -> logging.Logger:
        return logging.getLogger(f"gaia.{name}")

log = get_logger("ora_loop")

# Bornes du niveau d'autonomie
TRUST_MIN = 0
TRUST_MAX = 3

DEFAULT_MAX_ACTIONS = 10

# Raisons d'arrêt normalisées (utilisées dans run() -> reason)
REASON_OBJECTIF = "objectif atteint"
REASON_BUDGET = "budget d'actions atteint"
REASON_REFUS = "action refusée par approbation (trust=0)"
REASON_QUOTA = "quota d'appels dépassé (budget)"


class ORALoop:
    """Boucle autonome bornée et journalisée : observe → reason → act → verify.

    Le loop orchestre les callables injectés ; il ne connaît pas le domaine.
    Chaque cycle complet est journalisé dans history (rejouable).
    """

    def __init__(
        self,
        observe_fn: Callable[[Any], Any],
        reason_fn: Callable[[Any, Any], Any],
        act_fn: Callable[[Any, Any], Tuple[Any, Any]],
        verify_fn: Optional[Callable[[Any], bool]] = None,
        approve_fn: Optional[Callable[[Any], bool]] = None,
        max_actions: int = DEFAULT_MAX_ACTIONS,
        trust_level: int = 0,
        budget: Optional[Any] = None,
    ) -> None:
        if not callable(observe_fn):
            raise ValueError("observe_fn doit être un callable")
        if not callable(reason_fn):
            raise ValueError("reason_fn doit être un callable")
        if not callable(act_fn):
            raise ValueError("act_fn doit être un callable")
        if verify_fn is not None and not callable(verify_fn):
            raise ValueError("verify_fn doit être un callable (ou None)")
        if max_actions < 1:
            raise ValueError("max_actions doit être >= 1")
        self.trust_level = max(TRUST_MIN, min(TRUST_MAX, int(trust_level)))
        if self.trust_level == 0 and not callable(approve_fn):
            raise ValueError("trust=0 exige approve_fn (fail-closed)")

        self.observe_fn = observe_fn
        self.reason_fn = reason_fn
        self.act_fn = act_fn
        self.verify_fn = verify_fn
        self.approve_fn = approve_fn
        self.max_actions = int(max_actions)
        self.budget = budget
        self.history: List[Dict[str, Any]] = []

    # ── Exécution ────────────────────────────────────────────────────
    def run(self, initial_state: Any = None) -> Dict[str, Any]:
        """Exécute la boucle bornée. Retourne {ok, steps, history, reason, state}."""
        self.history = []
        state = initial_state
        steps = 0

        while steps < self.max_actions:
            # 1. Observer
            observation = self.observe_fn(state)
            # 2. Raisonner
            decision = self.reason_fn(state, observation)

            # 3. Approuver selon le niveau d'autonomie (Trust)
            approuvee = True
            if self.trust_level == 0:
                approuvee = bool(self.approve_fn(decision))
            elif self.trust_level < TRUST_MAX and self.approve_fn is not None:
                approuvee = bool(self.approve_fn(decision))
            if not approuvee:
                self._journal(steps + 1, observation, decision,
                              None, False, False)
                log.warning("trust=%d action refusée (étape %d)", self.trust_level, steps + 1)
                return self._result(False, steps, REASON_REFUS, state)

            # Quota d'appels (Budget intégré, facultatif)
            if self.budget is not None and not self.budget.check_call():
                log.warning("quota d'appels dépassé (étape %d)", steps + 1)
                return self._result(False, steps, REASON_QUOTA, state)

            # 4. Agir
            try:
                state, resultat = self.act_fn(state, decision)
            except Exception as exc:  # une action qui plante stoppe proprement
                log.error("action en échec (étape %d): %s", steps + 1, exc)
                self._journal(steps + 1, observation, decision,
                              None, approuvee, False)
                return self._result(False, steps,
                                    f"échec action: {exc}", state)
            steps += 1
            if self.budget is not None:
                try:
                    self.budget.register_call()
                except Exception:
                    pass  # le budget est un garde-fou, jamais bloquant

            # 5. Vérifier (objectif atteint ?)
            objectif = self.verify_fn is not None and bool(self.verify_fn(state))
            self._journal(steps, observation, decision, resultat,
                          approuvee, objectif)
            if objectif:
                return self._result(True, steps, REASON_OBJECTIF, state)

        # Budget d'actions épuisé sans objectif atteint → état partiel
        return self._result(False, steps,
                            f"{REASON_BUDGET} (max_actions={self.max_actions})",
                            state)

    # ── Journal (rejouable) ──────────────────────────────────────────
    def _journal(self, step: int, observation: Any, decision: Any,
                 resultat: Any, approuvee: bool, objectif: bool) -> None:
        self.history.append({
            "step": step,
            "ts": time.time(),
            "observation": observation,
            "decision": decision,
            "action": self._action_label(decision),
            "resultat": resultat,
            "approuvee": approuvee,
            "objectif_atteint": objectif,
        })

    @staticmethod
    def _action_label(decision: Any) -> str:
        """Étiquette lisible de l'action (pour le journal)."""
        if isinstance(decision, str):
            return decision
        if isinstance(decision, dict):
            for key in ("action", "name", "label", "type"):
                value = decision.get(key)
                if isinstance(value, str):
                    return value
        try:
            return repr(decision)[:120]
        except Exception:
            return type(decision).__name__

    def _result(self, ok: bool, steps: int, reason: str, state: Any) -> Dict[str, Any]:
        return {"ok": ok, "steps": steps, "history": list(self.history),
                "reason": reason, "state": state}


def create_ora_loop(**kwargs) -> ORALoop:
    """Fabrique une boucle ORA (helper symétrique à make_budget/create_memory)."""
    return ORALoop(**kwargs)
