"""
kernel/ipc.py — Communication inter-services pour Gaia-OS.
Pattern RPC simple entre services du noyau.
"""

import json
import threading
from typing import Any, Callable, Dict, List


class IPCError(Exception):
    """Erreur IPC."""
    pass


class IPC:
    """Bus de communication inter-services.
    
    Un service expose des méthodes via register_api().
    Un autre service les appelle via call().
    
    Thread-safe : toutes les méthodes publiques sont protégées par un verrou réentrant.
    """

    def __init__(self):
        self._apis: Dict[str, Dict[str, Callable[..., Any]]] = {}
        self._lock = threading.RLock()

    def register_api(self, service_name: str, methods: Dict[str, Callable[..., Any]]):
        """Enregistre les méthodes exposées d'un service.
        
        Args:
            service_name: Nom unique du service.
            methods: Dictionnaire {nom_méthode: callable}.
            
        Raises:
            IPCError: Si methods n'est pas un dict ou contient des valeurs non-callables.
        """
        if not isinstance(methods, dict):
            raise IPCError("methods doit être un dictionnaire")
        for name, fn in methods.items():
            if not callable(fn):
                raise IPCError(f"'{name}' n'est pas callable")
        
        with self._lock:
            if service_name in self._apis:
                self._apis[service_name].update(methods)
            else:
                # Copie superficielle pour isoler des mutations externes
                self._apis[service_name] = dict(methods)

    def unregister_api(self, service_name: str):
        """Retire un service du bus."""
        with self._lock:
            self._apis.pop(service_name, None)

    def call(self, service: str, method: str, *args, **kwargs) -> Any:
        """Appelle une méthode d'un service enregistré (synchrone).
        
        Args:
            service: Nom du service cible.
            method: Nom de la méthode à invoquer.
            *args, **kwargs: Arguments transmis à la méthode.
            
        Returns:
            La valeur de retour de la méthode appelée.
            
        Raises:
            IPCError: Si le service ou la méthode n'existe pas.
            Exception: Toute exception levée par la méthode cible (propagée telle quelle).
        """
        with self._lock:
            svc = self._apis.get(service)
            if not svc:
                raise IPCError(f"Service '{service}' non trouvé")
            fn = svc.get(method)
            if not fn:
                raise IPCError(f"Méthode '{method}' non trouvée sur '{service}'")
        
        # Exécution hors verrou pour éviter les deadlocks si la méthode appelle d'autres IPC
        try:
            return fn(*args, **kwargs)
        except Exception as e:
            # Enrichir le contexte sans masquer l'exception originale
            raise IPCError(f"Erreur dans {service}.{method}: {e}") from e

    def list_apis(self) -> Dict[str, List[str]]:
        """Liste toutes les API disponibles.
        
        Returns:
            Dictionnaire {service: [méthode1, méthode2, ...]}.
            Copie défensive : le dictionnaire et les listes retournés sont nouveaux.
        """
        with self._lock:
            return {
                name: list(methods.keys())
                for name, methods in self._apis.items()
            }


# Singleton thread-safe
_ipc: IPC | None = None
_ipc_lock = threading.Lock()


def get_ipc() -> IPC:
    """Retourne l'instance singleton du bus IPC (création paresseuse, thread-safe)."""
    global _ipc
    if _ipc is None:
        with _ipc_lock:
            if _ipc is None:  # Double-checked locking
                _ipc = IPC()
    return _ipc


def reset_ipc():
    """Réinitialise le singleton (principalement pour les tests)."""
    global _ipc
    with _ipc_lock:
        _ipc = None