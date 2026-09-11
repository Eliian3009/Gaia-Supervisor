"""GUI Studio V94 — hub + barre de flux, chrome NavTwoTier de main intact."""
from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

_SKIP = os.environ.get("GAIA_SKIP_GUI_TESTS") == "1"

try:
    import PyQt6  # noqa: F401

    _PYQT6_OK = True
except ImportError:
    _PYQT6_OK = False

if _PYQT6_OK:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    os.environ.setdefault("GAIA_SIM", "1")
    os.environ.setdefault("GAIA_BASE", str(ROOT))
    import bootstrap  # noqa: F401

    from PyQt6.QtWidgets import QApplication

    _APP = QApplication.instance() or QApplication([])

skip_gui = unittest.skipUnless(_PYQT6_OK and not _SKIP, "PyQt6 requis")


@skip_gui
@pytest.mark.gui
def test_creation_hub_flow_bar_opens_studio_apps():
    from PyQt6.QtWidgets import QAbstractButton, QFrame

    from apps.creation_hub.panel import CreationHubPanel

    panel = CreationHubPanel()
    panel.show()
    _APP.processEvents()
    bar = panel.findChild(QFrame, "studio_flow_bar")
    assert bar is not None
    received: list[str] = []
    panel.open_app_requested.connect(received.append)
    btn = bar.findChild(QAbstractButton, "studio_step_studio3d")
    assert btn is not None
    btn.click()
    _APP.processEvents()
    assert received == ["studio3d"]
    panel.set_sub_tab("voix")
    assert "voix" in panel.tabs.tabText(panel.tabs.currentIndex()).lower()
    panel.set_sub_tab("unreal")
    tab = panel.tabs.tabText(panel.tabs.currentIndex()).lower()
    assert "unreal" in tab or "monde" in tab


@skip_gui
@pytest.mark.gui
def test_studio_panels_share_flow_bar():
    from PyQt6.QtWidgets import QFrame

    from apps.imagegen.panel import ImageGenPanel
    from apps.studio3d.panel import Studio3DPanel
    from apps.unreal.panel import UnrealPanel
    from apps.voice.panel import VoicePanel

    for cls in (ImageGenPanel, Studio3DPanel, VoicePanel, UnrealPanel):
        panel = cls()
        panel.show()
        _APP.processEvents()
        bar = panel.findChild(QFrame, "studio_flow_bar")
        assert bar is not None, cls.__name__
        assert bar.isVisible()
        if hasattr(panel, "stop_timers"):
            panel.stop_timers()
        panel.close()


@skip_gui
@pytest.mark.gui
def test_expert_shell_keeps_main_nav_two_tier():
    from core.ui_mode import MODE_EXPERT
    from ui.expert_shell import GaiaExpertShell

    sh = GaiaExpertShell(MODE_EXPERT, "Orange Rouille")
    sh.show()
    _APP.processEvents()
    assert sh.WIDTH == 0
    assert sh.nav_two_tier.isVisible()
    assert sh._chrome.layout().indexOf(sh.nav_two_tier) >= 0
    from ui.nav_two_tier import _SUBTABS

    medias = [aid for _l, aid, _d in _SUBTABS["Médias"]]
    assert "unreal" in medias
    sh.stop_timers()
    sh.close()
