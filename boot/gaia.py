"""
boot/gaia — Ga-ia agent IA en tant que KernelService bootable.
Enregistre Ga-ia dans le noyau au démarrage.
"""

import logging
from typing import Any, Dict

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

    def on_init(self) -> None:
        """Initialise l'agent Gaia (sans le démarrer)."""
        try:
            self._gaia = GaiaAgent()
            log.info("GaiaAgent instancié")
        except Exception as e:
            log.exception("Échec instanciation GaiaAgent")
            raise RuntimeError("Impossible de créer GaiaAgent") from e

    def on_start(self) -> None:
        """Démarre Gaia, l'enregistre sur l'IPC, puis signale la disponibilité."""
        if self._gaia is None:
            raise RuntimeError("GaiaAgent non initialisé (on_init non appelé)")

        # 1. Initialisation interne de Gaia
        try:
            self._gaia.init()
            log.debug("GaiaAgent.init() OK")
        except Exception as e:
            log.exception("Échec GaiaAgent.init()")
            raise RuntimeError("Échec initialisation GaiaAgent") from e

        # 2. Enregistrement IPC AVANT le start (atomicité : si IPC échoue, Gaia ne tourne pas)
        try:
            api = {
                "reason": self._gaia.reason,
                "dispatch": self._gaia.dispatch_task,
                "status": self._gaia.status_dict,
                "tasks": self._gaia.tasks_list,
                "task_status": self._gaia.task_status,
                "find_tool": self._gaia.find_tool,
                "call_tool": self._gaia.call_tool,
                "tool_status": self._gaia.tool_status,
            }
            get_ipc().register_api("gaia", api)
            self._ipc_registered = True
            log.info("API 'gaia' enregistrée sur l'IPC")
        except Exception as e:
            log.exception("Échec enregistrement IPC 'gaia'")
            # Nettoyage : on n'a pas encore appelé start(), donc rien à stop()
            raise RuntimeError("Impossible d'enregistrer l'API Gaia sur l'IPC") from e

        # 3. Démarrage effectif de Gaia
        try:
            self._gaia.start()
            log.info("GaiaAgent démarré")
        except Exception as e:
            log.exception("Échec GaiaAgent.start()")
            # Rollback IPC
            try:
                get_ipc().unregister_api("gaia")
            except Exception:
                log.warning("Échec rollback unregister IPC après échec start")
            self._ipc_registered = False
            raise RuntimeError("Échec démarrage GaiaAgent") from e

        # 4. Signal de disponibilité
        self.bus.emit("gaia.boot.ready", {})
        log.info("Gaia boot ready")

    def on_stop(self) -> None:
        """Arrête Gaia et désenregistre l'API IPC."""
        # 1. Arrêt Gaia
        if self._gaia is not None:
            try:
                self._gaia.stop()
                log.info("GaiaAgent arrêté")
            except Exception:
                log.exception("Erreur lors de l'arrêt de GaiaAgent")

        # 2. Désenregistrement IPC
        if self._ipc_registered:
            try:
                get_ipc().unregister_api("gaia")
                self._ipc_registered = False
                log.info("API 'gaia' désenregistrée de l'IPC")
            except Exception:
                log.exception("Erreur lors du désenregistrement IPC 'gaia'")

        self._gaia = None


# Alias de compatibilité / ré-export direct
GaiaAgentBoot = GaiaBootService