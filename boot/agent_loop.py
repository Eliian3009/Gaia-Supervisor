"""
boot/agent_loop — Boucle autonomie Gaia-OS (M14) en tant que KernelService.
Wrappe modules/agent_loop.py avec cycle de vie complet.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "modules") not in sys.path:
    sys.path.insert(0, str(ROOT / "modules"))

from kernel import KernelService, get_ipc


class AgentLoopService(KernelService):
    """Boucle autonomie : Observer → Reason → Act → Verify."""

    _abstract = False
    name = "agent_loop"
    depends = ["config"]

    def on_init(self):
        self._loop = None

    def on_mount(self):
        from agent_loop import GaiaAgentLoop, get_agent_loop

        self._cls = GaiaAgentLoop
        self._get = get_agent_loop

    def on_start(self):
        self._loop = self._get("head") if callable(getattr(self, "_get", None)) else None
        if self._loop is None and getattr(self, "_cls", None):
            try:
                self._loop = self._cls(role="head")
            except Exception:
                self._loop = None

        def _status():
            if self._loop and hasattr(self._loop, "status"):
                return self._loop.status()
            return {"ok": True, "loop": "idle"}

        def _process(payload=None):
            if self._loop and hasattr(self._loop, "process"):
                return self._loop.process(payload or {})
            if self._loop and hasattr(self._loop, "tick"):
                return self._loop.tick()
            return {"ok": True, "note": "agent_loop ready (no-op)"}

        get_ipc().register_api(self.name, {
            "process": _process,
            "status": _status,
        })
        self.bus.emit("agent_loop.ready", {"status": "active", "has_loop": self._loop is not None})

    def on_stop(self):
        if self._loop and hasattr(self._loop, "stop"):
            self._loop.stop()
        self._loop = None
        get_ipc().unregister_api(self.name)
