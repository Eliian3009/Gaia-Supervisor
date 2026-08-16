"""
boot/gaia — Ga-ia agent IA en tant que KernelService bootable.
Enregistre Ga-ia dans le noyau au démarrage.
"""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from kernel import KernelService, get_ipc
from kernel.gaia import GaiaAgent, get_gaia_agent, reset_gaia_agent


class GaiaBootService(KernelService):
    """Service de démarrage de Ga-ia.
    Wrappe GaiaAgent avec auto-enregistrement IPC au boot.
    """

    _abstract = False
    name = "gaia_boot"
    depends = ["config"]

    def on_init(self):
        # Unifie singleton get_gaia_agent() avec l'instance boot.
        reset_gaia_agent()
        self._gaia = get_gaia_agent()

    def on_start(self):
        try:
            self._gaia.init()
            self._gaia.start()
        except Exception as exc:
            self.bus.emit("gaia.boot.error", {"error": str(exc)})
            return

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
        self.bus.emit("gaia.ready", {"name": self._gaia.name})

    def on_stop(self):
        self._gaia.stop()
        get_ipc().unregister_api("gaia")


GaiaAgentBoot = GaiaBootService
