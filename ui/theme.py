"""ui/theme.py — Tokens unifiés du thème Gaia-Opal (Volume 32, anti-slop).

UNE SEULE source de valeurs : le dict ``THEME``.
- ``ui.themes``      : 10 palettes commutables à chaud (source historique, inchangée).
- ``ui.theme``       : tokens canoniques ``THEME`` + ``build_qss()`` + ``apply_theme()``.
- ``ui.card_styles`` : dérive ses constantes depuis ``THEME`` (aucun hex en dur).

Les valeurs par défaut de ``THEME`` = thème actif **Copper Console** (Wasteland).
Aucun widget ne hardcode de couleur : tout passe par ``THEME`` / ``get_t()``.

Règle : ce module n'importe PyQt6 que dans les fonctions (import headless OK).
"""
from __future__ import annotations

from typing import Any

from ui.themes import THEME_DEFAULT, THEMES

# ---------------------------------------------------------------------------
# Tokens canoniques — valeurs par défaut dérivées de la palette active.
# ---------------------------------------------------------------------------
_DEFAULT_PALETTE = THEMES[THEME_DEFAULT]

THEME: dict[str, Any] = {
    # Surfaces
    "bg":           _DEFAULT_PALETTE["bg"],       # fond racine (#gaia_canvas)
    "bg_alt":       _DEFAULT_PALETTE["panel"],    # panneaux secondaires, champs
    "surface":      _DEFAULT_PALETTE["panel2"],   # cartes, modules
    "border":       _DEFAULT_PALETTE["line"],     # bordures, séparateurs
    # Accents
    "accent":       _DEFAULT_PALETTE["accent"],   # accent principal (focus, titres, rails)
    "accent_hover": _DEFAULT_PALETTE["accent2"],  # accent clair : hover, checked
    "accent_dim":   _DEFAULT_PALETTE["dim"],      # accent assombri : dégradés (dim)
    # Texte
    "fg":           _DEFAULT_PALETTE["ink"],       # texte principal
    "fg_muted":     _DEFAULT_PALETTE["muted"],     # texte secondaire
    "fg_dim":       _DEFAULT_PALETTE["dim"],       # texte discret
    "on_accent":    _DEFAULT_PALETTE["on_accent"], # texte sur fond accent
    # États
    "success":      _DEFAULT_PALETTE["green"],    # ok / succès
    "warning":      _DEFAULT_PALETTE["gold"],     # avertissement
    "danger":       _DEFAULT_PALETTE["red"],      # erreur / danger
    "selection":    _DEFAULT_PALETTE["sel"],      # sélection, hover boutons
    # Hover calculés (accent alpha) — régénérés par sync()
    "hover_rgba":   "",
    "hover_soft":   "",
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
    """Retourne exactement le QSS appliqué par le moteur runtime.

    Sans argument, le QSS reflète le thème actif. Une mapping explicite est
    appliquée au même jeu de règles sans changer le thème actif.
    """
    if t is None:
        sync()
    from ui.themes import apply_theme_opal

    class _QssTarget:
        style_sheet = ""

        def setStyleSheet(self, qss: str) -> None:
            self.style_sheet = qss

    target = _QssTarget()
    apply_theme_opal(target)
    if t is None:
        return target.style_sheet

    from ui.themes import get_t

    active = get_t()
    qss = target.style_sheet
    for token, palette_key in _THEMES_MAP.items():
        if token in t and palette_key in active:
            qss = qss.replace(str(active[palette_key]), str(t[token]))
    return qss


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
