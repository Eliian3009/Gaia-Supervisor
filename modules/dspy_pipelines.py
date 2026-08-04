# DSPy — prompts structurés (v2.0 squelette)

"""Pipelines DSPy pour skills / agent (v2.0 — non actif)."""
from __future__ import annotations

import gaia_common as gc


def enabled() -> bool:
    return bool(gc.cfg("dspy_enabled", False))


def status() -> dict:
    return gc.ok(enabled=enabled(), phase="v2.0-skeleton")


def run_pipeline(name: str, **inputs) -> dict:
    if not enabled():
        return gc.err("DSPy désactivé — dspy_enabled dans gaia.json", code="dspy_disabled")
    return gc.err(f"Pipeline DSPy « {name} » — v2.0 à venir", code="not_implemented")
