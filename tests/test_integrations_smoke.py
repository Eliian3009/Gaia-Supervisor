#!/usr/bin/env python3
"""Smoke tests for integrations registry + bridges (backends réels)."""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(ROOT / "modules"))
os.environ.setdefault("GAIA_BASE", str(ROOT))
os.environ.setdefault("GAIA_CRG_BACKEND", "real")
os.environ.setdefault("GAIA_OPENSHIP_BACKEND", "real")
os.environ.setdefault("GAIA_RUVIEW_BACKEND", "real")
os.environ.setdefault("GAIA_WORLDMONITOR_BACKEND", "real")
os.environ.setdefault("GAIA_ORCA_BACKEND", "real")


def main() -> int:
    errors = []

    from core.integrations_registry import list_integrations, status
    st = status()
    assert st.get("ok") and st.get("count", 0) >= 10, st
    lst = list_integrations()
    assert lst.get("count", 0) >= 10, lst

    from core.skills import list_skills, get_skill, match_skills
    skills = list_skills()
    names = {s["name"] for s in skills.get("skills") or []}
    for required in ("i-have-adhd", "pi-harness", "agent-formula", "ask-matt", "tdd", "ruview-sense", "worldmonitor"):
        if required not in names:
            errors.append(f"missing skill {required}")
    assert get_skill("i-have-adhd").get("ok"), "i-have-adhd get"
    assert match_skills("tdd").get("count", 0) >= 1

    from modules import ruview_bridge, openship_deploy, code_review_graph_bridge
    from modules import orca_orchestrator, omniroute_local, worldmonitor_feed

    assert ruview_bridge.presence_sim("salon").get("ok")
    assert ruview_bridge.claim_check("99% accuracy camera").get("pass_") is False
    assert ruview_bridge.claim_check("MEASURED 70% presence").get("pass_") is True

    assert openship_deploy.openship_list().get("ok")
    # deploy blocked without autopilot loop context
    blocked = openship_deploy.openship_deploy("gaia-opal")
    assert blocked.get("ok") is False and blocked.get("code") == "trust_blocked", blocked

    assert code_review_graph_bridge.build_or_update().get("ok")
    assert code_review_graph_bridge.get_impact_radius(["modules/agent_loop.py"]).get("ok")
    assert worldmonitor_feed.brief("tech").get("ok")
    assert omniroute_local.list_routes().get("cloud_providers") == 0
    routed = omniroute_local.route("hello gaia")
    assert routed.get("ok") and (routed.get("response") or "").strip(), routed

    # Orca is autopilot_only — manual must be blocked
    orca_blocked = orca_orchestrator.spawn_fleet(["ping status"])
    assert orca_blocked.get("ok") is False and orca_blocked.get("code") == "trust_blocked", orca_blocked

    from core import autopilot as ap
    ap.kill_switch(False)
    ap.enable(5)
    token = ap.enter_agent_loop_context()
    orca_ok = orca_orchestrator.spawn_fleet(["ping status"])
    assert orca_ok.get("ok"), orca_ok
    ap.reset_caller_context(token)
    ap.disable()

    from apps.registry import list_apps
    ids = {a.app_id for a in list_apps()}
    for aid in ("autopilot", "skills", "codegraph", "deploy", "sense", "world", "fleet"):
        if aid not in ids:
            errors.append(f"missing app {aid}")

    if errors:
        print("FAIL", errors)
        return 1
    print("PASS integrations smoke", st.get("count"), "skills", skills.get("count"), "apps", len(ids))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
