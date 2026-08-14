"""Typographie chrome Gaia-Opal — police organique + tailles resserrées."""
from __future__ import annotations

from pathlib import Path

from PyQt6.QtGui import QFont, QFontDatabase

_REPO = Path(__file__).resolve().parent.parent
_FONT_FILES = (
    _REPO / "assets" / "fonts" / "Nunito-Regular.ttf",
)
_LOADED = False
_FAMILY: str | None = None
FALLBACK_FAMILY = "Nunito"
SIZE_BUMP = 2


def ensure_ui_fonts() -> str:
    """Charge les polices embarquées et retourne le nom de famille Qt."""
    global _LOADED, _FAMILY
    if _LOADED and _FAMILY:
        return _FAMILY
    for path in _FONT_FILES:
        if path.is_file():
            QFontDatabase.addApplicationFont(str(path))
    families = QFontDatabase.families()
    for name in (FALLBACK_FAMILY, "Nunito Sans"):
        if name in families:
            _FAMILY = name
            break
    else:
        _FAMILY = families[0] if families else "Segoe UI"
    _LOADED = True
    return _FAMILY


def organic_family() -> str:
    return ensure_ui_fonts()


def organic_family_css() -> str:
    fam = organic_family()
    return f"'{fam}', 'Nunito', 'Quicksand', 'Segoe UI', sans-serif"


def chrome_font(point_size: int, *, weight: QFont.Weight = QFont.Weight.Normal) -> QFont:
    font = QFont(organic_family(), point_size + SIZE_BUMP)
    font.setWeight(weight)
    return font


def chrome_px(base_px: int) -> int:
    return base_px + SIZE_BUMP


def apply_app_font(app) -> None:
    """Police par défaut de l'application."""
    app.setFont(chrome_font(11))
