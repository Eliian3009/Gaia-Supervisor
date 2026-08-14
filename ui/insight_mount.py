"""Montage partagé du rail InsightRail — tous shells / skins."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLayout

from ui.insight_rail import InsightRail


def theme_accent() -> str:
    from ui.themes import get_t

    return str(get_t().get("accent", "#f09040"))


def attach_insight_rail(layout: QHBoxLayout | QLayout, *, before_stretch: bool = True) -> InsightRail:
    """Ajoute InsightRail à droite d'un layout horizontal."""
    rail = InsightRail()
    if isinstance(layout, QHBoxLayout):
        layout.addWidget(rail)
    else:
        layout.addWidget(rail)
    ensure_insight_visible(rail)
    return rail


def ensure_insight_visible(rail: InsightRail | None) -> None:
    """Rail toujours visible — pleine hauteur, largeur fixe."""
    if rail is None:
        return
    rail.setVisible(True)
    rail.setFixedWidth(rail.WIDTH)


def apply_insight_skin(rail: InsightRail | None, accent: str | None = None) -> None:
    if rail is None:
        return
    ensure_insight_visible(rail)
    if accent is None:
        accent = theme_accent()
    if hasattr(rail, "set_skin_accent"):
        rail.set_skin_accent(accent)

