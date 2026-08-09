"""Tests manifest unifié 21 apps."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))


def test_manifest_21_apps_aligned():
    from apps.registry import APP_COUNT
    from core.gaia_apps_manifest import build_manifest, validate_alignment

    val = validate_alignment()
    assert val.get("ok") is True
    assert val.get("aligned") is True
    assert val.get("app_count") == APP_COUNT

    manifest = build_manifest()
    assert manifest["counts"]["apps"] == APP_COUNT


def test_agent_layers_present():
    from core.gaia_apps_manifest import agent_layers

    res = agent_layers()
    assert res.get("ok") is True
    layers = res.get("layers") or {}
    assert "agent_loop" in layers
    assert "autopilot" in layers
    assert "skills" in layers


def test_save_and_load_manifest(tmp_path):
    from apps.registry import APP_COUNT
    from core.gaia_apps_manifest import save_manifest, load_manifest

    path = tmp_path / "manifest.json"
    save_manifest(path)
    assert path.is_file()
    data = load_manifest(rebuild=True)
    assert len(data.get("apps") or []) == APP_COUNT


def test_bridge_alignment_synced():
    from core.gaia_apps_manifest import bridge_alignment

    bridges = bridge_alignment()
    assert bridges.get("synced") is True
    assert not bridges.get("missing_in_manifest")
    assert not bridges.get("missing_in_code")


def test_reorg_audit_tool():
    from core.gaia_apps_manifest import reorg_audit

    res = reorg_audit(rebuild=True)
    assert res.get("ok") is True
    assert res.get("aligned") is True
    assert res.get("bridges", {}).get("synced") is True


def test_tool_registry_reorg_tools():
    from kernel.tool import get_tool_registry

    reg = get_tool_registry()
    reg.scan_all()
    assert reg.get("gaia_apps_manifest_status") is not None
    assert reg.get("gaia_reorg_audit") is not None
    st = reg.call("gaia_apps_manifest_status")
    assert st.get("ok") is True
    assert st.get("aligned") is True
