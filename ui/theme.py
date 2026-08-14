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

# ---------------------------------------------------------------------------
# Tokens canoniques — valeurs par défaut = "Orange Rouille" (thème actif).
# ---------------------------------------------------------------------------
THEME: dict[str, Any] = {
    # Surfaces
    "bg":           "#0e0805",   # fond racine (#gaia_canvas)
    "bg_alt":       "#181008",   # panneaux secondaires, champs (panel)
    "surface":      "#261610",   # cartes, modules (panel2)
    "border":       "#6b4428",   # bordures, séparateurs (line)
    # Accents
    "accent":       "#f09040",   # accent principal (focus, titres, rails)
    "accent_hover": "#ffc070",   # accent clair : hover, checked
    "accent_dim":   "#a07858",   # accent assombri : dégradés (dim)
    # Texte
    "fg":           "#faf0e4",   # texte principal (ink)
    "fg_muted":     "#d4a882",   # texte secondaire (muted)
    "fg_dim":       "#a07858",   # texte discret (dim)
    "on_accent":    "#1a0c06",   # texte sur fond accent (contraste WCAG)
    # États
    "success":      "#d4b85a",   # ok / succès (green)
    "warning":      "#f0b848",   # avertissement (gold)
    "danger":       "#e85a30",   # erreur / danger (red)
    "selection":    "#3d2414",   # sélection, hover boutons (sel)
    # Hover calculés (accent alpha) — régénérés par sync()
    "hover_rgba":   "rgba(240, 144, 64, 0.35)",
    "hover_soft":   "rgba(240, 144, 64, 0.08)",
    # Rayons
    "radius":       "10px",      # cartes, champs, boutons
    "radius_lg":    "12px",      # en-têtes de module, grands conteneurs
    # Typographie
    "font_family":  "'Nunito','Quicksand','Segoe UI',sans-serif",
    "font_mono":    "'Consolas','Courier New',monospace",
    "font_size":    "12px",
    "font_size_sm": "10px",
    "font_zoom":    1.0,   # V37 — zoom police global (clamp 0.8 → 1.6)
}

# Clés canoniques exigées (contrat Volume 32)
REQUIRED_KEYS = (
    "bg", "bg_alt", "fg", "fg_muted", "accent", "accent_hover",
    "border", "danger", "success", "radius", "font_family",
)

# Mapping tokens canoniques -> clés historiques ui.themes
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

# ---------------------------------------------------------------------------
# V37 — Accessibilité : correctifs de contraste AA (WCAG 2.1, texte >= 4.5:1)
# ---------------------------------------------------------------------------
# Thèmes dont un couple texte/fond échoue le ratio AA — valeurs corrigées
# appliquées par sync() (aucune modification de ui/themes.py). Les valeurs
# « dim » servent aussi aux textes désactivés (exempts WCAG) : on les corrige
# quand même pour les libellés discrets (QLabel#dim, QStatusBar).
_AA_FIXES: dict[str, dict[str, str]] = {
    "Opal Light":    {"dim": "#4e5866", "gold": "#9f6006"},
    "Gaia Friendly": {"dim": "#5f6674", "green": "#13773a", "gold": "#9d5e05"},
    "Opal Pro":      {"dim": "#7d8795"},
}

# Bornes du zoom de police (V37)
FONT_ZOOM_MIN = 0.8
FONT_ZOOM_MAX = 1.6


def _hover(hex_color: str, alpha: float) -> str:
    """Convertit un hex en rgba() pour les surbrillances."""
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
    # V37 — contraste AA : corrige les couples texte/fond < 4.5:1 du thème actif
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


def missing_keys() -> list[str]:
    """Clés obligatoires absentes de THEME (garde-fou Volume 32)."""
    return [k for k in REQUIRED_KEYS if k not in THEME]


# ---------------------------------------------------------------------------
# V37 — Accessibilité : zoom police + contraste AA + focus visible
# ---------------------------------------------------------------------------
def set_font_zoom(zoom: float) -> float:
    """Règle le zoom de police global (clamp 0.8 → 1.6). Retourne la valeur."""
    try:
        z = float(zoom)
    except (TypeError, ValueError):
        z = 1.0
    THEME["font_zoom"] = min(FONT_ZOOM_MAX, max(FONT_ZOOM_MIN, z))
    return THEME["font_zoom"]


def font_zoom() -> float:
    """Zoom de police courant (1.0 = taille de base)."""
    return float(THEME.get("font_zoom", 1.0))


def _fs(px: int, t: dict[str, Any] | None = None) -> str:
    """Taille de police en px, multipliée par le zoom (plancher 8px)."""
    z = float((t or THEME).get("font_zoom", 1.0))
    return f"{max(8, round(px * z))}px"


def contrast_ratio(hex_a: str, hex_b: str) -> float:
    """Ratio de contraste WCAG 2.1 entre deux couleurs hex (1.0 → 21.0).

    AA texte normal : >= 4.5 ; AA texte large / UI : >= 3.0.
    """
    def _lum(h: str) -> float:
        h = h.lstrip("#")
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        r, g, b = int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255

        def f(c: float) -> float:
            return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

        return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

    la, lb = _lum(hex_a), _lum(hex_b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def build_qss(t: dict[str, Any] | None = None) -> str:
    """QSS global généré depuis les tokens THEME (base widgets).

    Couvre les widgets racine (fenêtre, labels, boutons, champs, barres,
    scrollbars, menus, tooltips). Les QSS spécifiques (cartes, shells)
    vivent dans ui.card_styles et se superposent par objectName.
    """
    if t is None:
        sync()
        t = THEME
    fam = t.get("font_family", THEME["font_family"])
    mono = t.get("font_mono", THEME["font_mono"])
    fs = _fs  # V37 — tailles zoomées (font_zoom)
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
    """Point d'entrée unifié : applique le thème complet (QSS + palette).

    Délègue au moteur existant ``ui.themes.apply_theme_opal`` (comportement
    inchangé : textures Wasteland, palette, sync card_styles), puis
    rafraîchit les tokens ``THEME``. Retourne ``THEME``.
    """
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
    """V37 — surcouche accessibilité : zoom police + focus visible (AA).

    À concaténer APRÈS le QSS de ui.themes (dans Qt, la règle postérieure
    gagne à spécificité égale) :
        app.setStyleSheet(app.styleSheet() + access_qss())

    - Zoom : reprend les sélecteurs font-size de ui.themes (mêmes tailles
      de base) multipliés par ``font_zoom`` → le zoom s'applique partout.
    - Focus visible : bordure accent sur :focus (boutons, champs, listes)
      pour la navigation clavier — contraste AA garanti par l'accent.
    """
    if t is None:
        sync()
        t = THEME
    accent = t["accent"]
    focus = (
        "QPushButton:focus, QComboBox:focus, QCheckBox:focus, QListWidget:focus, "
        f"QLineEdit:focus, QTextEdit:focus {{ border: 2px solid {accent}; }}"
        f"QPushButton:focus, QListWidget:focus {{ outline: 2px solid {accent}; outline-offset: 1px; }}"
    )
    return f"""
QWidget {{ font-size: {_fs(12, t)}; }}
QLabel#title {{ font-size: {_fs(15, t)}; }}
QLabel#muted {{ font-size: {_fs(12, t)}; }}
QLabel#dim {{ font-size: {_fs(11, t)}; }}
QLabel#group_label {{ font-size: {_fs(9, t)}; }}
QPushButton {{ font-size: {_fs(12, t)}; }}
QPushButton#bar_btn {{ font-size: {_fs(16, t)}; }}
QComboBox {{ font-size: {_fs(12, t)}; }}
QCheckBox {{ font-size: {_fs(12, t)}; }}
QListWidget {{ font-size: {_fs(12, t)}; }}
QLineEdit {{ font-size: {_fs(12, t)}; }}
QTextEdit {{ font-size: {_fs(12, t)}; }}
QProgressBar {{ font-size: {_fs(10, t)}; }}
QStatusBar {{ font-size: {_fs(11, t)}; }}
QToolTip {{ font-size: {_fs(11, t)}; }}
QMenu {{ font-size: {_fs(12, t)}; }}
{focus}
"""
