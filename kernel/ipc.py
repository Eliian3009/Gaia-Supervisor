"""
kernel/ipc.py — Communication inter-services pour Gaia-OS.
Pattern RPC simple entre services du noyau.
"""

import json
import inspect
from typing import Any, Callable


class IPCError(Exception):
    """Erreur IPC."""
    pass


class IPC:
    """Bus de communication inter-services.
    
    Un service expose des méthodes via register_api().
    Un autre service les appelle via call().
    """

    def __init__(self):
        self._apis: dict[str, dict[str, Callable]] = {}

    def register_api(self, service_name: str, methods: dict[str, Callable]):
        """Enregistre les méthodes exposées d'un service."""
        if service_name in self._apis:
            self._apis[service_name].update(methods)
        else:
            self._apis[service_name] = dict(methods)

    def unregister_api(self, service_name: str):
        self._apis.pop(service_name, None)

    def call(self, service: str, method: str, *args, **kwargs) -> Any:
        """Appelle une méthode d'un service enregistré (synchrone)."""
        svc = self._apis.get(service)
        if not svc:
            raise IPCError(f"Service '{service}' non trouvé")
        fn = svc.get(method)
        if not fn:
            raise IPCError(f"Méthode '{method}' non trouvée sur '{service}'")
        return fn(*args, **kwargs)

    def list_apis(self) -> dict[str, list[str]]:
        """Liste toutes les API disponibles."""
        return {
            name: list(methods.keys())
            for name, methods in self._apis.items()
        }


# Singleton
_ipc: IPC | None = None


def get_ipc() -> IPC:
    global _ipc
    if _ipc is None:
        _ipc = IPC()
    return _ipc


def reset_ipc():
    global _ipc
    _ipc = None
