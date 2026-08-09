"""
boot/config — Service de configuration minimal pour le noyau.
Satisfait depends=["config"] des autres services boot.
"""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from kernel import KernelService, get_ipc


class ConfigService(KernelService):
    """Expose gaia_common.cfg / load_cfg via IPC."""

    _abstract = False
    name = "config"
    depends: list[str] = []

    def on_init(self):
        self._cfg = {}
        try:
            from core.gaia_common import load_cfg

            self._cfg = load_cfg()
        except Exception as exc:
            self._cfg = {"error": str(exc)}

    def on_start(self):
        get_ipc().register_api("config", {
            "get": self.get,
            "all": self.all,
            "status": lambda: {"ok": True, "keys": list(self._cfg.keys())},
        })
        self.bus.emit("config.ready", {"keys": len(self._cfg)})

    def on_stop(self):
        get_ipc().unregister_api("config")

    def get(self, key: str, default=None):
        return self._cfg.get(key, default)

    def all(self) -> dict:
        return dict(self._cfg)
