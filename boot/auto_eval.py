"""
boot/auto_eval — Auto-évaluation Gaia-OS (M14) en tant que KernelService.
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


class AutoEvalService(KernelService):
    """Auto-évaluation Juge/Avocat/Évaluateur."""

    _abstract = False
    name = "auto_eval"
    depends = ["config", "agent_loop"]

    def on_init(self):
        self._eval = None

    def on_mount(self):
        from auto_eval import AutoEvaluator, get_auto_evaluator

        self._cls = AutoEvaluator
        self._get = get_auto_evaluator

    def on_start(self):
        try:
            self._eval = self._get() if callable(getattr(self, "_get", None)) else self._cls()
        except Exception:
            self._eval = self._cls() if getattr(self, "_cls", None) else None

        def _evaluate(payload=None):
            if self._eval is None:
                return {"ok": False, "error": "evaluator unavailable"}
            if hasattr(self._eval, "evaluate"):
                return self._eval.evaluate(payload or {})
            return {"ok": True, "score": 0, "note": "no evaluate()"}

        def _score(payload=None):
            res = _evaluate(payload)
            if isinstance(res, dict):
                return res.get("score", res)
            return res

        get_ipc().register_api(self.name, {
            "evaluate": _evaluate,
            "score": _score,
        })
        self.bus.emit("auto_eval.ready", {"status": "active", "has_eval": self._eval is not None})

    def on_stop(self):
        self._eval = None
        get_ipc().unregister_api(self.name)
