"""Métriques partagées — chrome, onglets, chat (source unique)."""
from __future__ import annotations

from PyQt6.QtGui import QFont, QFontMetrics
from PyQt6.QtWidgets import QPushButton, QWidget

from ui.ui_typography import chrome_font, chrome_px

# Onglets / pilules (padding horizontal ×2)
TAB_MIN_HEIGHT = 34
TAB_PAD_X = 24
TAB_RADIUS = 13
TAB_RELIEF = 1.34
TAB_SPACING = 6
TAB_ROW_HEIGHT = 42
TAB_FONT_PT = 10

CHROME_HEADER_H = 52
CHROME_ROW_MARGINS = (10, 4, 10, 4)
CHROME_SKIN_ROW_H = 54
CHAT_BAR_H = 42
SUGGESTION_ROW_H = 42
COMPOSER_H = 52
COMPOSER_MARGINS = (10, 6, 10, 6)
CHAT_BUBBLE_MAX_W = 640

ICON_BTN_SIZE = 34
ICON_BTN_RELIEF = 1.22
SKIN_BTN_SIZE = 48
SKIN_BTN_RELIEF = 1.28

# Hauteurs par skin — (module_bar, agent_rail)
SKIN_ROW_HEIGHTS: dict[str, tuple[int, int]] = {
    "chat-first": (42, 42),
    "hub-tuiles": (42, 44),
    "rail-contextuel": (42, 42),
    "onglets-recherche": (44, 42),
    "flux-unique": (38, 42),
}

# Apps conversation : masquer la topbar du stage (chrome shell suffit)
CHAT_STAGE_APPS = frozenset({"gaia_hub", "chat", "cube"})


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
    margins: tuple[int, int, int, int] = CHROME_ROW_MARGINS,
    spacing: int = TAB_SPACING,
) -> None:
    widget.setFixedHeight(height)
    lay = widget.layout()
    if lay is not None:
        lay.setContentsMargins(*margins)
        lay.setSpacing(spacing)


def apply_toolbar_layout(widget: QWidget, *, height: int = CHAT_BAR_H) -> None:
    """Barre horizontale au-dessus du chat (hub, sélecteur modèle)."""
    widget.setFixedHeight(height)
    lay = widget.layout()
    if lay is not None:
        lay.setContentsMargins(*CHROME_ROW_MARGINS)
        lay.setSpacing(TAB_SPACING)


def apply_composer_layout(widget: QWidget) -> None:
    widget.setFixedHeight(COMPOSER_H)
    lay = widget.layout()
    if lay is not None:
        lay.setContentsMargins(*COMPOSER_MARGINS)
        lay.setSpacing(TAB_SPACING)
