"""Typographie chrome Gaia-Opal — police organique + tailles resserrées."""
from __future__ import annotations

from pathlib import Path

from PyQt6.QtGui import QFont, QFontDatabase

_REPO = Path(__file__).resolve().parent.parent
_FONT_FILES = (
    _REPO / "assets" / "fonts" / "Nunito-Regular.ttf",
)


def _ensure_fonts_loaded():
    """Charge les polices Nunito si pas déjà présentes dans Qt."""
    try:
        from PyQt6.QtWidgets import QApplication
        app = QApplication.instance()
        if app is None:
            return
        loaded = set(QFontDatabase.applicationFontFamilies())
        if "Nunito" not in loaded:
            for _f in _FONT_FILES:
                if _f.exists():
                    QFontDatabase.addApplicationFont(str(_f))
    except Exception:
        pass


def chrome_font(size=None, bold=False):
    """Police standard du chrome — Nunito, taille resserrée."""
    _ensure_fonts_loaded()
    _size = int(size if size is not None else chrome_px())
    _f = QFont("Nunito", _size)
    _f.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
    if bold:
        _f.setWeight(QFont.Weight.Bold)
    return _f


def chrome_px():
    return 13


def apply_app_font():
    """Applique la police Nunito à toute l'application Qt."""
    _ensure_fonts_loaded()
    _app = getattr(__import__("PyQt6.QtWidgets", fromlist=["QApplication"]).QApplication, "instance", lambda: None)()
    if _app is not None:
        _app.setFont(chrome_font())


def organic_family_css():
    return "QWidget { font-family: 'Nunito', 'Segoe UI', sans-serif; }"
