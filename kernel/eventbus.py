"""
kernel/eventbus.py — Bus d'événements pub/sub pour Gaia-OS.
Inspiré du pattern observer des OS classiques.

Utilisation:
    bus = EventBus()
    bus.subscribe("vision.ready", mon_handler)
    bus.emit("vision.ready", {"camera": "ok"})
"""

import re
import json
import time
import uuid
import inspect
import sys
import threading
import asyncio
from collections import defaultdict
from typing import Any, Callable, Optional
from concurrent.futures import ThreadPoolExecutor


class EventBus:
    """Bus d'événements système : pub/sub avec wildcard suffixe (*)."""

    _WILDCARD_RE = re.compile(r'^\*$|^([^*]+)\*$')

    def __init__(self, max_history: int = 1000, max_workers: int = 4):
        self._handlers: dict[str, list[Callable]] = defaultdict(list)
        self._wildcard_patterns: dict[str, re.Pattern] = {}
        self._history: list[dict] = []
        self._max_history = max_history
        self._lock = threading.RLock()
        self._executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="eventbus")
        self._loop: Optional[asyncio.AbstractEventLoop] = None

    # ── Subscription ────────────────────────────────────────────

    def subscribe(self, event: str, handler: Callable):
        """S'abonne à un événement. Supporte wildcard '*' en suffixe.
        Exemple: 'vision.*' matche 'vision.ready', 'vision.error'
        """
        if not callable(handler):
            raise TypeError(f"handler doit être callable, pas {type(handler)}")
        with self._lock:
            self._handlers[event].append(handler)
            if event.endswith("*") and event != "*":
                prefix = event[:-1]  # retire le dernier '*'
                if prefix not in self._wildcard_patterns:
                    self._wildcard_patterns[prefix] = re.compile(rf'^{re.escape(prefix)}.+$')

    def unsubscribe(self, event: str, handler: Callable):
        """Se désabonne d'un événement. Nettoie les entrées vides."""
        with self._lock:
            handlers = self._handlers.get(event)
            if handlers and handler in handlers:
                handlers.remove(handler)
                if not handlers:
                    del self._handlers[event]
                    if event.endswith("*") and event != "*":
                        prefix = event[:-1]
                        self._wildcard_patterns.pop(prefix, None)

    # ── Emission ────────────────────────────────────────────────

    def emit(self, event: str, data: Any = None):
        """Émet un événement vers tous les handlers qui matchent (synchrone)."""
        self._record_history(event, data)

        with self._lock:
            # Copie pour éviter les problèmes si un handler modifie la liste
            exact_handlers = list(self._handlers.get(event, []))
            wildcard_matches = self._match_wildcards_locked(event)

        for handler in exact_handlers:
            self._call_handler(handler, event, data)

        for handler in wildcard_matches:
            self._call_handler(handler, event, data)

    def emit_async(self, event: str, data: Any = None):
        """Émet de manière asynchrone via thread pool (ne bloque pas l'appelant)."""
        self._executor.submit(self.emit, event, data)

    def _match_wildcards_locked(self, event: str) -> list[Callable]:
        """Retourne les handlers wildcard qui matchent l'event (doit être appelé sous lock)."""
        matched = []
        for prefix, pattern in self._wildcard_patterns.items():
            if pattern.match(event):
                matched.extend(self._handlers.get(f"{prefix}*", []))
        return matched

    def _record_history(self, event: str, data: Any):
        with self._lock:
            self._history.append({"event": event, "data": data})
            if len(self._history) > self._max_history:
                self._history.pop(0)

    def _call_handler(self, handler: Callable, event: str, data: Any):
        try:
            if inspect.iscoroutinefunction(handler):
                self._schedule_coroutine(handler, event, data)
            else:
                handler(event, data)
        except Exception as e:
            # Le bus ne plante jamais — log sans données sensibles
            handler_name = getattr(handler, '__qualname__', getattr(handler, '__name__', str(handler)))
            print(f"[eventbus] ERREUR handler {handler_name} sur {event}: {e}", file=sys.stderr)

    def _schedule_coroutine(self, coro_func: Callable, event: str, data: Any):
        """Planifie une coroutine sur la boucle d'événements appropriée."""
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            # Pas de loop en cours — on utilise la loop du bus ou on crée une task différée
            loop = self._get_or_create_loop()
            if loop.is_running():
                asyncio.run_coroutine_threadsafe(coro_func(event, data), loop)
            else:
                # Loop existe mais ne tourne pas (ex: thread worker) — on lance dans l'executor
                self._executor.submit(asyncio.run, coro_func(event, data))
        else:
            # Loop active dans ce thread
            asyncio.create_task(coro_func(event, data))

    def _get_or_create_loop(self) -> asyncio.AbstractEventLoop:
        if self._loop is None or self._loop.is_closed():
            self._loop = asyncio.new_event_loop()
        return self._loop

    # ── Query ───────────────────────────────────────────────────

    def history(self, event_filter: Optional[str] = None, limit: int = 10) -> list[dict]:
        """Retourne l'historique des événements (derniers `limit` entrées)."""
        with self._lock:
            hist = list(self._history)

        if not event_filter:
            return hist[-limit:]

        if event_filter.endswith("*") and event_filter != "*":
            prefix = event_filter[:-1]
            pattern = re.compile(rf'^{re.escape(prefix)}.+$')
            return [e for e in hist[-limit:] if pattern.match(e["event"])]
        return [e for e in hist[-limit:] if e["event"] == event_filter]

    def count_handlers(self) -> int:
        with self._lock:
            return sum(len(h) for h in self._handlers.values())

    def clear(self):
        with self._lock:
            self._handlers.clear()
            self._wildcard_patterns.clear()
            self._history.clear()

    def shutdown(self):
        """Arrêt propre : vide la file d'attente et ferme le thread pool."""
        self._executor.shutdown(wait=True)
        if self._loop and not self._loop.is_closed():
            self._loop.call_soon_threadsafe(self._loop.stop)


# Singleton global (thread-safe)
_bus: Optional[EventBus] = None
_bus_lock = threading.Lock()


def get_bus() -> EventBus:
    global _bus
    with _bus_lock:
        if _bus is None:
            _bus = EventBus()
        return _bus


def reset_bus():
    global _bus
    with _bus_lock:
        if _bus is not None:
            _bus.shutdown()
        _bus = None


# ── Format de message standardisé (Volume 3 : Bus interne & IPC) ──
# Un message Gaia est un dict JSON {id, type, payload, ts} :
#   - id      : identifiant unique (16 hex) — sert à l'ACK/replay du transport
#   - type    : nom d'événement routable (ex: 'vision.ready', 'presence.detected')
#   - payload : données arbitraires JSON-sérialisables
#   - ts      : timestamp d'émission (epoch float)

def make_message(msg_type: str, payload: Any = None) -> dict:
    """Construit un message structuré Gaia {id, type, payload, ts}.

    Utilisé par le bus local comme par le transport réseau (kernel/transport.py)
    pour garantir un format identique sur tout le cluster.
    """
    return {
        "id": uuid.uuid4().hex[:16],
        "type": msg_type,
        "payload": payload,
        "ts": time.time(),
    }


def parse_message(data: Any) -> Optional[dict]:
    """Valide/normalise un message {id, type, payload, ts}.

    Accepte un dict ou une chaîne JSON. Retourne un dict normalisé
    (id/ts complétés si absents) ou None si le message est invalide
    (type manquant ou non-chaîne). Ne lève jamais.
    """
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except Exception:
            return None
    if not isinstance(data, dict) or not isinstance(data.get("type"), str):
        return None
    return {
        "id": data.get("id") or uuid.uuid4().hex[:16],
        "type": data["type"],
        "payload": data.get("payload"),
        "ts": data.get("ts") or time.time(),
    }