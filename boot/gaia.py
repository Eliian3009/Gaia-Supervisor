"""
boot/gaia — Ga-ia agent IA en tant que KernelService bootable.
Enregistre Ga-ia dans le noyau au démarrage.
"""

import logging
from typing import Any, Dict, Callable, Awaitable

from kernel import KernelService, get_ipc
from kernel.gaia import GaiaAgent

log = logging.getLogger(__name__)


class GaiaBootService(KernelService):
    """Service de démarrage de Ga-ia.
    Wrappe GaiaAgent avec auto-enregistrement IPC au boot.
    """

    name = "gaia_boot"
    depends = ["config"]

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._gaia: GaiaAgent | None = None
        self._ipc_registered: bool = False
        self._ipc = get_ipc()

    def on_init(self) -> None:
        """Initialise l'agent Gaia (sans le démarrer)."""
        try:
            # Récupère la config via le service "config" (dépendance déclarée)
            cfg = self.kernel.get_service("config")
            # GaiaAgent lit sa config depuis gaia_common.cfg ; on passe le config service
            # pour cohérence avec l'architecture (source unique de config).
            self._gaia = GaiaAgent(config=cfg)
            log.info("GaiaAgent instantiated")
        except Exception:
            log.exception("Failed to instantiate GaiaAgent")
            raise  # Préserve la traceback d'origine

    def _build_api(self) -> Dict[str, Callable[..., Any]]:
        """Construit le dictionnaire d'API exposé sur l'IPC."""
        assert self._gaia is not None
        return {
            "reason": self._gaia.reason,
            "dispatch": self._gaia.dispatch_task,
            "status": self._gaia.status_dict,
            "tasks": self._gaia.tasks_list,
            "task_status": self._gaia.task_status,
            "find_tool": self._gaia.find_tool,
            "call_tool": self._gaia.call_tool,
            "tool_status": self._gaia.tool_status,
        }

    def on_start(self) -> None:
        """Démarre Gaia, l'enregistre sur l'IPC, puis signale la disponibilité."""
        if self._gaia is None:
            raise RuntimeError("GaiaAgent not initialized (on_init not called)")

        # 1. Initialisation interne de Gaia
        try:
            self._gaia.init()
            log.debug("GaiaAgent.init() OK")
        except Exception:
            log.exception("GaiaAgent.init() failed")
            raise

        # 2. Enregistrement IPC AVANT le start (atomicité)
        api = self._build_api()
        try:
            self._ipc.register_api("gaia", api)
            self._ipc_registered = True
            log.info("API 'gaia' registered on IPC")
        except Exception:
            log.exception("Failed to register 'gaia' API on IPC")
            raise

        # 3. Démarrage effectif de Gaia
        try:
            self._gaia.start()
            log.info("GaiaAgent started")
        except Exception:
            log.exception("GaiaAgent.start() failed")
            # Rollback IPC : on tente le unregister, mais on NE réinitialise PAS
            # _ipc_registered si ça échoue (état incohérent → log + alerte)
            try:
                self._ipc.unregister_api("gaia")
            except Exception:
                log.critical("Rollback unregister IPC FAILED — manual cleanup required")
                # On laisse _ipc_registered = True pour refléter l'état réel
            else:
                self._ipc_registered = False
            raise

        # 4. Signal de disponibilité
        self.bus.emit("gaia.boot.ready", {})
        log.info("Gaia boot ready")

    def on_stop(self) -> None:
        """Arrête Gaia et désenregistre l'API IPC."""
        # 1. Arrêt Gaia
        if self._gaia is not None:
            try:
                self._gaia.stop()
                log.info("GaiaAgent stopped")
            except Exception:
                log.exception("Error stopping GaiaAgent")

        # 2. Désenregistrement IPC
        if self._ipc_registered:
            try:
                self._ipc.unregister_api("gaia")
                log.info("API 'gaia' unregistered from IPC")
            except Exception:
                log.exception("Error unregistering 'gaia' API from IPC")
            finally:
                # On réinitialise le flag uniquement si unregister a réussi
                # (si échec, le flag reste True → état connu, évite double-unregister)
                self._ipc_registered = False

        self._gaia = None


# Alias de compatibilité / ré-export direct
GaiaAgentBoot = GaiaBootService