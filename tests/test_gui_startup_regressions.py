"""Regression coverage for failures encountered while starting Gaia-Opal."""
from __future__ import annotations

import inspect


def test_insight_rail_gpu_collector_has_platform_module():
    import ui.insight_rail as insight_rail

    assert insight_rail.os.name


def test_learning_log_fallback_accepts_record_feedback_keywords():
    from core.learning_log import _fallback_remember

    parameters = inspect.signature(_fallback_remember).parameters
    assert {"text", "category", "weight", "sujet"} <= set(parameters)
    assert _fallback_remember(
        text="retour utilisateur", category="note", weight=1.0, sujet="feedback:note"
    ) is None
