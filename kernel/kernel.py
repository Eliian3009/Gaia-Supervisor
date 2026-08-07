"""
kernel/kernel.py — Kernel singleton Gaia-OS.
Point d'accès central : services, bus, config, cycle de vie.
"""

import os
import sys
import time
from pathlib import Path
from typing import Optional, Dict, Any

from .service import KernelService, get_registry, SHUTDOWN_BUDGET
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
    STATE_DEGRADED = "degraded"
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

            # 2. Phases de cycle de vie avec garde-fou (Volume 1) :
            #    un service critique en échec 3× de suite → mode dégradé,
            #    le boot continue et le rapport le signale.
            self._guarded_phase("init")
            self._guarded_phase("mount")
            self._guarded_phase("start")

            # 3. READY (ou DEGRADED si un service critique a échoué 3×)
            if self.state == self.STATE_DEGRADED:
                self.bus.emit("system.degraded", {
                    "uptime": round(time.time() - self.boot_time, 2),
                    "services": len(self.registry.all()),
                    "root": str(self.root),
                    "errors": len(self.errors),
                })
            else:
                self.state = self.STATE_RUNNING
            self.bus.emit("system.ready", {
                "uptime": round(time.time() - self.boot_time, 2),
                "services": len(self.registry.all()),
                "root": str(self.root),
                "degraded": self.state == self.STATE_DEGRADED,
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

    def _guarded_phase(self, phase: str) -> None:
        """Garde-fou Volume 1 : exécute une phase de boot service par service,
        avec 3 tentatives max par service.

        Comportement inchangé quand tout va bien (ordre = résolution de
        dépendances, filtres d'état identiques à init_all/mount_all/start_all).
        Différence : si un service échoue 3× de suite, le kernel bascule en
        mode dégradé au lieu de faire échouer tout le boot, et l'événement est
        journalisé clairement (bus + gaia_common.log_event).
        """
        from .service import ServiceState

        for name in self.registry.resolve_order():
            svc = self.registry.get(name)
            if svc is None:
                continue
            # Filtres d'état identiques aux méthodes batch du registry
            if phase == "init" and svc.state != ServiceState.CREATED:
                continue
            if phase == "mount" and svc.state not in (ServiceState.INITIALIZED, ServiceState.CREATED):
                continue
            if phase == "start" and svc.state != ServiceState.MOUNTED:
                continue

            last_err = None
            for attempt in range(1, 4):
                try:
                    getattr(svc, phase)()
                    last_err = None
                    break
                except Exception as e:
                    last_err = e
                    self.errors.append({
                        "phase": phase,
                        "service": svc.name,
                        "attempt": attempt,
                        "error": str(e),
                        "time": time.time(),
                    })
                    if attempt < 3:
                        # Remise à CREATED pour permettre une vraie retentative
                        svc.state = ServiceState.CREATED
                        time.sleep(0.5 * attempt)  # backoff léger

            if last_err is not None:
                # 3 échecs → mode dégradé (le boot continue avec les autres)
                self.state = self.STATE_DEGRADED
                self.bus.emit("system.error", {
                    "error": str(last_err),
                    "phase": phase,
                    "service": svc.name,
                    "degraded": True,
                })
                try:
                    from core.gaia_common import log_event
                    log_event(
                        "boot",
                        f"Service critique '{svc.name}' en échec 3× de suite "
                        f"(phase '{phase}') → MODE DÉGRADÉ : {last_err}",
                        kind="error",
                    )
                except Exception:
                    pass

    def shutdown(self):
        """Arrêt complet du système (idempotent, tolérant aux pannes).

        Volume 6 — arrêt gracieux : le superviseur est arrêté en premier
        (évite de relancer un enfant pendant l'arrêt), puis stop() de tous
        les services avec join borné (budget total 5 s, 3 s max/service),
        puis audit des threads daemon orphelins (avertissement).
        """
        if self.state in (self.STATE_STOPPING, self.STATE_STOPPED):
            return

        self.state = self.STATE_STOPPING
        self.bus.emit("system.shutdown", {"reason": "user_request"})

        # 0. Superviseur d'abord : plus aucune relance pendant l'arrêt
        try:
            from .service import stop_supervisor
            stop_supervisor(timeout=3.0)
        except Exception:
            pass

        # 1. Arrêt best-effort des services, budget global 5 s (Volume 6)
        started = time.time()
        try:
            self.registry.stop_all()
        except Exception as e:
            self.errors.append({
                "phase": "shutdown",
                "error": str(e),
                "time": time.time(),
            })
            self.bus.emit("system.error", {"error": str(e), "phase": "shutdown"})
        shutdown_elapsed = time.time() - started
        if shutdown_elapsed >= SHUTDOWN_BUDGET:
            self.errors.append({
                "phase": "shutdown",
                "error": f"shutdown lent : {shutdown_elapsed:.2f}s (budget {SHUTDOWN_BUDGET}s)",
                "time": time.time(),
            })

        # 2. Audit des threads daemon orphelins (Volume 6)
        try:
            from .service import warn_orphan_threads
            warn_orphan_threads()
        except Exception:
            pass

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
            "degraded": self.state == self.STATE_DEGRADED,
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
        # Le mode dégradé reste un système "en marche" (services partiels).
        return self.state in (self.STATE_RUNNING, self.STATE_DEGRADED)


# Singleton global
def get_kernel() -> Kernel:
    return Kernel()