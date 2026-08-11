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
    assert agent.id == "connection"


def test_specialist_forced():
    from core.specialist_agents import detect_agent

    agent = detect_agent("n'importe quoi", forced="creative")
    assert agent.id == "creative"


def test_specialist_agent_order():
    from core.specialist_agents import AGENTS

    ids = [a.id for a in AGENTS]
    assert ids == [
        "auto", "creative", "connection", "life", "settings",
        "knowledge", "vision", "system", "ops",
    ]


def test_ui_agents_hide_internal_knowledge():
    from core.agents import ui_agents

    ids = [a.id for a in ui_agents()]
    assert "knowledge" not in ids
    assert "auto" in ids
    assert "creative" in ids
    assert "connection" in ids
    assert "settings" in ids


def test_specialist_app_coverage():
    from apps.registry import APP_COUNT
    from core.specialist_agents import APP_AGENT_MAP, uncovered_app_ids

    assert uncovered_app_ids() == []
    assert len(APP_AGENT_MAP) == APP_COUNT - 1  # hors shell cube (chat → auto via alias)


def test_agent_for_app():
    from core.specialist_agents import agent_for_app

    assert agent_for_app("terminal").id == "ops"
    assert agent_for_app("world").id == "vision"
    assert agent_for_app("voice").id == "creative"
    assert agent_for_app("cube").id == "auto"


def test_knowledge_add_and_search(tmp_path, monkeypatch):
    # Ordre-indépendant : si core.memory_store est déjà importé (ex: via
    # hf_spaces -> nl_intents), il a capturé MEM_DIR/MEM_FILE au module-level
    # (gc.cfg base_memory) -> le monkeypatch de gc.path ne les change pas.
    # On monkeypatche donc les chemins réels de memory_store vers tmp_path.
    # PAS de purge de sys.modules : re-importer memory_store recharge numpy
    # depuis D:\Gaia\site_ext (cassé ici, WinError5/Defender) -> ImportError.
    import gaia_common as gc
    from core import knowledge as kn

    # numpy de D:\Gaia\site_ext (injecté par bootstrap) peut être cassé
    # (WinError5/Defender .pyd) quand un autre test a exécuté bootstrap.
    # On retire site_ext du path et on purge numpy AVANT tout import de
    # memory_store (qui fait `import numpy`) -> re-import depuis venv sain.
    import sys as _sys
    if any("site_ext" in str(p) for p in _sys.path):
        _sys.path = [p for p in _sys.path if "site_ext" not in str(p)]
        for _k in list(_sys.modules):
            if _k == "numpy" or _k.startswith("numpy."):
                del _sys.modules[_k]
    from core import memory_store as ms

    monkeypatch.setattr(gc, "GAIA_BASE", tmp_path)
    monkeypatch.setattr(
        gc,
        "path",
        lambda name: tmp_path / name if name != "docs" else tmp_path / "docs",
    )
    # redirige la mémoire déjà chargée vers tmp (chemins capturés au module-level)
    _mem_dir = tmp_path / "memory"
    monkeypatch.setattr(ms, "MEM_DIR", _mem_dir)
    monkeypatch.setattr(ms, "MEM_FILE", _mem_dir / "memory.json")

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
