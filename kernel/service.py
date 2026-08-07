"""
kernel/service.py — Base KernelService + Registry pour Gaia-OS.
Cycle de vie: CREATED → INIT → MOUNT → START → RUNNING → STOP → DESTROY
"""

import sys
import enum
import time
import logging
from typing import Any, Optional

from .eventbus import get_bus


class ServiceState(enum.Enum):
    CREATED = "created"
    INITIALIZING = "initializing"
    INITIALIZED = "initialized"
    MOUNTING = "mounting"
    MOUNTED = "mounted"
    STARTING = "starting"
    RUNNING = "running"
    STOPPING = "stopping"
    STOPPED = "stopped"
    FAILED = "failed"


class KernelService:
    """Classe de base pour tout service Gaia-OS.
    
    Cycle de vie :
        init() → mount() → start() → stop()
    
    Chaque étape émet des événements sur le bus.
    Sous-classes concrètes seulement (ne pas instancier KernelService directement).
    """

    _abstract = True
    name: str = "unnamed"
    depends: list[str] = []
    state: ServiceState = ServiceState.CREATED
    _kernel = None

    def __init__(self):
        if self.name == "unnamed":
            self.name = type(self).__name__.lower().replace("service", "")
        self._services = ServiceRegistry()
        self.bus = get_bus()
        self.start_time: Optional[float] = None
        self.stop_time: Optional[float] = None
        self._health: dict = {"status": "unknown", "last_check": 0.0}

    # ── Cycle de vie ────────────────────────────────────────────

    def on_init(self):
        """Phase 1 : importation et déclaration des dépendances."""
        pass

    def on_mount(self):
        """Phase 2 : montage des ressources (fichiers, DB, IPC)."""
        pass

    def on_start(self):
        """Phase 3 : démarrage effectif (threads, listeners)."""
        pass

    def on_stop(self):
        """Phase 4 : arrêt propre."""
        pass

    def on_shutdown(self):
        """Phase 5 : nettoyage final (après arrêt complet)."""
        pass

    # ── Méthodes internes ───────────────────────────────────────

    def init(self):
        if self.state != ServiceState.CREATED:
            return
        self.state = ServiceState.INITIALIZING
        try:
            self.on_init()
            self.state = ServiceState.INITIALIZED
            self.bus.emit(f"service.{self.name}.init", {"name": self.name})
        except Exception as e:
            self.state = ServiceState.FAILED
            self.bus.emit(f"service.{self.name}.error", {"phase": "init", "error": str(e)})
            raise

    def mount(self):
        if self.state not in (ServiceState.INITIALIZED, ServiceState.MOUNTED):
            self.init()  # auto-init si nécessaire
        self.state = ServiceState.MOUNTING
        try:
            self.on_mount()
            self.state = ServiceState.MOUNTED
            self.bus.emit(f"service.{self.name}.mount", {"name": self.name})
        except Exception as e:
            self.state = ServiceState.FAILED
            self.bus.emit(f"service.{self.name}.error", {"phase": "mount", "error": str(e)})
            raise

    def start(self):
        if self.state not in (ServiceState.MOUNTED, ServiceState.RUNNING):
            self.mount()
        self.state = ServiceState.STARTING
        try:
            self.on_start()
            self.start_time = time.time()
            self.state = ServiceState.RUNNING
            self._health["status"] = "ok"
            self._health["last_check"] = self.start_time
            self.bus.emit(f"service.{self.name}.start", {"name": self.name})
        except Exception as e:
            self.state = ServiceState.FAILED
            self.bus.emit(f"service.{self.name}.error", {"phase": "start", "error": str(e)})
            raise

    def stop(self):
        if self.state == ServiceState.STOPPED:
            return
        self.state = ServiceState.STOPPING
        try:
            self.on_stop()
            self.stop_time = time.time()
            self.state = ServiceState.STOPPED
            self.bus.emit(f"service.{self.name}.stop", {"name": self.name})
        except Exception as e:
            self.state = ServiceState.FAILED
            self.bus.emit(f"service.{self.name}.error", {"phase": "stop", "error": str(e)})
            raise

    def restart(self):
        self.stop()
        self.start()

    # ── Utilitaires ─────────────────────────────────────────────

    @property
    def uptime(self) -> float:
        if self.start_time is None:
            return 0.0
        return time.time() - self.start_time

    @property
    def is_running(self) -> bool:
        return self.state == ServiceState.RUNNING

    @property
    def is_failed(self) -> bool:
        return self.state == ServiceState.FAILED

    def health_check(self) -> dict:
        """Retourne l'état de santé du service."""
        elapsed = time.time() - self._health["last_check"]
        return {
            "name": self.name,
            "state": self.state.value,
            "uptime": round(self.uptime, 1),
            "status": self._health["status"],
            "since_last_check": round(elapsed, 1),
        }


class ServiceRegistry:
    """Registre global des services.
    
    - Enregistrement automatique par scan de dossier
    - Ordre de lancement par dépendances (topological sort)
    """

    def __init__(self):
        self._services: dict[str, KernelService] = {}
        self._start_order: list[str] = []

    def register(self, service: KernelService, replace=False):
        """Enregistre un service dans le registre."""
        if service.name in self._services and not replace:
            raise ValueError(f"Service '{service.name}' déjà enregistré")
        self._services[service.name] = service
        self._start_order = []  # invalidé

    def get(self, name: str) -> Optional[KernelService]:
        return self._services.get(name)

    def all(self) -> dict[str, KernelService]:
        return dict(self._services)

    def running(self) -> list[KernelService]:
        return [s for s in self._services.values() if s.is_running]

    def running_count(self) -> int:
        return len(self.running())

    def failed(self) -> list[KernelService]:
        return [s for s in self._services.values() if s.is_failed]

    def failed_count(self) -> int:
        return len(self.failed())

    def names(self) -> list[str]:
        return list(self._services.keys())

    # ── Résolution d'ordre ──────────────────────────────────────

    def resolve_order(self) -> list[str]:
        """Tri topologique par dépendance."""
        if self._start_order:
            return self._start_order

        visited = set()
        order = []
        temp = set()

        def visit(name):
            if name in order:
                return
            if name in temp:
                raise ValueError(f"Dépendance cyclique: {name}")
            svc = self._services.get(name)
            if not svc:
                return  # dépendance manquante, warning silencieux
            temp.add(name)
            for dep in svc.depends:
                visit(dep)
            temp.remove(name)
            if name not in order:
                order.append(name)

        for name in list(self._services.keys()):
            visit(name)

        self._start_order = order
        return order

    # ── Lifecycle batch ─────────────────────────────────────────

    def init_all(self):
        for name in self.resolve_order():
            svc = self._services[name]
            if svc.state == ServiceState.CREATED:
                svc.init()

    def mount_all(self):
        for name in self.resolve_order():
            svc = self._services[name]
            if svc.state in (ServiceState.INITIALIZED, ServiceState.CREATED):
                svc.mount()

    def start_all(self):
        for name in self.resolve_order():
            svc = self._services[name]
            if svc.state == ServiceState.MOUNTED:
                svc.start()

    def stop_all(self):
        for name in reversed(self.resolve_order()):
            svc = self._services.get(name)
            if svc and svc.is_running:
                svc.stop()


# Singleton global
_registry: ServiceRegistry | None = None


def get_registry() -> ServiceRegistry:
    global _registry
    if _registry is None:
        _registry = ServiceRegistry()
    return _registry


def reset_registry():
    global _registry
    _registry = None
