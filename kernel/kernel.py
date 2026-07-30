"""
kernel/kernel.py — Kernel singleton Gaia-OS.
Point d'accès central : services, bus, config, cycle de vie.
"""

import os
import sys
import time
from pathlib import Path
from typing import Optional

from .service import KernelService, get_registry
from .eventbus import get_bus, EventBus


class Kernel:
    """Singleton noyau Gaia-OS.
    
    Propriétés :
        - registry : ServiceRegistry (tous les services enregistrés)
        - bus      : EventBus (pub/sup système)
        - root     : Path (racine du projet)
        - state    : str (boot/running/stopping)
    
    Usage :
        kernel = Kernel()
        await kernel.boot()  # init → mount → start
    """

    STATE_CREATED = "created"
    STATE_BOOTING = "booting"
    STATE_RUNNING = "running"
    STATE_STOPPING = "stopping"
    STATE_STOPPED = "stopped"

    _instance: Optional['Kernel'] = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, root: str = None):
        if hasattr(self, '_initialized'):
            return
        self._initialized = True

        self.root = Path(root or os.getcwd()).resolve()
        self.state = self.STATE_CREATED
        self.boot_time: Optional[float] = None
        self.errors: list[dict] = []

        # Composants noyau
        self.bus = get_bus()
        self.registry = get_registry()
        self._services_path = self.root / "boot"

    # ── Boot ────────────────────────────────────────────────────

    def boot(self, discover: bool = True) -> bool:
        """Séquence de boot complète.
        
        1. init()   → imports, déclarations
        2. mount()  → ressources, fichiers, IPC
        3. start()  → services actifs
        4. ready()  → signal system.ready
        """
        self.state = self.STATE_BOOTING
        self.boot_time = time.time()
        self.bus.emit("system.booting", {"root": str(self.root)})

        try:
            # 1. INIT — découverte + import des services
            if discover:
                self._discover_services()

            # 2. INIT — init() sur tous les services
            self.registry.init_all()

            # 3. MOUNT — ressources
            self.registry.mount_all()

            # 4. START — démarrage effectif
            self.registry.start_all()

            # 5. READY
            self.state = self.STATE_RUNNING
            self.bus.emit("system.ready", {
                "uptime": round(time.time() - self.boot_time, 2),
                "services": len(self.registry.all()),
                "root": str(self.root),
            })
            return True

        except Exception as e:
            self.errors.append({
                "phase": self.state,
                "error": str(e),
                "time": time.time(),
            })
            self.bus.emit("system.error", {"error": str(e)})
            raise

    def shutdown(self):
        """Arrêt complet du système."""
        self.state = self.STATE_STOPPING
        self.bus.emit("system.shutdown", {"reason": "user_request"})
        self.registry.stop_all()
        self.state = self.STATE_STOPPED
        self.bus.emit("system.stopped", {"uptime": round(self.uptime, 1)})

    def _discover_services(self):
        """Découvre et enregistre automatiquement les services dans boot/."""
        import importlib
        from .service import KernelService, ServiceRegistry

        boot_dir = self._services_path
        if not boot_dir.exists():
            return

        sys.path.insert(0, str(self.root))

        # Scanner les fichiers .py dans boot/
        discovered = {}
        for f in sorted(boot_dir.iterdir()):
            if f.is_file() and f.name.endswith(".py") and f.name != "__init__.py":
                mod_name = f"boot.{f.stem}"
                try:
                    mod = importlib.import_module(mod_name)
                    # Cherche une classe KernelService dans le module
                    for attr_name in dir(mod):
                        attr = getattr(mod, attr_name)
                        if isinstance(attr, type) and issubclass(attr, KernelService) \
                                and attr != KernelService and not getattr(attr, '_abstract', False):
                            instance = attr()
                            discovered[instance.name] = instance
                except Exception as e:
                    self.errors.append({
                        "phase": "discover",
                        "module": mod_name,
                        "error": str(e),
                    })

        # Enregistrer dans l'ordre de dépendance
        for name in sorted(discovered.keys()):
            self.registry.register(discovered[name])

    # ── Status ──────────────────────────────────────────────────

    def status(self) -> dict:
        """État complet du système."""
        services = self.registry.all()
        return {
            "state": self.state,
            "uptime": round(self.uptime, 1),
            "services": {
                "total": len(services),
                "running": self.registry.running_count(),
                "failed": self.registry.failed_count(),
                "names": sorted(services.keys()),
            },
            "events": self.bus.count_handlers(),
            "errors": len(self.errors),
        }

    @property
    def uptime(self) -> float:
        if self.boot_time is None:
            return 0.0
        return time.time() - self.boot_time

    @property
    def is_running(self) -> bool:
        return self.state == self.STATE_RUNNING


# Singleton global
def get_kernel() -> Kernel:
    return Kernel()
