"""Tests sidebar expert (ExpertSidebar)."""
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
def test_expert_sidebar_builds():
    from core.ui_mode import MODE_EXPERT
    from ui.expert_sidebar import ExpertSidebar
    from core.agents.nav import agent_nav_groups

    sb = ExpertSidebar(MODE_EXPERT, "Gaia Crystal")
    sb.show()
    _APP.processEvents()
    assert sb.WIDTH == 284
    expected = sum(len(specs) for _, specs in agent_nav_groups())
    assert len(sb.nav_buttons) == expected


@skip_gui
@pytest.mark.gui
def test_expert_sidebar_active_panel():
    from core.ui_mode import MODE_EXPERT
    from ui.expert_sidebar import ExpertSidebar
    from apps.registry import panel_index

    sb = ExpertSidebar(MODE_EXPERT, "Gaia Crystal")
    idx = panel_index("connection_hub")
    sb.set_active_panel(idx)
    active = [b for b in sb.nav_buttons if b.isChecked()]
    assert len(active) == 1
    assert active[0].app_id == "connection_hub"


@skip_gui
@pytest.mark.gui
def test_expert_sidebar_shows_version():
    from core.gaia_common import GAIA_VERSION
    from core.ui_mode import MODE_EXPERT
    from ui.expert_sidebar import ExpertSidebar

    sb = ExpertSidebar(MODE_EXPERT, "Orange Rouille")
    assert GAIA_VERSION in sb.identity.text()


@skip_gui
@pytest.mark.gui
def test_nav_group_toggle():
    from core.ui_mode import MODE_EXPERT
    from ui.expert_sidebar import ExpertSidebar, NavGroupCard
    from apps.registry import expert_nav_groups

    groups = expert_nav_groups()
    card = NavGroupCard("knowledge", groups[0][0], list(groups[0][1]))
    card._toggle()
    assert not card._expanded
    card._toggle()
    assert card._expanded
