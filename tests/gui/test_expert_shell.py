"""Tests shell expert v4 (ergonomie type novice)."""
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
def test_expert_shell_builds():
    from core.ui_mode import MODE_EXPERT
    from ui.expert_shell import GaiaExpertShell

    sh = GaiaExpertShell(MODE_EXPERT, "Gaia Minimal")
    sh.show()
    _APP.processEvents()
    assert sh.header is not None
    assert sh.agent_rail is not None
    assert sh.module_bar is not None


@skip_gui
@pytest.mark.gui
def test_expert_shell_chrome_toggle():
    from core.ui_mode import MODE_EXPERT
    from ui.expert_shell import GaiaExpertShell

    sh = GaiaExpertShell(MODE_EXPERT, "Gaia Minimal")
    sh.show()
    _APP.processEvents()
    sh.set_chrome_visible(False)
    assert not sh._chrome.isVisible()
    sh.set_chrome_visible(True)
    assert sh._chrome.isVisible()


@skip_gui
@pytest.mark.gui
def test_expert_shell_module_chips_by_agent():
    from core.ui_mode import MODE_EXPERT
    from ui.expert_shell import GaiaExpertShell

    sh = GaiaExpertShell(MODE_EXPERT, "Gaia Minimal")
    sh.agent_rail.set_agent("life")
    sh.module_bar.set_agent("life")
    _APP.processEvents()
    labels = [b.text() for b in sh.module_bar._chip_group]
    assert any("Calendrier" in t or "Courriel" in t for t in labels)


@skip_gui
@pytest.mark.gui
def test_expert_shell_hides_knowledge_agent():
    from core.agents import ui_agents
    from core.ui_mode import MODE_EXPERT
    from ui.expert_shell import GaiaExpertShell

    ids = [a.id for a in ui_agents()]
    assert "knowledge" not in ids
    sh = GaiaExpertShell(MODE_EXPERT, "Gaia Minimal")
    rail_labels = [b.text() for b in sh.agent_rail._buttons.values()]
    assert not any("Savoir" in t for t in rail_labels)


@skip_gui
@pytest.mark.gui
def test_expert_shell_left_rail_visible_two_tier_hidden():
    """Produit : nav principale = ExpertSidebar à gauche, pas NavTwoTier en haut."""
    from core.ui_mode import MODE_EXPERT
    from ui.expert_shell import GaiaExpertShell
    from ui.expert_sidebar import ExpertSidebar

    sh = GaiaExpertShell(MODE_EXPERT, "Orange Rouille")
    sh.show()
    _APP.processEvents()
    assert sh.WIDTH == ExpertSidebar.WIDTH
    assert getattr(sh, "expert_sidebar", None) is not None
    assert sh.expert_sidebar.isVisible()
    assert sh._body.indexOf(sh.expert_sidebar) == 0
    assert sh._body.indexOf(sh.surface_stack) > 0
    assert not sh.nav_two_tier.isVisible()
    assert not sh.agent_rail.isVisible()
    assert not sh.module_bar.isVisible()
    assert len(sh.nav_buttons) == len(sh.expert_sidebar.nav_buttons)
    assert len(sh.nav_buttons) >= 10
    sh.set_chrome_visible(False)
    _APP.processEvents()
    assert sh.expert_sidebar.isVisible(), "le rail gauche reste en expert si seul le header est masqué"
