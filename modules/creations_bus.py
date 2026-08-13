"""modules/creations_bus.py — Bus canonique thread-safe des créations (pub/sub, SANS Qt).

Point unique où tous les modules (image_gen, gaia_3d, gaia_dreams_image,
creative, ...) annoncent une création finalisée. Volontairement SANS aucune
dépendance Qt afin d'être testable offline (pytest / venv léger).

API publique :
    from modules.creations_bus import CreationsBus, bus
    bus.publish({"path": "...", "kind": "image", "title": "..."})
    unsub = bus.subscribe(callback)        # callback(item: dict) -> None
    bus.get_history() -> [item, ...]        # créations uniques (dédupliquées)
    bus.clear()                             # vide l'historique

Le panneau UI (ui.live_creations.LiveCreations) est notifié via core.creations_bus,
qui s'abonne à CE bus et ré-émet un signal Qt (voir core/creations_bus.py).
Aucune dépendance Qt ici : testable hors-ligne, conforme norme Gaia (UTF-8).
"""
from __future__ import annotations

import threading
import time
from typing import Any, Callable, Dict, List, Optional

_DedupKey = str
_Callback = Callable[["Dict[str, Any]"], None]


class CreationsBus:
    """Bus pub/sub thread-safe des créations. Aucune dépendance Qt.

    Déduplication par clé (defaut: "path"). Un item publié deux fois avec la
    même clé n'est ajouté qu'une fois à l'historique (mais les subscribers
    ne sont pas re-notifiés pour un doublon).
    """

    def __init__(self, dedup_key: str = "path", max_history: int = 1000):
        self._lock = threading.RLock()
        self._subscribers: List[_Callback] = []
        self._history: List[Dict[str, Any]] = []
        self._seen: set = set()
        self._dedup_key = dedup_key
        self._max_history = max(1, int(max_history))

    # ---------------------------------------------------------------- subscribe
    def subscribe(self, callback: _Callback) -> Callable[[], None]:
        """Abonne callback(item). Retourne un callable unsubscribe()."""
        if not callable(callback):
            raise TypeError("callback doit être callable")
        with self._lock:
            self._subscribers.append(callback)

        def unsubscribe() -> None:
            with self._lock:
                if callback in self._subscribers:
                    self._subscribers.remove(callback)

        return unsubscribe

    # ---------------------------------------------------------------- publish
    def publish(self, item: Dict[str, Any]) -> bool:
        """Publie une création.

        item := {"path": str, "kind": str, "title": str, "ts": float, ...}
        Retourne True si nouvellement ajoutée, False si doublon (clé déjà vue).

        Les subscribers sont notifiés uniquement pour les items nouveaux.
        """
        if not isinstance(item, dict):
            item = {"path": str(item), "kind": "unknown"}
        item = dict(item)
        item.setdefault("kind", "unknown")
        item.setdefault("ts", time.time())

        key = item.get(self._dedup_key)
        if key is None:
            # pas de clé de dédup -> on génère une clé unique pour ne jamais
            # bloquer l'ajout d'items valides.
            key = f"__nohash_{id(item)}_{len(self._history)}"
            item[self._dedup_key] = key

        with self._lock:
            if key in self._seen:
                return False
            self._seen.add(key)
            self._history.append(item)
            if len(self._history) > self._max_history:
                # on tronque en conservant la dédup cohérente
                self._history = self._history[-self._max_history:]
                self._seen = {h.get(self._dedup_key) for h in self._history
                              if h.get(self._dedup_key) is not None}
            subs = list(self._subscribers)

        for cb in subs:
            try:
                cb(item)
            except Exception:
                # un subscriber ne doit jamais crasher le publisher
                pass
        return True

    # ---------------------------------------------------------------- lecture
    def get_history(self) -> List[Dict[str, Any]]:
        """Retourne une COPie de l'historique (items uniques, ordre chrono)."""
        with self._lock:
            return list(self._history)

    def get(self, index: int = -1) -> Optional[Dict[str, Any]]:
        """Dernier item (ou à index). None si vide / hors bornes."""
        with self._lock:
            if not self._history:
                return None
            try:
                return self._history[index]
            except IndexError:
                return None

    def count(self) -> int:
        with self._lock:
            return len(self._history)

    # ---------------------------------------------------------------- reset
    def clear(self) -> None:
        """Vide l'historique et la table de dédup."""
        with self._lock:
            self._history.clear()
            self._seen.clear()


# Singleton partagé par tous les modules (bus canonique des créations).
bus = CreationsBus()


# ---------------------------------------------------------------- API module
def publish(item: Dict[str, Any]) -> bool:
    return bus.publish(item)


def subscribe(callback: _Callback) -> Callable[[], None]:
    return bus.subscribe(callback)


def get_history() -> List[Dict[str, Any]]:
    return bus.get_history()


def clear() -> None:
    bus.clear()


__all__ = ["CreationsBus", "bus", "publish", "subscribe", "get_history", "clear"]
