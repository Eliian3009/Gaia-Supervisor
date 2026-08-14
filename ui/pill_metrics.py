"""Métriques partagées — onglets / pilules (largeur ×2, relief, rangées équilibrées)."""
from __future__ import annotations

from PyQt6.QtGui import QFont, QFontMetrics
from PyQt6.QtWidgets import QPushButton, QWidget

from ui.ui_typography import chrome_font

# Onglets chrome & suggestions (padding horizontal ×2)
TAB_MIN_HEIGHT = 34
TAB_PAD_X = 24
TAB_RADIUS = 13
TAB_RELIEF = 1.34
TAB_SPACING = 6
TAB_ROW_HEIGHT = 42
TAB_FONT_PT = 10

CHROME_HEADER_H = 52
CHROME_SKIN_ROW_H = 54
CHAT_BAR_H = 42
SUGGESTION_ROW_H = 42

ICON_BTN_SIZE = 34
ICON_BTN_RELIEF = 1.22
SKIN_BTN_SIZE = 48
SKIN_BTN_RELIEF = 1.28


def tab_font(*, weight: QFont.Weight = QFont.Weight.DemiBold) -> QFont:
    return chrome_font(TAB_FONT_PT, weight=weight)


def apply_tab_sizing(btn: QPushButton, *, min_height: int = TAB_MIN_HEIGHT, pad_x: int = TAB_PAD_X) -> None:
    """Largeur minimale ×2 via padding horizontal généreux."""
    btn.setMinimumHeight(min_height)
    fm = QFontMetrics(btn.font())
    text = btn.text() or ""
    min_w = fm.horizontalAdvance(text) + pad_x * 2
    btn.setMinimumWidth(max(84, min_w))


def apply_row_layout(
    widget: QWidget,
    *,
    height: int = TAB_ROW_HEIGHT,
    margins: tuple[int, int, int, int] = (8, 3, 8, 3),
    spacing: int = TAB_SPACING,
) -> None:
    widget.setFixedHeight(height)
    lay = widget.layout()
    if lay is not None:
        lay.setContentsMargins(*margins)
        lay.setSpacing(spacing)
