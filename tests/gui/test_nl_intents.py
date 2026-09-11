#!/usr/bin/env python3
"""Tests routeur intentions NL (core/nl_intents.py)."""
from __future__ import annotations

import os
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
os.environ.setdefault("GAIA_BASE", str(ROOT))


@pytest.mark.gui
def test_match_illustrate_image():
    from core.nl_intents import match_intent

    m = match_intent("génère une image d'un chat sur la lune")
    assert m is not None, "no match"
    assert m.spec.tool == "illustrate"
    assert m.spec.app_id == "dreams"
    assert "chat" in (m.kwargs.get("text") or "").lower()


@pytest.mark.gui
def test_match_wifi_scan():
    from core.nl_intents import match_intent

    m = match_intent("scan wifi")
    assert m is not None
    assert m.spec.tool == "wifi_scan"
    assert m.spec.app_id == "connection_hub"


@pytest.mark.gui
def test_match_agenda_list():
    from core.nl_intents import match_intent

    m = match_intent("montre mon agenda")
    assert m is not None
    assert m.spec.tool == "agenda_list"


@pytest.mark.gui
def test_match_autopilot_on():
    from core.nl_intents import match_intent

    m = match_intent("active l'autopilot")
    assert m is not None
    assert m.spec.tool == "__autopilot_on__"


@pytest.mark.gui
def test_match_stl():
    from core.nl_intents import match_intent

    m = match_intent("génère un stl d'une vis M6")
    assert m is not None
    assert m.spec.tool == "generate"
    assert m.spec.app_id == "studio3d"


@pytest.mark.gui
def test_deploy_enqueue_blocked_direct():
    from core.nl_intents import execute_intent, match_intent

    m = match_intent("déploie le projet gaia-opal")
    assert m is not None
    assert m.spec.enqueue_autopilot
    res = execute_intent(m)
    assert res.enqueue or "Autopilot" in res.message


@pytest.mark.gui
def test_no_false_positive_random():
    from core.nl_intents import match_intent

    m = match_intent("bonjour comment vas-tu")
    assert m is None or m.score < 25


@pytest.mark.gui
def test_list_intents_summary():
    from core.nl_intents import list_intents_summary

    s = list_intents_summary()
    assert "dreams" in s
    assert "connection_hub" in s


@pytest.mark.gui
def test_gaia_chat_intent_integration():
    try:
        import PyQt6  # noqa: F401
        from PyQt6.QtWidgets import QApplication
    except ImportError:
        return
    import os

    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    _app = QApplication.instance() or QApplication([])
    from gaia_chat import GaiaAgent

    agent = GaiaAgent()
    out = agent.process("génère une image d'un dragon violet")
    assert agent.last_app_id == "dreams"
    assert "illustrate" in out.lower() or "image" in out.lower() or "dragon" in out.lower()


if __name__ == "__main__":
  for name, fn in list(globals().items()):
    if name.startswith("test_") and callable(fn):
      fn()
      print("PASS", name)
  print("Done.")
