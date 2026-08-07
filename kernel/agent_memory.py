"""
kernel/agent_memory.py — Mémoire d'agent hiérarchisée (Volume 15).

Court terme (session) vs long terme (persistant) :
- Court terme : fenêtre glissante de messages (mémoire de travail, non persistée).
- Long terme : faits durables stockés dans state/ (via state_store, atomique).

NORME : aucun chemin en dur — dossier d'état via gc.path('state').

Usage :
    mem = AgentMemory(agent="gaia")
    mem.remember_fact("pref", "utilisateur prefere le francais")   # long terme
    mem.short_term_add("bonjour")                                   # court terme
    mem.context_block() -> str                                      # injection contexte
    mem.recall("pref") -> list[str]                                 # rappel par clé
"""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

try:
    from .eventbus import make_message
except ImportError:  # import direct (tests top-level)
    from eventbus import make_message


class AgentMemory:
    """Mémoire hiérarchisée d'un agent : court terme + long terme."""

    # Fenêtre glissante par défaut (messages de travail conservés)
    DEFAULT_SHORT_WINDOW = 20
    # Nombre max de faits par clé en long terme (anti-explosion)
    MAX_FACTS_PER_KEY = 50

    def __init__(self, agent: str = "gaia", short_window: int = DEFAULT_SHORT_WINDOW):
        self.agent = agent
        self.short_window = short_window
        self._short: List[Dict[str, Any]] = []          # [{"ts":..., "text":...}, ...]
        self._long: Dict[str, List[Dict[str, Any]]] = {}  # clé -> [{"ts", "value"}, ...]
        self._dirty = False                              # un fait long terme non persisté

    # ── Court terme (fenêtre glissante) ──────────────────────────────
    def short_term_add(self, text: str, ts: Optional[float] = None) -> None:
        """Ajoute un message à la mémoire de travail (fenêtre glissante)."""
        self._short.append({"ts": ts or time.time(), "text": text})
        if len(self._short) > self.short_window:
            self._short = self._short[-self.short_window:]

    def short_term(self) -> List[str]:
        """Retourne les textes de la fenêtre, du plus ancien au plus récent."""
        return [m["text"] for m in self._short]

    def clear_short(self) -> None:
        self._short = []

    # ── Long terme (faits persistables) ──────────────────────────────
    def remember_fact(self, key: str, value: Any) -> None:
        """Enregistre un fait durable sous une clé (timestampé, borné)."""
        facts = self._long.setdefault(key, [])
        facts.append({"ts": time.time(), "value": value})
        if len(facts) > self.MAX_FACTS_PER_KEY:
            del facts[: len(facts) - self.MAX_FACTS_PER_KEY]
        self._dirty = True

    def recall(self, key: str) -> List[Any]:
        """Rappelle les valeurs d'une clé (du plus récent au plus ancien)."""
        facts = self._long.get(key, [])
        return [f["value"] for f in reversed(facts)]

    def all_facts(self) -> Dict[str, List[Any]]:
        return {k: [f["value"] for f in v] for k, v in self._long.items()}

    # ── Persistance (via state_store, atomique) ──────────────────────
    def to_dict(self) -> Dict[str, Any]:
        return {"agent": self.agent, "short_window": self.short_window,
                "long": self._long}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AgentMemory":
        mem = cls(agent=data.get("agent", "gaia"),
                  short_window=data.get("short_window", cls.DEFAULT_SHORT_WINDOW))
        mem._long = data.get("long", {}) or {}
        return mem

    def save(self, path) -> None:
        """Persiste la mémoire long terme (atomique via state_store si dispo)."""
        try:
            from core.state_store import write_json
            write_json(path, self.to_dict())
        except Exception:
            import json
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.to_dict(), f, ensure_ascii=False)
        self._dirty = False

    def load(self, path) -> None:
        """Recharge la mémoire long terme (tolérant : absent/corrompu → vide)."""
        try:
            from core.state_store import read_json
            data = read_json(path, {})
        except Exception:
            data = {}
        if isinstance(data, dict) and "long" in data:
            self._long = data.get("long", {}) or {}

    # ── Contexte pour injection ──────────────────────────────────────
    def context_block(self, max_facts: int = 10) -> str:
        """Bloc texte prêt à injecter dans un prompt : faits + fenêtre courte."""
        lines = []
        for key, values in list(self.all_facts().items())[:max_facts]:
            for v in reversed(values[-3:]):
                lines.append(f"[{key}] {v}" if isinstance(v, str) else f"[{key}] {v!r}")
        if self._short:
            lines.append("--- mémoire de travail ---")
            lines.extend(m["text"] for m in self._short[-5:])
        return "\n".join(lines)


def create_memory(agent: str = "gaia", **kwargs) -> AgentMemory:
    """Fabrique une mémoire d'agent (helper symétrique à make_message)."""
    return AgentMemory(agent=agent, **kwargs)
