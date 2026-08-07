"""
kernel/kernel.py — Kernel singleton Gaia-OS.
Point d'accès central : services, bus, config, cycle de vie.
"""

import os
import sys
import time
from pathlib import Path
from typing import Optional, Dict, Any

from .service import KernelService, get_registry
from .eventbus import get_bus


class Kernel:
    """Singleton noyau Gaia-OS.
    
    Propriétés :
        - registry : ServiceRegistry (tous les services enregistrés)
        - bus      : EventBus (pub/sub système)
        - root     : Path (racine du projet)
        - state    : str (created/booting/running/stopping/stopped/failed)
    
    Usage :
        kernel = Kernel()
        await kernel.boot()  # init → mount → start
    """

    STATE_CREATED = "created"
    STATE_BOOTING = "booting"
    STATE_RUNNING = "running"
    STATE_STOPPING = "stopping"
    STATE_STOPPED = "stopped"
    STATE_FAILED = "failed"

    _instance: Optional['Kernel'] = None
    _sys_path_injected: bool = False

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, root: Optional[str] = None):
        if hasattr(self, '_initialized'):
            return
        self._initialized = True

        # Résolution racine : priorité paramètre > variable d'env > gaia_common.cfg > cwd
        self.root = self._resolve_root(root)
        self.state = self.STATE_CREATED
        self.boot_time: Optional[float] = None
        self.errors: list[Dict[str, Any]] = []

        # Composants noyau
        self.bus = get_bus()
        self.registry = get_registry()
        self._services_path = self.root / "boot"

    @staticmethod
    def _resolve_root(explicit_root: Optional[str]) -> Path:
        """Résout la racine projet selon la hiérarchie de config Gaia."""
        if explicit_root:
            return Path(explicit_root).resolve()
        
        # 1. Variable d'environnement (pour tests/containers)
        env_root = os.getenv("GAIA_ROOT")
        if env_root:
            return Path(env_root).resolve()
        
        # 2. Config centralisée gaia_common.cfg (source unique de vérité)
        try:
            from gaia_common.cfg import get_config  # type: ignore
            cfg_root = get_config().get("kernel", {}).get("root")
            if cfg_root:
                return Path(cfg_root).resolve()
        except Exception:
            pass  # fallback silencieux
        
        # 3. Répertoire de travail (dernier recours)
        return Path.cwd().resolve()

    # ── Boot ────────────────────────────────────────────────────

    def boot(self, discover: bool = True) -> bool:
        """Séquence de boot complète.
        
        1. init()   → imports, déclarations
        2. mount()  → ressources, fichiers, IPC
        3. start()  → services actifs
        4. ready()  → signal system.ready
        """
        if self.state not in (self.STATE_CREATED, self.STATE_STOPPED):
            raise RuntimeError(f"Boot impossible depuis l'état '{self.state}'")

        # Reset pour reboot propre
        self.errors.clear()
        self.boot_time = time.time()
        self.state = self.STATE_BOOTING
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
            self.state = self.STATE_FAILED
            self.errors.append({
                "phase": self.state,
                "error": str(e),
                "time": time.time(),
            })
            self.bus.emit("system.error", {"error": str(e), "phase": "boot"})
            raise

    def shutdown(self):
        """Arrêt complet du système (idempotent, tolérant aux pannes)."""
        if self.state in (self.STATE_STOPPING, self.STATE_STOPPED):
            return

        self.state = self.STATE_STOPPING
        self.bus.emit("system.shutdown", {"reason": "user_request"})

        # Arrêt best-effort : on continue même si un service plante
        try:
            self.registry.stop_all()
        except Exception as e:
            self.errors.append({
                "phase": "shutdown",
                "error": str(e),
                "time": time.time(),
            })
            self.bus.emit("system.error", {"error": str(e), "phase": "shutdown"})

        self.state = self.STATE_STOPPED
        uptime = round(self.uptime, 1) if self.boot_time else 0.0
        self.bus.emit("system.stopped", {"uptime": uptime})

    def _discover_services(self):
        """Découvre et enregistre automatiquement les services dans boot/."""
        import importlib
        from .service import KernelService

        boot_dir = self._services_path
        if not boot_dir.exists():
            return

        # Injection unique du root dans sys.path
        if not Kernel._sys_path_injected:
            sys.path.insert(0, str(self.root))
            Kernel._sys_path_injected = True

        discovered = {}
        for f in sorted(boot_dir.iterdir()):
            if f.is_file() and f.name.endswith(".py") and f.name != "__init__.py":
                mod_name = f"boot.{f.stem}"
                try:
                    mod = importlib.import_module(mod_name)
                    for attr_name in dir(mod):
                        attr = getattr(mod, attr_name)
                        if (isinstance(attr, type) and issubclass(attr, KernelService)
                                and attr != KernelService and not getattr(attr, '_abstract', False)):
                            instance = attr()
                            discovered[instance.name] = instance
                except Exception as e:
                    self.errors.append({
                        "phase": "discover",
                        "module": mod_name,
                        "error": str(e),
                    })

        # Enregistrement dans l'ordre alphabétique (le registry gère les dépendances)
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