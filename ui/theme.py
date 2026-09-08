"""ui/theme.py — Tokens unifiés du thème Gaia-Opal (Volume 32, anti-slop).

UNE SEULE source de valeurs : le dict ``THEME``.
- ``ui.themes``      : 8 palettes commutable à chaud (source historique, inchangée).
- ``ui.theme``       : tokens canoniques ``THEME`` + ``build_qss()`` + ``apply_theme()``.
- ``ui.card_styles`` : dérive ses constantes depuis ``THEME`` (aucun hex en dur).

Les valeurs par défaut de ``THEME`` = thème actif **Orange Rouille** (Wasteland).
Aucun widget ne hardcode de couleur : tout passe par ``THEME`` / ``get_t()``.

Règle : ce module n'importe PyQt6 que dans les fonctions (import headless OK).
"""
from __future__ import annotations

from typing import Any

# Tokens canoniques — valeurs par défaut = "Orange Rouille" (thème actif).
THEME: dict[str, Any] = {
    "bg":           "#0e0805",
    "bg_alt":       "#181008",
    "surface":      "#261610",
    "border":       "#6b4428",
    "accent":       "#f09040",
    "accent_hover": "#ffc070",
    "accent_dim":   "#a07858",
    "fg":           "#faf0e4",
    "fg_muted":     "#d4a882",
    "fg_dim":       "#a07858",
    "on_accent":    "#1a0c06",
    "success":      "#d4b85a",
    "warning":      "#f0b848",
    "danger":       "#e85a30",
    "selection":    "#3d2414",
    "hover_rgba":   "rgba(240, 144, 64, 0.35)",
    "hover_soft":   "rgba(240, 144, 64, 0.08)",
    "radius":       "10px",
    "radius_lg":    "12px",
    "font_family":  "'Nunito','Quicksand','Segoe UI',sans-serif",
    "font_mono":    "'Consolas','Courier New',monospace",
    "font_size":    "12px",
    "font_size_sm": "10px",
    "font_zoom":    1.0,
}

REQUIRED_KEYS = (
    "bg", "bg_alt", "fg", "fg_muted", "accent", "accent_hover",
    "border", "danger", "success", "radius", "font_family",
)

_THEMES_MAP = {
    "bg": "bg",
    "bg_alt": "panel",
    "surface": "panel2",
    "border": "line",
    "accent": "accent",
    "accent_hover": "accent2",
    "accent_dim": "dim",
    "fg": "ink",
    "fg_muted": "muted",
    "fg_dim": "dim",
    "success": "green",
    "warning": "gold",
    "danger": "red",
    "on_accent": "on_accent",
    "selection": "sel",
}

_AA_FIXES: dict[str, dict[str, str]] = {
    "Opal Light":    {"dim": "#4e5866", "gold": "#9f6006"},
    "Gaia Friendly": {"dim": "#5f6674", "green": "#13773a", "gold": "#9d5e05"},
    "Opal Pro":      {"dim": "#7d8795"},
}

FONT_ZOOM_MIN = 0.8
FONT_ZOOM_MAX = 1.6


def _hover(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


def sync(t: dict[str, Any] | None = None) -> dict[str, Any]:
    """Rafraîchit THEME depuis le thème actif (ui.themes.get_t())."""
    if t is None:
        try:
            from ui.themes import get_t
            t = get_t()
        except Exception:
            t = {}
    for key, src in _THEMES_MAP.items():
        if src in t:
            THEME[key] = t[src]
    try:
        from ui.themes import _current_theme_name
        fixes = _AA_FIXES.get(_current_theme_name, {})
    except Exception:
        fixes = {}
    for key, val in fixes.items():
        if key in THEME:
            THEME[key] = val
    THEME["hover_rgba"] = _hover(THEME["accent"], 0.35)
    THEME["hover_soft"] = _hover(THEME["accent"], 0.08)
    return THEME


def set_font_zoom(zoom: float) -> float:
    """Règle le zoom de police global (clamp 0.8 → 1.6)."""
    try:
        z = float(zoom)
    except (TypeError, ValueError):
        z = 1.0
    THEME["font_zoom"] = min(FONT_ZOOM_MAX, max(FONT_ZOOM_MIN, z))
    return THEME["font_zoom"]


def font_zoom() -> float:
    return float(THEME.get("font_zoom", 1.0))


def _fs(px: int, t: dict[str, Any] | None = None) -> str:
    z = float((t or THEME).get("font_zoom", 1.0))
    return f"{max(8, round(px * z))}px"


def build_qss(t: dict[str, Any] | None = None) -> str:
    """QSS global généré depuis les tokens THEME."""
    if t is None:
        sync()
        t = THEME
    fam = t.get("font_family", THEME["font_family"])
    mono = t.get("font_mono", THEME["font_mono"])
    fs = _fs
    return f"""
QMainWindow, QDialog, QMessageBox {{ background: {t['bg']}; }}
QWidget {{ background: transparent; color: {t['fg']}; font-family: {fam}; font-size: {fs(12, t)}; }}
QWidget#gaia_canvas {{ background: {t['bg']}; }}
QStackedWidget#panels {{ background: transparent; }}
QSplitter {{ background: transparent; }}
QLabel {{ color: {t['fg']}; background: transparent; }}
QLabel#title {{ font-size: {fs(15, t)}; font-weight: 600; color: {t['fg']}; }}
QLabel#muted {{ color: {t['fg_muted']}; font-size: {fs(12, t)}; }}
QLabel#dim {{ color: {t['fg_dim']}; font-size: {fs(11, t)}; }}
QLabel#live_ok {{ color: {t['success']}; font-weight: 600; }}
QPushButton {{ background: {t['surface']}; color: {t['fg']};
    border: 1px solid {t['border']}; border-radius: {t['radius']};
    padding: 6px 12px; font-size: {fs(12, t)}; text-align: left; }}
QPushButton:hover {{ background: {t['selection']}; border-color: {t['accent']}; }}
QPushButton:pressed, QPushButton:checked {{ background: {t['selection']}; color: {t['accent']}; }}
QPushButton:disabled {{ color: {t['fg_dim']}; background: {t['bg_alt']}; border-color: {t['border']}; }}
QPushButton#primary {{ background: {t['accent']}; color: {t['on_accent']};
    font-weight: 600; border: none; }}
QPushButton#primary:hover {{ background: {t['accent_hover']}; }}
QComboBox {{ background: {t['surface']}; color: {t['fg']};
    border: 1px solid {t['border']}; border-radius: {t['radius']}; padding: 5px 8px; font-size: {fs(12, t)}; }}
QComboBox QAbstractItemView {{ background: {t['surface']}; color: {t['fg']};
    selection-background-color: {t['selection']}; selection-color: {t['accent']}; }}
QCheckBox {{ color: {t['fg']}; spacing: 6px; background: transparent; font-size: {fs(12, t)}; }}
QCheckBox::indicator {{ width: 16px; height: 16px; background: {t['surface']};
    border: 1px solid {t['border']}; border-radius: 3px; }}
QCheckBox::indicator:checked {{ background: {t['accent']}; border-color: {t['accent']}; }}
QListWidget {{ background: {t['surface']}; border: 1px solid {t['border']};
    outline: none; font-family: {mono}; font-size: {fs(12, t)}; }}
QListWidget::item {{ background: transparent; color: {t['fg_muted']}; padding: 4px 8px; }}
QListWidget::item:hover, QListWidget::item:selected {{ background: {t['selection']}; color: {t['fg']}; }}
QLineEdit {{ background: {t['surface']}; color: {t['fg']};
    border: 1px solid {t['border']}; border-radius: {t['radius']};
    padding: 6px 10px; font-family: {mono}; font-size: {fs(12, t)}; }}
QTextEdit {{ background: {t['surface']}; color: {t['fg']};
    border: 1px solid {t['border']}; border-radius: {t['radius']}; padding: 6px;
    font-family: {mono}; font-size: {fs(12, t)}; }}
QProgressBar {{ border: 1px solid {t['border']}; border-radius: {t['radius']};
    background: {t['surface']}; color: {t['fg']}; font-size: {fs(10, t)}; }}
QProgressBar::chunk {{ background: {t['accent']}; border-radius: 5px; }}
QScrollArea {{ border: none; background: transparent; }}
QScrollBar:vertical {{ width: 10px; background: {t['bg_alt']}; }}
QScrollBar::handle:vertical {{ background: {t['border']}; border-radius: 5px; min-height: 24px; }}
QScrollBar:horizontal {{ height: 10px; background: {t['bg_alt']}; }}
QScrollBar::handle:horizontal {{ background: {t['border']}; border-radius: 5px; min-width: 24px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; width: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: none; }}
QStatusBar {{ background: {t['bg_alt']}; color: {t['fg_dim']};
    border-top: 1px solid {t['border']}; font-size: {fs(11, t)}; }}
QToolTip {{ background: {t['surface']}; color: {t['fg']};
    border: 1px solid {t['accent']}; padding: 4px 6px; font-size: {fs(11, t)}; }}
QMenu {{ background: {t['surface']}; color: {t['fg']}; border: 1px solid {t['border']}; }}
QMenu::item:selected {{ background: {t['selection']}; color: {t['accent']}; }}
QSplitter::handle:horizontal {{ background: {t['border']}; width: 2px; }}
"""


def apply_theme(app, theme_name: str | None = None) -> dict[str, Any]:
    """Point d'entrée unifié : applique le thème complet (QSS + palette)."""
    from ui.themes import apply_theme_opal
    apply_theme_opal(app, theme_name)
    return sync()


def set_theme(name: str) -> None:
    """Bascule le thème courant (sans relancer)."""
    from ui.themes import set_theme as _set
    _set(name)


def get_t() -> dict[str, Any]:
    """Dict du thème actif (fallback : tokens THEME)."""
    try:
        from ui.themes import get_t as _get
        return _get()
    except Exception:
        return dict(THEME)


def access_qss(t: dict[str, Any] | None = None) -> str:
    """V37 — surcouche accessibilité : zoom police + focus visible (AA)."""
    from ui.accessibility_qss import access_qss as _access_qss
    return _access_qss(t)
