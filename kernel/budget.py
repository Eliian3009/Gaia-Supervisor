"""
kernel/budget.py — Limites & quotas pour les agents (Volume 16).

Maîtrise du contexte et des coûts :
- Quota d'appels par tâche et par heure (compteurs thread-safe).
- Plafond de tokens (soft = avertissement, hard = refus).
- File d'attente prioritaire bornée (P0 avant P1, taille max).
- Alertes ntfy/log sur dépassement (via logging, pas de dépendance).

NORME : aucun chemin/port/IP en dur ; configuration via gc.cfg si dispo
(ex: gc.cfg('budget_max_tokens', 8000)), sinon défauts locaux.

Usage :
    b = Budget(max_tokens=8000, max_calls_per_hour=60)
    b.check_tokens(3000)          # -> (ok, reason)
    b.spend(3000)                 # consume des tokens
    b.check_call()                # -> True si quota horaire OK
    b.register_call()
"""

from __future__ import annotations

import logging
import time
import threading
from typing import Any, List, Optional, Tuple

log = logging.getLogger("gaia.budget")


class Budget:
    """Quotas tokens/appels + file prioritaire bornée."""

    DEFAULT_MAX_TOKENS = 8000
    DEFAULT_MAX_CALLS_HOUR = 60
    DEFAULT_MAX_QUEUE = 100

    def __init__(self, max_tokens: Optional[int] = None,
                 max_calls_per_hour: Optional[int] = None,
                 max_queue: Optional[int] = None,
                 soft_ratio: float = 0.8):
        # Valeurs depuis la config si dispo, sinon défauts
        try:
            from core.gaia_common import cfg
            self.max_tokens = max_tokens or int(cfg("budget_max_tokens", self.DEFAULT_MAX_TOKENS))
            self.max_calls_hour = max_calls_per_hour or int(cfg("budget_max_calls_hour", self.DEFAULT_MAX_CALLS_HOUR))
            self.max_queue = max_queue or int(cfg("budget_max_queue", self.DEFAULT_MAX_QUEUE))
        except Exception:
            self.max_tokens = max_tokens or self.DEFAULT_MAX_TOKENS
            self.max_calls_hour = max_calls_per_hour or self.DEFAULT_MAX_CALLS_HOUR
            self.max_queue = max_queue or self.DEFAULT_MAX_QUEUE
        self.soft_ratio = soft_ratio
        self._lock = threading.Lock()
        self._tokens_used = 0
        self._calls: List[float] = []          # timestamps des appels (heure glissante)
        self._queue: List[dict] = []           # [{priority, id, goal, ts}]

    # ── Tokens ───────────────────────────────────────────────────────
    def check_tokens(self, amount: int) -> Tuple[bool, str]:
        """Vérifie si un coût tokens est acceptable (soft = warning, hard = refus)."""
        with self._lock:
            projected = self._tokens_used + amount
            if projected > self.max_tokens:
                log.warning("quota tokens dépassé (%d/%d)", projected, self.max_tokens)
                return False, f"quota tokens dépassé ({projected}/{self.max_tokens})"
            if projected > self.max_tokens * self.soft_ratio:
                return True, f"approche du quota tokens ({projected}/{self.max_tokens})"
            return True, "ok"

    def spend(self, amount: int) -> None:
        with self._lock:
            self._tokens_used += max(0, amount)

    def tokens_left(self) -> int:
        with self._lock:
            return max(0, self.max_tokens - self._tokens_used)

    # ── Appels (quota horaire glissant) ──────────────────────────────
    def check_call(self) -> bool:
        """True si le quota d'appels de l'heure est respecté."""
        with self._lock:
            now = time.time()
            self._calls = [t for t in self._calls if now - t < 3600]
            return len(self._calls) < self.max_calls_hour

    def register_call(self) -> None:
        with self._lock:
            now = time.time()
            self._calls = [t for t in self._calls if now - t < 3600]
            self._calls.append(now)

    def calls_in_hour(self) -> int:
        with self._lock:
            now = time.time()
            return len([t for t in self._calls if now - t < 3600])

    # ── File prioritaire bornée (P0 avant P1) ────────────────────────
    def enqueue(self, goal: str, priority: str = "P1", task_id: Optional[str] = None) -> Tuple[bool, str]:
        """Ajoute une tâche à la file (refusée si pleine)."""
        with self._lock:
            if len(self._queue) >= self.max_queue:
                log.warning("file pleine (%d) — tâche refusée: %s", self.max_queue, goal[:60])
                return False, f"file pleine ({self.max_queue})"
            self._queue.append({"priority": priority, "id": task_id or goal[:24],
                                "goal": goal, "ts": time.time()})
            self._queue.sort(key=lambda t: (0 if t["priority"] == "P0" else 1, t["ts"]))
            return True, "ok"

    def next(self) -> Optional[dict]:
        """Retire et retourne la prochaine tâche (priorité P0 d'abord)."""
        with self._lock:
            if not self._queue:
                return None
            return self._queue.pop(0)

    def queue_len(self) -> int:
        with self._lock:
            return len(self._queue)

    def stats(self) -> dict:
        with self._lock:
            now = time.time()
            self._calls = [t for t in self._calls if now - t < 3600]
            return {
                "tokens_used": self._tokens_used,
                "max_tokens": self.max_tokens,
                "calls_in_hour": len(self._calls),
                "max_calls_hour": self.max_calls_hour,
                "queue": len(self._queue),
                "max_queue": self.max_queue,
            }


def make_budget(**kwargs) -> Budget:
    return Budget(**kwargs)
