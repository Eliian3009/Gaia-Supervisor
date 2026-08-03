"""Qualité ToolRegistry : pas de bruit (classes/typing), outils métier présents."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(ROOT / "modules"))

import bootstrap  # noqa: F401


def test_tool_registry_no_noise_and_core_tools():
    from kernel.tool import get_tool_registry, reset_tool_registry

    reset_tool_registry()
    reg = get_tool_registry()
    names = set(reg._tools)
    # Pas de classes PascalCase / typing
    noise = [n for n in names if not n.islower()]
    assert not noise, f"outils bruit: {noise[:20]}"
    assert reg.count() >= 80
    for need in (
        "wifi_scan",
        "wifi_connect",
        "bt_scan",
        "draft",
        "confirm_send",
        "agenda_list",
        "speak",
        "diagnose",
    ):
        assert need in names, f"outil manquant: {need}"
