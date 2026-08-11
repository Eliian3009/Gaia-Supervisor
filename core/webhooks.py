"""core/webhooks.py — V175 : webhooks & événements.

Expose des webhooks HTTP (sur l'API publique V172) et un registre
d'événements internes -> actions Gaia. Un webhook reçu déclenche une
action via le moteur de règles (V148) ou un callback enregistré.

  - register(event, action_fn) : lie un événement interne à une action
  - emit(event, payload)        : déclenche toutes les actions liées
  - handle_webhook(name, body)  : point d'entrée webhook (appelé par V172)
  - list_hooks()                : webhooks déclarés

Sécurité Trust=0 :
  - Les webhooks sont activés seulement si GAIA_WEBHOOKS=1 (désactivé par défaut).
  - Aucun webhook ne peut exécuter de code arbitraire : seules les actions
    enregistrées (allowlist) sont appelées.
"""
from __future__ import annotations

import threading
from typing import Any, Callable, Dict, List, Optional

_HOOKS: Dict[str, List[Callable[[Dict[str, Any]], Any]]] = {}
_LOCK = threading.RLock()
_ENABLED = False


def enable() -> Dict[str, Any]:
    global _ENABLED
    _ENABLED = True
    return {"ok": True, "enabled": True}


def disable() -> Dict[str, Any]:
    global _ENABLED
    _ENABLED = False
    return {"ok": True, "enabled": False}


def is_enabled() -> bool:
    return _ENABLED


def register(event: str, action_fn: Callable[[Dict[str, Any]], Any]) -> Dict[str, Any]:
    """Lie un événement interne à une action (callback)."""
    if not callable(action_fn):
        return {"ok": False, "error": "action_fn doit être callable"}
    with _LOCK:
        _HOOKS.setdefault(event, []).append(action_fn)
    return {"ok": True, "event": event, "count": len(_HOOKS[event])}


def emit(event: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Déclenche toutes les actions liées à un événement interne."""
    payload = payload or {}
    with _LOCK:
        actions = list(_HOOKS.get(event, []))
    results = []
    for fn in actions:
        try:
            results.append({"ok": True, "result": fn(payload)})
        except Exception as exc:
            results.append({"ok": False, "error": str(exc)[:120]})
    return {"ok": True, "event": event, "triggered": len(actions), "results": results}


def handle_webhook(name: str, body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Point d'entrée webhook (appelé par l'API publique V172).

    Désactivé par défaut (Trust=0) : refuse tout traitement si non activé.
    """
    if not _ENABLED:
        return {"ok": False, "error": "webhooks désactivés (GAIA_WEBHOOKS=1 requis)"}
    body = body or {}
    # un webhook = un événement externe -> on émet l'événement correspondant
    return emit(f"webhook:{name}", body)


def list_hooks() -> Dict[str, Any]:
    with _LOCK:
        return {"ok": True, "enabled": _ENABLED,
                "events": {k: len(v) for k, v in _HOOKS.items()}}


if __name__ == "__main__":
    import json
    print(json.dumps(list_hooks(), indent=2, ensure_ascii=False, default=str))
