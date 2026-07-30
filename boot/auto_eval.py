"""
boot/auto_eval — Auto-évaluation Gaia-OS (M14) en tant que KernelService.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(ROOT / "modules") not in sys.path:
    sys.path.insert(0, str(ROOT / "modules"))

from kernel import KernelService, get_ipc


class AutoEvalService(KernelService):
    """Auto-évaluation Juge/Avocat/Évaluateur."""

    name = "auto_eval"
    depends = ["config", "agent_loop"]

    def on_init(self):
        self._eval = None

    def on_mount(self):
        from auto_eval import AutoEvaluator
        self._cls = AutoEvaluator

    def on_start(self):
        from auto_eval import eval_score as score_fn
        self._eval = self._cls() if self._cls else None
        self.bus.emit("auto_eval.ready", {"status": "active"})
        get_ipc().register_api(self.name, {
            "evaluate": self._eval.evaluate if self._eval and hasattr(self._eval, 'evaluate') else lambda x: {"score": 0},
            "score": score_fn,
        })

    def on_stop(self):
        self._eval = None
        get_ipc().unregister_api(self.name)
