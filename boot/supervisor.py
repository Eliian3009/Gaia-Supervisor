"""
boot/supervisor — Pattern Supervisor (Volume 11) en tant que KernelService bootable.
Enregistre le superviseur dans le noyau au démarrage et expose son API via IPC.
"""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from kernel import KernelService, get_ipc
from kernel.supervisor_agent import (
    SupervisorAgent, get_supervisor_agent, reset_supervisor_agent,
)


class SupervisorBootService(KernelService):
    """Service de démarrage du superviseur multi-agents.

    Wrappe SupervisorAgent avec auto-enregistrement IPC au boot
    (survient au même titre que boot/gaia.py pour Ga-ia).
    """

    _abstract = False
    name = "supervisor_boot"
    depends = ["config"]

    def on_init(self):
        # Unifie singleton get_supervisor_agent() avec l'instance boot.
        reset_supervisor_agent()
        self._sup = get_supervisor_agent()

    def on_start(self):
        try:
            self._sup.init()
            self._sup.start()
        except Exception as exc:
            self.bus.emit("supervisor.boot.error", {"error": str(exc)})
            return
        try:
            get_ipc().register_api("supervisor", {
                "supervise": self._sup.supervise,
                "plan": self._sup.plan,
                "status": self._sup.status,
                "runs": self._sup.runs_list,
                "run": self._sup.run,
            })
        except Exception:
            pass  # IPC optionnel — ne doit jamais faire échouer le boot
        self.bus.emit("supervisor.boot.ready", {})

    def on_stop(self):
        try:
            get_ipc().unregister_api("supervisor")
        except Exception:
            pass
        self._sup.stop()


SupervisorBoot = SupervisorBootService
