"""
boot/agent_loop — Boucle autonomie Gaia-OS (M14) en tant que KernelService.
Wrappe modules/agent_loop.py avec cycle de vie complet.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(ROOT / "modules") not in sys.path:
    sys.path.insert(0, str(ROOT / "modules"))

from kernel import KernelService, get_ipc


class AgentLoopService(KernelService):
    """Boucle autonomie : Observer → Reason → Act → Verify."""

    name = "agent_loop"
    depends = ["config"]

    def on_init(self):
        self._loop = None

    def on_mount(self):
        from agent_loop import AgentLoop, AgentLoopManager
        self._cls = AgentLoop
        self._manager = AgentLoopManager()

    def on_start(self):
        self._loop = self._manager
        self.bus.emit("agent_loop.ready", {"status": "active"})
        # Expose IPC
        get_ipc().register_api(self.name, {
            "process": self._manager.process,
            "status": self._manager.status if hasattr(self._manager, 'status') else lambda: {"ok": True},
        })

    def on_stop(self):
        if self._loop and hasattr(self._loop, 'stop'):
            self._loop.stop()
        self._loop = None
        get_ipc().unregister_api(self.name)
