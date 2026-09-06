#!/usr/bin/env python3
"""Loop-2 regression tests (Trust=0, agent_loop, path safety)."""
from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(ROOT / "modules"))
os.environ.setdefault("GAIA_BASE", str(ROOT))
os.environ["GAIA_AUTOPILOT"] = "1"
os.environ.setdefault("GAIA_CRG_BACKEND", "real")

try:
    import PyQt6  # noqa: F401

    _PYQT6_OK = True
except ImportError:
    _PYQT6_OK = False

_SKIP_QT = "PyQt6 requis (Windows / pip install PyQt6)"


@pytest.mark.gui
def test_act_marks_ok_false_as_failed():
    from modules.agent_loop import Action, ActionStatus, GaiaAgentLoop

    loop = GaiaAgentLoop(role="head")
    action = Action(name="openship_deploy", args={}, expected_outcome="deploy")
    loop.act(action)
    assert action.status == ActionStatus.FAILED
    assert isinstance(action.result, dict) and action.result.get("ok") is False


@pytest.mark.gui
def test_reason_does_not_reset_iteration():
    from modules.agent_loop import GaiaAgentLoop

    loop = GaiaAgentLoop(role="head")
    loop.state.iteration = 2
    loop.state.max_iterations = 3
    plan = loop.reason("noop")
    assert loop.state.iteration == 2
    assert isinstance(plan.actions, list)


@pytest.mark.gui
def test_contextvar_token_restore():
    from core import autopilot as ap

    ap.disable()
    ap.kill_switch(False)
    ap.enable(5)
    outer = ap.enter_agent_loop_context()
    assert ap.get_caller_context() == "agent_loop"
    inner = ap.enter_agent_loop_context()
    ap.reset_caller_context(inner)
    assert ap.get_caller_context() == "agent_loop"
    ap.reset_caller_context(outer)
    assert ap.get_caller_context() == "manual"
    ap.disable()


@pytest.mark.gui
def test_worldmonitor_rejects_traversal():
    from modules.worldmonitor_feed import brief

    bad = brief("../../etc/passwd")
    assert bad.get("ok") is False and bad.get("code") == "bad_args"


@pytest.mark.gui
def test_crg_rejects_outside_path():
    from modules.code_review_graph_bridge import build_or_update

    bad = build_or_update("/tmp")
    assert bad.get("ok") is False and bad.get("code") == "path_denied"


@unittest.skipUnless(_PYQT6_OK, _SKIP_QT)
@pytest.mark.gui
def test_chat_blocks_force_false_string():
    from gaia_chat import GaiaAgent

    agent = GaiaAgent()
    out = agent._cmd_call_tool("!wifi_force force=false")
    assert "Refus" in out or "force" in out.lower()


@pytest.mark.gui
def test_env_guard_linux_no_exit():
    from core import env_guard

    ok = env_guard.ensure_gaia_runtime(exit_on_bad_cv2=True)
    assert ok in (True, False)


@unittest.skipUnless(_PYQT6_OK, _SKIP_QT)
@pytest.mark.gui
def test_deploy_enqueue_path_smoke():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PyQt6.QtWidgets import QApplication

    app = QApplication.instance() or QApplication([])
    from apps.deploy.panel import DeployPanel
    from apps.fleet.panel import FleetPanel

    d = DeployPanel()
    d._enqueue_deploy()
    txt = (d.friendly_result.text() if hasattr(d, "friendly_result") else "") or d.output.toPlainText()
    low = txt.lower()
    assert "openship" in low or "goal" in low or "pending" in low or "enqueue" in low
    f = FleetPanel()
    f._spawn_probe()
    ftxt = (f.friendly_result.text() if hasattr(f, "friendly_result") else "") or f.output.toPlainText()
    flow = ftxt.lower()
    assert "trust" in flow or "bloqu" in flow or "refus" in flow or "spawn" in flow


if __name__ == "__main__":
    fails = []
    skipped = []
    for name, fn in list(globals().items()):
        if not name.startswith("test_") or not callable(fn):
            continue
        skip = getattr(fn, "__unittest_skip__", False)
        if skip:
            skipped.append(name)
            print("SKIP", name, getattr(fn, "__unittest_skip_why__", ""))
            continue
        try:
            fn()
            print("PASS", name)
        except Exception as e:
            print("FAIL", name, e)
            fails.append(name)
    if skipped:
        print(f"--- {len(skipped)} test(s) PyQt6 ignoré(s) ---")
    raise SystemExit(1 if fails else 0)
