"""Contracts for the shared sculpted-surface language."""
from __future__ import annotations

import pytest
from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QColor, QImage, QPainter, QPainterPath


def _tokens() -> dict[str, str]:
    return {
        "panel": "#181008",
        "panel2": "#261610",
        "line": "#6b4428",
        "accent": "#f09040",
        "accent2": "#ffc070",
    }


def test_surface_qss_section_contains_two_depth_edges():
    from ui.surface_effects import surface_qss

    qss = surface_qss(_tokens(), "section", 14)

    assert "border-top:" in qss
    assert "border-bottom:" in qss
    assert "border-radius: 14px" in qss


def test_surface_qss_rejects_unknown_level():
    from ui.surface_effects import surface_qss

    with pytest.raises(ValueError, match="Unknown surface level"):
        surface_qss(_tokens(), "unknown", 10)


def test_sculpted_surface_paints_contained_active_control():
    from ui.surface_effects import paint_sculpted_surface

    image = QImage(80, 36, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    rect = QRectF(1, 1, 78, 34)
    path = QPainterPath()
    path.addRoundedRect(rect, 12, 12)
    paint_sculpted_surface(
        painter, path, rect, QColor("#f09040"), "control", True, QRectF(image.rect())
    )
    painter.end()

    assert image.pixelColor(40, 18).alpha() > 0


def test_card_qss_uses_section_surface_relief():
    from ui import card_styles

    card_styles.sync_from_theme()

    assert "border-top:" in card_styles.CARD_QSS
    assert "border-bottom:" in card_styles.CARD_QSS


def test_global_qss_recesses_fields_without_full_accent_outline():
    from ui.theme import build_qss

    qss = build_qss()

    assert "QLineEdit" in qss
    assert "border-top:" in qss
