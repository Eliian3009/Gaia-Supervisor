"""
boot/gaia — Ga-ia agent IA en tant que KernelService bootable.
Enregistre Ga-ia dans le noyau au démarrage.
"""

from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

import sys
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from kernel import KernelService, get_ipc
from kernel.gaia import GaiaAgent


class GaiaBootService(KernelService):
    """Service de démarrage de Ga-ia.
    Wrappe GaiaAgent avec auto-enregistrement IPC au boot.
    """

    name = "gaia_boot"
    depends = ["config"]

    def on_init(self):
        self._gaia = GaiaAgent()

    def on_start(self):
        # Initialiser Ga-ia
        self._gaia.init()
        self._gaia.start()

        # Exposer via IPC
        get_ipc().register_api("gaia", {
            "reason": self._gaia.reason,
            "dispatch": self._gaia.dispatch_task,
            "status": self._gaia.status_dict,
            "tasks": self._gaia.tasks_list,
            "task_status": self._gaia.task_status,
            "find_tool": self._gaia.find_tool,
            "call_tool": self._gaia.call_tool,
            "tool_status": self._gaia.tool_status,
        })

        self.bus.emit("gaia.boot.ready", {})

    def on_stop(self):
        self._gaia.stop()
        get_ipc().unregister_api("gaia")


# Ré-export direct pour accès simple
GaiaAgentBoot = GaiaBootService
