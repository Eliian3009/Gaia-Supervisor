"""Tests squelettes v2.0 LLM pipelines."""
from __future__ import annotations

import sys
import urllib.request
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
    # pytest / GAIA_TEST_MODE : jamais la config machine (cluster Windows
    # active souvent qdrant_enabled vers 10.0.0.2:6333).
    assert st.get("ok") is True
    assert st.get("enabled") is False
    # recherche offline-safe : résultat ou code d'erreur constant
    res = search("q")
    assert res.get("ok") is True or res.get("code") in (
        "qdrant_unavailable", "qdrant_disabled")


def test_qdrant_status_test_mode_ignores_machine_cfg(monkeypatch):
    """GAIA_TEST_MODE=1 : enabled False + zéro HTTP même si gaia.json active Qdrant."""
    import qdrant_index as qi

    hits = []

    def boom(*_a, **_k):
        hits.append("urlopen")
        raise AssertionError("urlopen ne doit pas être appelé en mode test")

    def fake_cfg(key, default=None):
        if key == "qdrant_enabled":
            return True
        if key == "qdrant_url":
            return "http://10.0.0.2:6333"
        return default

    monkeypatch.setenv("GAIA_TEST_MODE", "1")
    monkeypatch.setenv("GAIA_SIM", "1")
    monkeypatch.delenv("GAIA_QDRANT_LIVE", raising=False)
    monkeypatch.setattr(qi.gc, "cfg", fake_cfg)
    monkeypatch.setattr(urllib.request, "urlopen", boom)

    st = qi.status()
    res = qi.search("q")
    assert hits == [], hits
    assert st.get("ok") is True
    assert st.get("enabled") is False
    assert res.get("ok") is False
    assert res.get("code") == "qdrant_disabled"


def test_qdrant_live_escape_hatch_follows_cfg(monkeypatch):
    """GAIA_QDRANT_LIVE=1 : enabled() suit la cfg (tests @network / v120)."""
    import qdrant_index as qi

    hits = []

    class _Resp:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *_a):
            return False

    def fake_urlopen(url, timeout=None):
        hits.append(url)
        return _Resp()

    def fake_cfg(key, default=None):
        if key == "qdrant_enabled":
            return True
        if key == "qdrant_url":
            return "http://127.0.0.1:6333"
        return default

    monkeypatch.setenv("GAIA_TEST_MODE", "1")
    monkeypatch.setenv("GAIA_QDRANT_LIVE", "1")
    monkeypatch.setattr(qi.gc, "cfg", fake_cfg)
    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)

    assert qi.enabled() is True
    st = qi.status()
    assert st.get("enabled") is True
    assert hits, "status() live doit ping /healthz"
    assert st.get("qdrant_up") is True