"""Tests centre d'intelligence et agents spécialisés."""
from __future__ import annotations

import pytest


def test_specialist_detect_knowledge():
    from core.specialist_agents import detect_agent

    agent = detect_agent("mémorise que le code secret est 42")
    assert agent.id == "knowledge"


def test_specialist_detect_system():
    from core.specialist_agents import detect_agent

    agent = detect_agent("scanne le wifi autour de moi")
    assert agent.id == "system"


def test_specialist_forced():
    from core.specialist_agents import detect_agent

    agent = detect_agent("n'importe quoi", forced="creative")
    assert agent.id == "creative"


def test_knowledge_add_and_search(tmp_path, monkeypatch):
    from core import gaia_common as gc
    from core import knowledge as kn

    monkeypatch.setattr(gc, "GAIA_BASE", tmp_path)
    monkeypatch.setattr(
        gc,
        "path",
        lambda name: tmp_path / name if name != "docs" else tmp_path / "docs",
    )

    res = kn.add_knowledge("Gaia-Opal est un compagnon offline Trust=0", title="principe")
    assert res.get("ok") is True

    facts = kn.list_recent_facts(5)
    assert len(facts) >= 1

    search = kn.search_all("offline Trust")
    assert search.get("ok") is True


def test_knowledge_status():
    from core import knowledge as kn

    st = kn.status()
    assert st.get("ok") is True
    assert "docs_dir" in st


def test_nl_knowledge_intent():
    from core.nl_intents import match_intent, execute_intent

    m = match_intent("ajoute au savoir que les backups sont le dimanche")
    assert m is not None
    assert m.spec.id == "know_add"
    # execute may fail without full env — at least match works
