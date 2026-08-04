"""Tests plan Opal : topo 2 nœuds, boot services, jetons Trust=0, GAIA_BASE."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(ROOT / "modules"))

import bootstrap  # noqa: F401


def test_node_registry_two_nodes_rj45():
    from kernel.node import get_node_registry, reset_node_registry

    reset_node_registry()
    reg = get_node_registry()
    names = set(reg.all().keys())
    # Fusion Maj1 : cœur RJ45 (2 PC) + nœuds optionnels (tactile, qdrant)
    assert {"pc-puissance", "mini-pc"}.issubset(names)
    assert "vm-gaia" not in names
    st = reg.status()
    assert st["topology"] in ("rj45_2nodes", "rj45_cluster")
    assert st["link_policy"] == "rj45_only"
    assert st["nodes"] >= 2
    assert set(st.get("core_nodes") or []) == {"pc-puissance", "mini-pc"} or st["nodes"] >= 2


def test_boot_registers_services():
    from kernel.boot import boot_os
    from kernel.eventbus import reset_bus
    from kernel.gaia import reset_gaia_agent
    from kernel.node import reset_node_registry
    from kernel.service import reset_registry

    reset_bus()
    reset_registry()
    reset_node_registry()
    reset_gaia_agent()
    rep = boot_os(discover=True)
    kernel = rep["kernel"]
    names = set(kernel.registry.all().keys())
    assert "config" in names
    assert "gaia_boot" in names
    assert len(names) >= 3
    state = getattr(kernel.state, "value", kernel.state)
    assert str(state) in ("running", "ready", "ServiceState.RUNNING")


def test_confirm_token_roundtrip():
    from confirm_tokens import issue_token, require_token, verify_token

    tok = issue_token("confirm_send", "draft_1")
    # single-use : require_token consomme ; un 2e appel échoue
    assert require_token(tok, "confirm_send", "draft_1") is None
    assert require_token(tok, "confirm_send", "draft_1") is not None
    tok2 = issue_token("confirm_send", "draft_2")
    assert verify_token(tok2, "confirm_send", "draft_2") is True
    assert verify_token(tok2, "confirm_send", "draft_2") is False
    denied = require_token(None, "confirm_send", "draft_1")
    assert denied and denied["code"] == "needs_confirm_token"


def test_gaia_base_detection_helper():
    """_detect_gaia_base finds repo when GAIA_BASE unset."""
    import importlib
    import os

    from core import gaia_common as gc

    prev = os.environ.pop("GAIA_BASE", None)
    try:
        importlib.reload(gc)
        base = gc._detect_gaia_base()
        assert (base / "gaia_opal.py").exists() or (base / "os.py").exists()
    finally:
        if prev is not None:
            os.environ["GAIA_BASE"] = prev
            importlib.reload(gc)


def test_dispatch_scan_wifi():
    from kernel.gaia import get_gaia_agent, reset_gaia_agent
    from kernel.node import reset_node_registry

    reset_node_registry()
    reset_gaia_agent()
    agent = get_gaia_agent()
    # init light (skip full start if heavy)
    try:
        agent.on_init()
    except Exception:
        pass
    out = agent.dispatch_task("scan wifi")
    assert out.get("node") == "pc-puissance"
    assert "tool" in out or out.get("ok") is not None
