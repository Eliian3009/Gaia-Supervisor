"""
boot/auto_eval — Auto-évaluation Gaia-OS (M14) en tant que KernelService.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Callable, Dict, Optional

# Imports locaux via structure de paquet (pas de sys.path hack)
from kernel import KernelService, get_ipc

log = logging.getLogger(__name__)


class AutoEvalService(KernelService):
    """Auto-évaluation Juge/Avocat/Évaluateur."""

    name = "auto_eval"
    depends = ["config", "agent_loop"]

    def __init__(self) -> None:
        super().__init__()
        self._evaluator: Optional[Any] = None
        self._score_fn: Optional[Callable[[Any], float]] = None
        self._evaluator_cls: Optional[type] = None

    def on_mount(self) -> None:
        """Charge la classe AutoEvaluator (échec rapide si import invalide)."""
        try:
            from auto_eval import AutoEvaluator
            self._evaluator_cls = AutoEvaluator
        except ImportError as e:
            log.error("Impossible d'importer AutoEvaluator: %s", e)
            raise RuntimeError("AutoEvaluator non disponible") from e

    def on_start(self) -> None:
        """Instancie l'évaluateur et enregistre l'API IPC."""
        # Récupération de la config si nécessaire (source unique via gaia_common.cfg)
        cfg = self.bus.call("config.get", {"section": "auto_eval"}) or {}

        try:
            from auto_eval import eval_score as score_fn
            self._score_fn = score_fn
        except ImportError as e:
            log.error("Impossible d'importer eval_score: %s", e)
            raise RuntimeError("eval_score non disponible") from e

        if self._evaluator_cls is None:
            raise RuntimeError("AutoEvaluator non chargé (on_mount non appelé?)")

        try:
            self._evaluator = self._evaluator_cls(config=cfg)
        except Exception as e:
            log.exception("Échec instanciation AutoEvaluator")
            raise RuntimeError("Impossible de créer AutoEvaluator") from e

        ipc = get_ipc()
        ipc.register_api(self.name, {
            "evaluate": self._evaluator.evaluate,
            "score": self._score_fn,
        })
        self.bus.emit("auto_eval.ready", {"status": "active"})
        log.info("AutoEvalService prêt")

    def on_stop(self) -> None:
        """Nettoyage propre."""
        try:
            get_ipc().unregister_api(self.name)
        except Exception:
            log.exception("Erreur lors du unregister IPC")
        finally:
            self._evaluator = None
            self._score_fn = None
            self._evaluator_cls = None