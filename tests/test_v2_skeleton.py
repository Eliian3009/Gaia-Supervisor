"""Tests squelettes v2.0 LLM pipelines."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "modules"))

import bootstrap  # noqa: F401


def test_litellm_disabled():
    from litellm_router import complete, status

    st = status()
    assert st.get("ok") is True
    assert st.get("enabled") is False
    assert complete("hi").get("code") == "litellm_disabled"


def test_dspy_disabled():
    from dspy_pipelines import run_pipeline, status

    assert status().get("enabled") is False
    assert run_pipeline("test").get("code") == "dspy_disabled"


def test_qdrant_status():
    from qdrant_index import search, status

    st = status()
    # défaut produit : qdrant_enabled False (Mini-PC / Omarchy optionnel)
    assert st.get("ok") is True
    assert st.get("enabled") is False
    # recherche offline-safe : résultat ou code d'erreur constant
    res = search("q")
    assert res.get("ok") is True or res.get("code") in (
        "qdrant_unavailable", "qdrant_disabled")
