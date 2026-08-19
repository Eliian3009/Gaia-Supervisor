"""Regression coverage for failures encountered while starting Gaia-Opal."""
from __future__ import annotations

import builtins
import importlib.util
import sys
from pathlib import Path


def test_insight_rail_gpu_collector_has_platform_module():
    import ui.insight_rail as insight_rail

    assert insight_rail.os.name


def test_learning_log_fallback_accepts_record_feedback_keywords_and_keeps_import_error(
    monkeypatch,
):
    original_import = builtins.__import__

    def reject_memory_store(name, *args, **kwargs):
        if name == "memory_store":
            raise ModuleNotFoundError("simulated memory store import failure")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", reject_memory_store)
    module_name = "learning_log_without_memory_store"
    module_path = Path(__file__).parents[1] / "core" / "learning_log.py"
    spec = importlib.util.spec_from_file_location(module_name, module_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    try:
        spec.loader.exec_module(module)
    finally:
        sys.modules.pop(module_name, None)

    assert isinstance(module._memory_store_import_error, ModuleNotFoundError)
    assert module.remember(
        text="retour utilisateur", category="note", weight=1.0, sujet="feedback:note"
    ) is None
