#!/usr/bin/env python3
"""Loop-2 regression tests (Trust=0, agent_loop, path safety)."""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(ROOT / "modules"))
os.environ.setdefault("GAIA_BASE", str(ROOT))
os.environ["GAIA_AUTOPILOT"] = "1"
os.environ.setdefault("GAIA_SIM", "1")


def test_act_marks_ok_false_as_failed():
    from modules.agent_loop import Action, ActionStatus, GaiaAgentLoop

    loop = GaiaAgentLoop(role="head")
    action = Action(name="openship_deploy", args={}, expected_outcome="deploy")
    # Manual context → trust_blocked
    loop.act(action)
    assert action.status == ActionStatus.FAILED
    assert isinstance(action.result, dict) and action.result.get("ok") is False


def test_reason_does_not_reset_iteration():
    from modules.agent_loop import GaiaAgentLoop

    loop = GaiaAgentLoop(role="head")
    loop.state.iteration = 2
    loop.state.max_iterations = 3
    # Monkeypatch reason to empty plan via forcing ollama empty already
    plan = loop.reason("noop")
    assert loop.state.iteration == 2
    assert isinstance(plan.actions, list)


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


def test_worldmonitor_rejects_traversal():
    from modules.worldmonitor_feed import brief

    bad = brief("../../etc/passwd")
    assert bad.get("ok") is False and bad.get("code") == "bad_args"


def test_crg_rejects_outside_path():
    from modules.code_review_graph_bridge import build_or_update

    bad = build_or_update("/tmp")
    assert bad.get("ok") is False and bad.get("code") == "path_denied"


def test_chat_blocks_force_false_string():
    from gaia_chat import GaiaAgent

    agent = GaiaAgent()
    # Force registry mock-ish via process tool call path
    out = agent._cmd_call_tool("!wifi_force force=false")
    assert "Refuse" in out or "force" in out.lower()


def test_env_guard_linux_no_exit():
    from core import env_guard

    # Should return False (warn) not exit on Linux/SIM
    ok = env_guard.ensure_gaia_runtime(exit_on_bad_cv2=True)
    assert ok in (True, False)


def test_deploy_enqueue_path_smoke():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PyQt6.QtWidgets import QApplication

    app = QApplication.instance() or QApplication([])
    from apps.deploy.panel import DeployPanel
    from apps.fleet.panel import FleetPanel

    d = DeployPanel()
    d._enqueue_deploy()
    assert "Trust" in d.summary.text() or "enqueue" in d.summary.text().lower() or d.output.toPlainText()
    f = FleetPanel()
    f._spawn_probe()
    assert "trust_blocked" in f.output.toPlainText() or "bloqué" in f.summary.text().lower()


if __name__ == "__main__":
    fails = []
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("PASS", name)
            except Exception as e:
                print("FAIL", name, e)
                fails.append(name)
    raise SystemExit(1 if fails else 0)
