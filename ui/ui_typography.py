"""Typographie chrome Gaia-Opal — police organique + tailles resserrées."""
from __future__ import annotations

from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent
_FONT_FILES = (
    _REPO / "assets" / "fonts" / "Inter-Regular.ttf",
    _REPO / "assets" / "fonts" / "Nunito-Regular.ttf",
)
_LOADED = False
_FAMILY: str | None = None
FONT_PREFERENCE = ("Inter", "Nunito", "Nunito Sans", "Lato", "Segoe UI")
FALLBACK_FAMILY = "Inter"
SIZE_BUMP = 3


def ensure_ui_fonts() -> str:
    """Charge les polices embarquées et retourne le nom de famille Qt."""
    global _LOADED, _FAMILY
    if _LOADED and _FAMILY:
        return _FAMILY
    from PyQt6.QtGui import QFontDatabase

    for path in _FONT_FILES:
        if path.is_file():
            QFontDatabase.addApplicationFont(str(path))
    families = QFontDatabase.families()
    # Skip bitmap/non-scalable fonts that break DirectWrite
    _bad = {"8514oem", "Fixedsys", "Modern", "MS Sans Serif", "MS Serif", "Script", "Small Fonts", "System", "Terminal"}
    for name in FONT_PREFERENCE:
        if name in families:
            _FAMILY = name
            break
    else:
        # Pick first scalable font, skip bitmap junk
        for f in families:
            if f not in _bad:
                _FAMILY = f
                break
        else:
            _FAMILY = "Segoe UI"
    _LOADED = True
    return _FAMILY


def organic_family() -> str:
    return ensure_ui_fonts()


def organic_family_css() -> str:
    fam = FONT_PREFERENCE[0]
    try:
        from PyQt6.QtWidgets import QApplication

        if QApplication.instance() is not None:
            fam = organic_family()
    except Exception:
        fam = FONT_PREFERENCE[0]
    # Filter out non-scalable/bitmap fonts (e.g. "8514oem") that break DirectWrite
    _bad = {"8514oem", "Fixedsys", "Modern", "MS Sans Serif", "MS Serif", "Script", "Small Fonts", "System", "Terminal"}
    if fam in _bad or any(ch in fam for ch in "[]{}:;"):
        fam = "Segoe UI"
    return f"'Inter', 'Lato', '{fam}', 'Segoe UI', 'Nunito', 'Quicksand', sans-serif"


def chrome_px(base_px: int = 11) -> int:
    return base_px + SIZE_BUMP


def chrome_font(
    point_size: int | None = None,
    *,
    bold: bool = False,
    weight=None,
):
    """Police chrome — Inter si disponible, sinon Nunito."""
    from PyQt6.QtGui import QFont

    base = 11 if point_size is None else int(point_size)
    font = QFont(organic_family(), chrome_px(base))
    font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
    if weight is not None:
        font.setWeight(weight)
    elif bold:
        font.setWeight(QFont.Weight.Bold)
    return font


def apply_app_font(app) -> None:
    """Police par défaut de l'application."""
    app.setFont(chrome_font(11))
