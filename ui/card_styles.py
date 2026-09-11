"""Styles partagés — cartes (sidebar, colonne état, modules).

Source unique des valeurs : ``ui.theme.THEME`` (aucun hex en dur ici).
Synchronisé avec ``ui.themes`` via ``sync_from_theme()``.
Intègre le thème cuivre/noir avec glassmorphism depuis copper-console.css.
"""
from __future__ import annotations

from ui.card_qss import sync_from_theme, glass_layer, wasteland_active, _rebuild_card_qss
from ui.color_constants import (
    C_BG, C_PANEL, C_PANEL2, C_LINE, C_ACCENT, C_ACCENT_DIM, C_ACCENT2,
    C_MUTED, C_INK, C_OK, C_WARN, C_ERR, C_ON_ACCENT, C_HOVER_RGBA, C_HOVER_SOFT,
    C_COPPER, C_COPPER_BRIGHT, C_COPPER_DARK, C_COPPER_GLOW, C_COPPER_MID,
    C_BG_DARK, C_BG_ALT, C_BG_SURFACE,
    C_GLASS_BG, C_GLASS_BORDER, C_GLASS_BORDER_COPPER,
    C_TEXT_PRIMARY, C_TEXT_MUTED, C_TEXT_DIM,
    STATUS_COLORS,
)
from ui.wasteland_config import WASTELAND_LAYERS

# Réexport pour compatibilité
__all__ = [
    "C_BG", "C_PANEL", "C_PANEL2", "C_LINE", "C_ACCENT", "C_ACCENT_DIM",
    "C_ACCENT2", "C_MUTED", "C_INK", "C_OK", "C_WARN", "C_ERR", "C_ON_ACCENT",
    "C_HOVER_RGBA", "C_HOVER_SOFT", "STATUS_COLORS", "WASTELAND_LAYERS",
    "sync_from_theme", "glass_layer", "wasteland_active",
    # Cuivre / Noir
    "C_COPPER", "C_COPPER_BRIGHT", "C_COPPER_DARK", "C_COPPER_GLOW", "C_COPPER_MID",
    "C_BG_DARK", "C_BG_ALT", "C_BG_SURFACE",
    "C_GLASS_BG", "C_GLASS_BORDER", "C_GLASS_BORDER_COPPER",
    "C_TEXT_PRIMARY", "C_TEXT_MUTED", "C_TEXT_DIM",
    "copper_console_qss", "glassmorphism_qss", "responsive_qss",
]


def canvas_background_qss(t: dict | None = None) -> str:
    """Texture unique sur le widget racine #gaia_canvas."""
    if t is None:
        try:
            from ui.themes import get_t
            t = get_t()
        except Exception:
            t = {}
    if not (t.get("wasteland") or t.get("leather")):
        return f"background: {t.get('bg', C_BG)};"
    try:
        from ui.widgets.wasteland_textures import ensure_textures, glass_tint, qss_surface
        paths = ensure_textures(t)
        master = paths.get("master")
        if master:
            _, alpha = WASTELAND_LAYERS["canvas"]
            return qss_surface(master, glass_tint(t.get("bg", C_BG), alpha))
    except Exception:
        pass
    return f"background: {t.get('bg', C_BG)};"


def center_stage_qss(panel: str, line: str) -> str:
    """QSS zone centrale (topbar + modules)."""
    sync_from_theme()
    return _rebuild_card_qss() + "\nQFrame#center_stage { background: transparent; }"


def shell_qss(panel: str, line: str, *, border_side: str = "left") -> str:
    """QSS de coque (sidebar ou colonne état) — verre sur canvas unique."""
    if wasteland_active():
        bg = f"background: {glass_layer('shell', color=panel)};"
        border = f"border-{border_side}: 1px solid {_hex_to_rgba(C_ACCENT, 0.18)};"
    else:
        bg = f"background: {panel};"
        border = f"border-{border_side}:1px solid {line};"
    polish = ""
    if wasteland_active():
        polish = f"""
QPushButton#primary {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 {C_ACCENT2}, stop:0.45 {C_ACCENT}, stop:1 {C_ERR});
    color: {C_ON_ACCENT};
    border: 1px solid {_hex_to_rgba(C_ACCENT, 0.5)};
    border-radius: 8px;
    font-weight: 700;
    padding: 8px 16px;
}}
QPushButton#primary:hover {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 {C_ACCENT}, stop:1 {C_ACCENT2});
}}
QPushButton#nav_module:checked {{
    border-left: 3px solid {C_ACCENT2};
}}
"""
    return _rebuild_card_qss() + f"\nQFrame#status_column, QFrame#expert_sidebar {{ {bg} {border} }}" + polish


def _hex_to_rgba(hex_color: str, alpha: float) -> str:
    from ui.qss_qt import qt_rgba_from_hex

    return qt_rgba_from_hex(hex_color, alpha)


def status_dot_style(level: str) -> str:
    color = STATUS_COLORS.get(level, C_WARN)
    return f"color:{color}; font-size:10px;"


def chip_badge_style(level: str = "idle", *, on: bool = False) -> str:
    """Style unifié pour chips Autopilot / cluster / RJ45."""
    if on:
        color = C_OK
        bg = _hex_to_rgba(C_OK, 0.14)
        border = _hex_to_rgba(C_OK, 0.55)
    else:
        color = STATUS_COLORS.get(level, C_MUTED)
        bg = _glass_rgba(C_PANEL2, WASTELAND_LAYERS["card"][1]) if wasteland_active() else C_PANEL2
        border = _hex_to_rgba(C_ACCENT, 0.16) if wasteland_active() else C_LINE
    return (
        f"color:{color}; font-size:9px; padding:3px 10px; "
        f"background:{bg}; border:1px solid {border}; border-radius:10px;"
    )


def _glass_rgba(hex_color: str, alpha: float = 0.72) -> str:
    return _hex_to_rgba(hex_color, alpha)


# ── Thème Cuivre / Noir — QSS centralisé (copper-console.css) ────────────────

def copper_console_qss() -> str:
    """QSS complet du thème cuivre/noir (copper-console.css).

    Fond noir, accents cuivre #B87333, texte blanc/cuivre.
    Glassmorphism : transparence, bordures douces, border-radius.
    """
    from ui.qss_qt import sanitize_qt_qss

    return sanitize_qt_qss(f"""
/* ═══════════════════════════════════════════════════════════════════════════
   GAIA-OPAL — Thème Cuivre / Noir (copper-console.css)
   Fond noir · Accents cuivre #B87333 · Glassmorphism
   ═══════════════════════════════════════════════════════════════════════════ */

QMainWindow, QDialog {{
    background: {C_BG_DARK};
    color: {C_TEXT_PRIMARY};
}}

QWidget#gaia_canvas {{
    background: qradialgradient(cx:0.5, cy:0.2, radius:0.8,
        stop:0 {C_BG_ALT}, stop:0.7 {C_BG_DARK}, stop:1 #090705);
}}

/* ── Glassmorphism — cartes et panneaux ─────────────────────────────────── */
QFrame#module_shell, QFrame#status_card, QFrame#module_card {{
    background: {C_GLASS_BG};
    border: 1px solid {C_GLASS_BORDER_COPPER};
    border-radius: 12px;
}}

QFrame#module_shell:hover, QFrame#status_card:hover, QFrame#module_card:hover {{
    border-color: {_hex_to_rgba(C_COPPER, 0.5)};
    background: rgba(184, 115, 51, 0.06);
}}

/* ── En-têtes ───────────────────────────────────────────────────────────── */
QFrame#module_header, QFrame#center_topbar, QFrame#sidebar_brand {{
    background: rgba(184, 115, 51, 0.08);
    border: none;
    border-bottom: 1px solid {_hex_to_rgba(C_COPPER, 0.25)};
    border-radius: 12px 12px 0 0;
}}

/* ── Texte ──────────────────────────────────────────────────────────────── */
QLabel#module_title, QLabel#card_title, QLabel#center_module_title {{
    color: {C_COPPER_BRIGHT};
    font-weight: 800;
    background: transparent;
}}

QLabel#module_subtitle, QLabel#card_body, QLabel#center_module_hint {{
    color: {C_TEXT_MUTED};
    background: transparent;
}}

/* ── Boutons ────────────────────────────────────────────────────────────── */
QPushButton {{
    background: rgba(255, 255, 255, 0.04);
    color: {C_TEXT_PRIMARY};
    border: 1px solid {C_GLASS_BORDER};
    border-radius: 8px;
    padding: 8px 14px;
    font-size: 12px;
}}

QPushButton:hover {{
    background: rgba(184, 115, 51, 0.12);
    border-color: {C_COPPER};
    color: {C_COPPER_BRIGHT};
}}

QPushButton:pressed, QPushButton:checked {{
    background: rgba(184, 115, 51, 0.2);
    border-color: {C_COPPER_BRIGHT};
}}

QPushButton#primary {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 {C_COPPER_BRIGHT}, stop:0.5 {C_COPPER}, stop:1 {C_COPPER_DARK});
    color: {C_TEXT_PRIMARY};
    border: 1px solid {C_COPPER_GLOW};
    border-radius: 8px;
    font-weight: 700;
    padding: 8px 16px;
}}

QPushButton#primary:hover {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 {C_COPPER_GLOW}, stop:0.5 {C_COPPER_BRIGHT}, stop:1 {C_COPPER});
    border-color: {C_COPPER_BRIGHT};
}}

/* ── Champs de saisie ───────────────────────────────────────────────────── */
QLineEdit, QTextEdit, QPlainTextEdit {{
    background: rgba(0, 0, 0, 0.3);
    color: {C_TEXT_PRIMARY};
    border: 1px solid {C_GLASS_BORDER};
    border-radius: 8px;
    padding: 8px 12px;
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 12px;
}}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
    border-color: {C_COPPER};
    background: rgba(184, 115, 51, 0.05);
}}

/* ── Navigation latérale ────────────────────────────────────────────────── */
QFrame#expert_sidebar, QFrame#status_column {{
    background: rgba(13, 13, 13, 0.85);
    border-right: 1px solid {_hex_to_rgba(C_COPPER, 0.15)};
}}

QPushButton#nav_module {{
    background: transparent;
    color: {C_TEXT_MUTED};
    border: none;
    border-radius: 8px;
    padding: 10px 14px;
    text-align: left;
    font-size: 12px;
    font-weight: 500;
}}

QPushButton#nav_module:hover {{
    background: rgba(184, 115, 51, 0.08);
    color: {C_COPPER_BRIGHT};
}}

QPushButton#nav_module:checked {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(184, 115, 51, 0.2), stop:1 rgba(184, 115, 51, 0.02));
    border-left: 3px solid {C_COPPER};
    padding-left: 11px;
    color: {C_COPPER_BRIGHT};
    font-weight: 700;
}}

/* ── Scrollbars ─────────────────────────────────────────────────────────── */
QScrollBar:vertical {{
    width: 8px;
    background: transparent;
}}

QScrollBar::handle:vertical {{
    background: rgba(184, 115, 51, 0.3);
    border-radius: 4px;
    min-height: 24px;
}}

QScrollBar::handle:vertical:hover {{
    background: rgba(184, 115, 51, 0.5);
}}

QScrollBar:horizontal {{
    height: 8px;
    background: transparent;
}}

QScrollBar::handle:horizontal {{
    background: rgba(184, 115, 51, 0.3);
    border-radius: 4px;
    min-width: 24px;
}}

/* ── ComboBox ────────────────────────────────────────────────────────────── */
QComboBox {{
    background: rgba(0, 0, 0, 0.3);
    color: {C_TEXT_PRIMARY};
    border: 1px solid {C_GLASS_BORDER};
    border-radius: 8px;
    padding: 6px 10px;
    font-size: 12px;
}}

QComboBox QAbstractItemView {{
    background: {C_BG_ALT};
    color: {C_TEXT_PRIMARY};
    selection-background-color: rgba(184, 115, 51, 0.3);
    selection-color: {C_COPPER_BRIGHT};
}}

/* ── Tooltip ────────────────────────────────────────────────────────────── */
QToolTip {{
    background: {C_BG_ALT};
    color: {C_TEXT_PRIMARY};
    border: 1px solid {C_COPPER};
    padding: 6px 8px;
    font-size: 11px;
}}

/* ── Status bar ─────────────────────────────────────────────────────────── */
QStatusBar {{
    background: {C_BG_ALT};
    color: {C_TEXT_MUTED};
    border-top: 1px solid {_hex_to_rgba(C_COPPER, 0.15)};
    font-size: 11px;
}}
""")


def glassmorphism_qss() -> str:
    """QSS glassmorphism autonome — transparence, bordures douces, border-radius."""
    from ui.qss_qt import sanitize_qt_qss

    return sanitize_qt_qss(f"""
QFrame {{
    background: {C_GLASS_BG};
    border: 1px solid {C_GLASS_BORDER};
    border-radius: 12px;
}}

QFrame:hover {{
    border-color: {_hex_to_rgba(C_COPPER, 0.4)};
}}

QWidget#glass_panel {{
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
}}

QWidget#glass_panel:hover {{
    background: rgba(255, 255, 255, 0.05);
    border-color: {C_GLASS_BORDER_COPPER};
}}
""")


def responsive_qss() -> str:
    """QSS responsive — adaptation écran.

    - Écrans larges (>=1440px) : panneaux larges, espacement généreux
    - Écrans moyens (1024-1440px) : panneaux compacts
    - Petits écrans (<1024px) : disposition compacte, tailles réduites
    """
    return f"""
/* ── Écrans larges (≥1440px) ────────────────────────────────────────────── */
QFrame#expert_sidebar, QFrame#status_column {{
    min-width: 240px;
    max-width: 320px;
}}

QFrame#center_stage {{
    min-width: 600px;
}}

/* ── Écrans moyens (1024-1440px) ────────────────────────────────────────── */
QLabel#center_module_title {{
    font-size: 18px;
}}

QFrame#expert_sidebar, QFrame#status_column {{
    min-width: 200px;
    max-width: 260px;
}}

/* ── Petits écrans (<1024px) ────────────────────────────────────────────── */
QPushButton {{
    padding: 6px 10px;
    font-size: 11px;
}}

QFrame#module_header {{
    padding: 8px 12px;
}}

QLabel#module_title {{
    font-size: 15px;
}}

QLineEdit, QTextEdit, QPlainTextEdit {{
    padding: 6px 10px;
    font-size: 11px;
}}
"""


# Init au chargement
try:
    sync_from_theme()
except Exception:
    _rebuild_card_qss()
