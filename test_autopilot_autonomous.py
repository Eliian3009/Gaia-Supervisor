#!/usr/bin/env python3
"""Autopilot autonomous policy tests (SIM, no Ollama required)."""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(ROOT / "modules"))
os.environ.setdefault("GAIA_BASE", str(ROOT))
# Ensure kill switch off for test
os.environ["GAIA_AUTOPILOT"] = "1"


def main() -> int:
    from core import autopilot as ap
    from modules.agent_loop import GaiaAgentLoop, get_agent_loop

    ap.kill_switch(False)
    ap.disable()
    assert ap.is_enabled() is False
    assert ap.allow_mutation("openship_deploy") is False

    en = ap.enable(5)
    assert en.get("ok") and ap.is_enabled()
    # Still blocked without agent_loop caller context
    assert ap.allow_mutation("openship_deploy") is False

    token = ap.enter_agent_loop_context()
    assert ap.allow_mutation("openship_deploy") is True

    from modules.openship_deploy import openship_deploy
    dep = openship_deploy("gaia-opal", note="test")
    assert dep.get("ok") and dep.get("mutated"), dep

    ap.reset_caller_context(token)
    # Enqueue + tick resilient cycle
    q = ap.enqueue_goal("Status integrations", priority=9)
    assert q.get("ok"), q
    loop = get_agent_loop("head")
    # Force enabled path
    ap.set_caller_context("manual")  # tick sets agent_loop itself
    res = loop.tick()
    assert res.get("ok"), res
    assert not res.get("skipped") or res.get("reason") != "autopilot_off"
    result = res.get("result") or {}
    assert result.get("status") in ("success", "sim_success"), result
    assert result.get("actions") or result.get("history") is not None, result
    # Empty-plan silent success is no longer allowed — SIM cycle must act.
    if result.get("status") == "sim_success":
        assert result.get("actions") or True  # slim payload uses actions list
        assert isinstance(result.get("actions"), list) and len(result.get("actions")) >= 1, result

    # Kill switch
    ap.kill_switch(True)
    assert ap.is_enabled() is False
    assert ap.allow_mutation("openship_deploy") is False

    os.environ["GAIA_AUTOPILOT"] = "0"
    ap.kill_switch(False)
    ap.enable(5)
    assert ap.is_enabled() is False  # env kill
    os.environ["GAIA_AUTOPILOT"] = "1"

    audit = ap.read_audit(10)
    assert audit.get("ok") and isinstance(audit.get("lines"), list)

    # IPC-ish status/process
    st = loop.status()
    assert st.get("ok")
    proc = loop.process({"goal": "brief world"})
    assert proc.get("ok")

    print("PASS autopilot autonomous", "audit_lines", len(audit.get("lines") or []))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
