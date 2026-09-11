"""Studio V94 par-dessus le chrome main (NavTwoTier), pas un autre shell.

Flux : creation_hub → imagegen → studio3d → dreams → voice → unreal.
Le chrome expert reste celui de main : NavTwoTier en haut, WIDTH=0.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_main_chrome_keeps_nav_two_tier():
    src = (ROOT / "ui" / "expert_shell.py").read_text(encoding="utf-8")
    assert "WIDTH = 0" in src
    assert "chrome_lay.addWidget(self.nav_two_tier)" in src
    assert "from ui.nav_two_tier import NavTwoTier" in src


def test_studio_v94_contract_lists_image_3d_voice_unreal():
    from core.studio_v94 import STUDIO_V94_APP_IDS

    for aid in ("creation_hub", "imagegen", "studio3d", "dreams", "voice", "unreal"):
        assert aid in STUDIO_V94_APP_IDS


def test_resolve_studio_step_aliases():
    from core.studio_v94 import resolve_studio_step

    assert resolve_studio_step("photo") == "imagegen"
    assert resolve_studio_step("images") == "imagegen"
    assert resolve_studio_step("3d") == "studio3d"
    assert resolve_studio_step("voix") == "voice"
    assert resolve_studio_step("monde") == "unreal"
    assert resolve_studio_step("world") == "unreal"
    assert resolve_studio_step("studio") == "creation_hub"


def test_medias_nav_includes_unreal_studio_step():
    from ui.nav_two_tier import _SUBTABS

    medias = [(lbl, aid) for lbl, aid, _d in _SUBTABS["Médias"]]
    ids = [aid for _lbl, aid in medias]
    for aid in ("creation_hub", "imagegen", "studio3d", "dreams", "voice", "unreal"):
        assert aid in ids, aid


def test_creative_agent_includes_unreal_for_v94():
    from core.agents.creative import AGENT

    assert "creation_hub" in AGENT.app_ids
    assert "imagegen" in AGENT.app_ids
    assert "studio3d" in AGENT.app_ids
    assert "voice" in AGENT.app_ids
    assert "unreal" in AGENT.app_ids


def test_creation_hub_source_exposes_v94_flow():
    src = (ROOT / "apps" / "creation_hub" / "panel.py").read_text(encoding="utf-8")
    assert "StudioFlowBar" in src or "studio_flow" in src
    assert "unreal" in src
    assert "studio3d" in src
    assert "set_sub_tab" in src
