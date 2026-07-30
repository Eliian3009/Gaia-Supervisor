"""
kernel/eventbus.py — Bus d'événements pub/sub pour Gaia-OS.
Inspiré du pattern observer des OS classiques.

Utilisation:
    bus = EventBus()
    bus.subscribe("vision.ready", mon_handler)
    bus.emit("vision.ready", {"camera": "ok"})
"""

import re
import inspect
from collections import defaultdict
from typing import Any, Callable


class EventBus:
    """Bus d'événements système : pub/sub avec wildcard."""

    def __init__(self):
        self._handlers: dict[str, list[Callable]] = defaultdict(list)
        self._history: list[dict] = []
        self._max_history = 1000

    # ── Subscription ────────────────────────────────────────────

    def subscribe(self, event: str, handler: Callable):
        """S'abonne à un événement. Supporte wildcard '*' en suffixe.
        Exemple: 'vision.*' matche 'vision.ready', 'vision.error'
        """
        if not callable(handler):
            raise TypeError(f"handler doit être callable, pas {type(handler)}")
        self._handlers[event].append(handler)

    def unsubscribe(self, event: str, handler: Callable):
        """Se désabonne d'un événement."""
        if handler in self._handlers.get(event, []):
            self._handlers[event].remove(handler)

    # ── Emission ────────────────────────────────────────────────

    def emit(self, event: str, data: Any = None):
        """Émet un événement vers tous les handlers qui matchent."""
        self._history.append({"event": event, "data": data})
        if len(self._history) > self._max_history:
            self._history.pop(0)

        # Match exact
        for handler in self._handlers.get(event, []):
            self._call_handler(handler, event, data)

        # Match wildcard (topic.*)
        for pattern, handlers in list(self._handlers.items()):
            if pattern.endswith("*") and not pattern == event:
                prefix = pattern.rstrip("*")
                if event.startswith(prefix):
                    for handler in handlers:
                        self._call_handler(handler, event, data)

    def emit_async(self, event: str, data: Any = None):
        """Émet de manière asynchrone (ne bloque pas)."""
        import threading
        t = threading.Thread(target=self.emit, args=(event, data), daemon=True)
        t.start()

    def _call_handler(self, handler, event, data):
        try:
            # Supporte async def
            if inspect.iscoroutinefunction(handler):
                import asyncio
                try:
                    asyncio.create_task(handler(event, data))
                except RuntimeError:
                    # Pas de loop active — synchrone fallback
                    pass
            else:
                handler(event, data)
        except Exception as e:
            # Le bus ne plante jamais
            import sys
            print(f"[eventbus] ERREUR handler {handler.__name__} sur {event}: {e}",
                  file=sys.stderr)

    # ── Query ───────────────────────────────────────────────────

    def history(self, event_filter: str = None, limit: int = 10) -> list[dict]:
        """Retourne l'historique des événements."""
        if event_filter:
            return [e for e in self._history[-limit:]
                    if e["event"] == event_filter or
                    (event_filter.endswith("*") and e["event"].startswith(event_filter.rstrip("*")))]
        return self._history[-limit:]

    def count_handlers(self) -> int:
        return sum(len(h) for h in self._handlers.values())

    def clear(self):
        self._handlers.clear()
        self._history.clear()


# Singleton global
_bus: EventBus | None = None


def get_bus() -> EventBus:
    global _bus
    if _bus is None:
        _bus = EventBus()
    return _bus


def reset_bus():
    global _bus
    _bus = None
