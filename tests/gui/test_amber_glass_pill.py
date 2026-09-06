"""Tests boutons verre ambre (pilules rectangulaires)."""
from __future__ import annotations

import pytest


@pytest.fixture
def app():
    from PyQt6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


@pytest.mark.gui
def test_amber_glass_pill_renders(app):
    from ui.amber_glass_pill import AmberGlassPillButton

    btn = AmberGlassPillButton("Ga-ia", "#c87840", radius=14)
    btn.resize(90, 30)
    btn.show()
    app.processEvents()
    pm = btn.grab()
    assert not pm.isNull()
    assert pm.width() > 0


@pytest.mark.gui
def test_agent_rail_uses_amber_pills(app):
    from ui.amber_glass_pill import AmberGlassPillButton
    from ui.shell_chrome import AgentRail

    rail = AgentRail()
    rail.show()
    app.processEvents()
    assert all(isinstance(b, AmberGlassPillButton) for b in rail._buttons.values())


@pytest.mark.gui
def test_module_chips_amber_glass(app):
    from ui.amber_glass_pill import AmberGlassPillButton
    from ui.shell_chrome import ModuleChipBar

    bar = ModuleChipBar()
    bar.show()
    app.processEvents()
    assert len(bar._chip_group) >= 1
    assert all(isinstance(c, AmberGlassPillButton) for c in bar._chip_group)
