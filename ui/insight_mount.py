"""Montage partagé du rail InsightRail — tous shells (expert / novice / minimal)."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLayout

from ui.insight_rail import InsightRail


from ui.amber_glass import theme_accent


def accent_hex() -> str:
    """Couleur d'accent courante (hex) — dérivée du thème actif."""
    return theme_accent().name()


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
        accent = accent_hex()
    if hasattr(rail, "set_skin_accent"):
        rail.set_skin_accent(accent)

