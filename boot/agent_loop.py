"""
boot/agent_loop — Boucle autonomie Gaia-OS (M14) en tant que KernelService.
Wrappe modules/agent_loop.py avec cycle de vie complet.
"""

import sys
from pathlib import Path
from typing import Any, Callable, Dict, Optional

from kernel import KernelService, get_ipc


def _ensure_modules_on_path() -> None:
    """Ajoute le dossier modules/ au sys.path si absent."""
    root = Path(__file__).resolve().parent.parent
    modules_path = str(root / "modules")
    if modules_path not in sys.path:
        sys.path.insert(0, modules_path)


class AgentLoopService(KernelService):
    """
    Service noyau pour la boucle d'autonomie : Observer → Reason → Act → Verify.

    Dépendances :
        - config : pour accéder à la configuration centrale (gaia_common.cfg).
    """

    name = "agent_loop"
    depends = ["config"]

    def __init__(self) -> None:
        super().__init__()
        self._manager: Optional[Any] = None
        self._agent_loop_cls: Optional[type] = None

    def on_init(self) -> None:
        """Initialisation précoce : prépare les références."""
        self._manager = None
        self._agent_loop_cls = None

    def on_mount(self) -> None:
        """
        Montage : importe les modules lourds et récupère la config.
        Échoue explicitement si le module agent_loop est introuvable.
        """
        _ensure_modules_on_path()
        try:
            from agent_loop import AgentLoop, AgentLoopManager
        except ImportError as e:
            raise RuntimeError(f"Impossible d'importer agent_loop: {e}") from e

        self._agent_loop_cls = AgentLoop
        # Le manager peut nécessiter la config ; on la récupère via le bus
        cfg = self.bus.call("config.get", {}) or {}
        self._manager = AgentLoopManager(config=cfg)

    def on_start(self) -> None:
        """Démarrage : signale la disponibilité et expose l'API IPC."""
        if self._manager is None:
            raise RuntimeError("AgentLoopManager non initialisé (on_mount non appelé ?)")

        # Démarre la boucle si le manager le supporte
        if hasattr(self._manager, "start"):
            self._manager.start()

        self.bus.emit("agent_loop.ready", {"status": "active"})

        # API IPC typée et sûre
        api: Dict[str, Callable[..., Any]] = {
            "process": getattr(self._manager, "process", lambda *a, **k: {"error": "process non dispo"}),
            "status": getattr(self._manager, "status", lambda: {"ok": True, "running": True}),
        }
        get_ipc().register_api(self.name, api)

    def on_stop(self) -> None:
        """Arrêt propre : stoppe le manager et nettoie l'IPC."""
        if self._manager is not None:
            stop_fn = getattr(self._manager, "stop", None)
            if callable(stop_fn):
                try:
                    stop_fn()
                except Exception:
                    # On log mais on ne propage pas pour ne pas bloquer l'arrêt du kernel
                    self.bus.emit("agent_loop.error", {"phase": "stop", "error": "stop failed"})

        self._manager = None
        self._agent_loop_cls = None
        get_ipc().unregister_api(self.name)