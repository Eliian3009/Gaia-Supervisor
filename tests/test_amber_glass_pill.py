"""Tests boutons verre ambre (pilules rectangulaires)."""
from __future__ import annotations

import pytest


@pytest.fixture
def app():
    from PyQt6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


def test_amber_glass_pill_renders(app):
    from ui.amber_glass_pill import AmberGlassPillButton

    btn = AmberGlassPillButton("Ga-ia", "#c87840", radius=14)
    btn.resize(90, 30)
    btn.show()
    app.processEvents()
    pm = btn.grab()
    assert not pm.isNull()
    assert pm.width() > 0


def test_agent_rail_uses_amber_pills(app):
    from ui.amber_glass_pill import AmberGlassPillButton
    from ui.shell_chrome import AgentRail

    rail = AgentRail()
    rail.show()
    app.processEvents()
    assert all(isinstance(b, AmberGlassPillButton) for b in rail._buttons.values())


def test_module_chips_amber_glass(app):
    from ui.amber_glass_pill import AmberGlassPillButton
    from ui.shell_chrome import ModuleChipBar

    bar = ModuleChipBar()
    bar.show()
    app.processEvents()
    assert len(bar._chip_group) >= 1
    assert all(isinstance(c, AmberGlassPillButton) for c in bar._chip_group)


def test_amber_glass_uses_shared_sculpted_contour(monkeypatch):
    from PyQt6.QtCore import QRectF
    from PyQt6.QtGui import QColor, QImage, QPainter
    import ui.surface_effects as surface_effects
    from ui.amber_glass import paint_amber_glass, rounded_rect_path

    calls = []
    monkeypatch.setattr(
        surface_effects,
        "paint_sculpted_surface",
        lambda *args, **kwargs: calls.append((args, kwargs)),
    )
    image = QImage(80, 36, QImage.Format.Format_ARGB32_Premultiplied)
    painter = QPainter(image)
    bounds = QRectF(1, 1, 78, 34)
    paint_amber_glass(
        painter, rounded_rect_path(bounds, 12), bounds, QColor("#f09040"), checked=True
    )
    painter.end()

    assert calls
    assert calls[0][0][4] == "control"
    assert calls[0][0][5] is True
