"""Styles partagés — cartes (sidebar, colonne état, modules). Synchronisés avec ui.themes."""
from __future__ import annotations

from typing import Any

# Tokens actifs (mis à jour via sync_from_theme)
C_BG = "#140c08"
C_PANEL = "#1f120c"
C_PANEL2 = "#2d1a10"
C_LINE = "#5a3820"
C_ACCENT = "#e87830"
C_ACCENT_DIM = "#b45309"
C_MUTED = "#c49a72"
C_INK = "#f2e2cc"
C_OK = "#c9a84a"
C_WARN = "#e8a838"
C_ERR = "#d94a28"
C_ON_ACCENT = "#1a0e06"
C_HOVER_RGBA = "rgba(232, 120, 48, 0.35)"
C_HOVER_SOFT = "rgba(232, 120, 48, 0.08)"

STATUS_COLORS = {
    "ok": C_OK,
    "warn": C_WARN,
    "err": C_ERR,
    "idle": C_MUTED,
}

CARD_QSS = ""
_tex_card: str | None = None
_tex_panel: str | None = None
_wasteland_mode = False


def _hex_to_rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


def _rebuild_card_qss() -> None:
    global CARD_QSS
    radius = "4px" if _wasteland_mode else "10px"
    hdr_radius = "6px" if _wasteland_mode else "12px"
    card_bg = (
        f"background-color: {C_PANEL2}; background-image: url({_tex_card}); "
        f"background-repeat: repeat;"
        if _tex_card
        else f"background: {C_PANEL2};"
    )
    header_bg = (
        f"background-color: {C_PANEL2}; background-image: url({_tex_card}); "
        f"background-repeat: repeat;"
        if _tex_card
        else f"background: {C_PANEL2};"
    )
    border_style = "2px inset" if _wasteland_mode else "1px solid"
    CARD_QSS = f"""
QFrame#status_card, QFrame#module_card, QFrame#nav_group {{
    {card_bg}
    border: {border_style} {C_LINE};
    border-radius: {radius};
}}
QFrame#status_card:hover, QFrame#module_card:hover, QFrame#nav_group:hover {{
    border-color: {C_HOVER_RGBA};
}}
QFrame#module_header {{
    {header_bg}
    border: {border_style} {C_LINE};
    border-radius: {hdr_radius};
}}
QLabel#card_title, QLabel#module_title {{
    color: {C_ACCENT};
    font-size: 13px;
    font-weight: 700;
    background: transparent;
}}
QLabel#card_body, QLabel#module_subtitle {{
    color: {C_MUTED};
    font-size: 10px;
    background: transparent;
    line-height: 1.35;
}}
QLabel#nav_group_title {{
    color: {C_ACCENT};
    font-size: 10px;
    font-weight: 700;
    background: transparent;
}}
QPushButton#nav_module {{
    background: transparent;
    color: {C_INK};
    border: none;
    border-radius: 8px;
    padding: 6px 8px;
    text-align: left;
    font-size: 11px;
}}
QPushButton#nav_module:hover {{
    background: {C_HOVER_SOFT};
    color: {C_ACCENT};
}}
QPushButton#nav_module:checked {{
    background: rgba(232, 120, 48, 0.14);
    border-left: 3px solid {C_ACCENT};
    color: {C_ACCENT};
    font-weight: 600;
}}
QPushButton#card_action {{
    background: transparent;
    color: {C_MUTED};
    border: 1px solid transparent;
    border-radius: 8px;
    padding: 2px 6px;
    font-size: 9px;
}}
QPushButton#card_action:hover {{
    color: {C_ACCENT};
    border-color: {C_LINE};
    background: {C_HOVER_SOFT};
}}
QPushButton#refresh_btn {{
    background: {C_PANEL2};
    color: {C_MUTED};
    border: 1px solid {C_LINE};
    border-radius: 14px;
    padding: 4px 10px;
    font-size: 10px;
}}
QPushButton#refresh_btn:hover {{
    color: {C_ACCENT};
    border-color: {C_ACCENT_DIM};
}}
QProgressBar {{
    background: {C_PANEL};
    border: none;
    border-radius: 4px;
    height: 6px;
    text-align: center;
    color: transparent;
}}
QProgressBar::chunk {{
    border-radius: 4px;
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 {C_ACCENT_DIM}, stop:1 {C_ACCENT});
}}
QTextEdit#preview_box, QLabel#friendly_result {{
    background: {C_PANEL};
    color: {C_INK};
    border: 1px solid {C_LINE};
    border-radius: 8px;
    padding: 8px;
    font-size: 11px;
}}
QLabel#tier_badge {{
    color: {C_MUTED};
    font-size: 9px;
    padding: 2px 8px;
    background: {C_PANEL};
    border: 1px solid {C_LINE};
    border-radius: 10px;
}}
"""


def sync_from_theme(t: dict[str, Any] | None = None) -> None:
    """Synchronise les tokens cartes avec le thème actif."""
    global C_BG, C_PANEL, C_PANEL2, C_LINE, C_ACCENT, C_ACCENT_DIM
    global C_MUTED, C_INK, C_OK, C_WARN, C_ERR, C_ON_ACCENT
    global C_HOVER_RGBA, C_HOVER_SOFT, STATUS_COLORS, CARD_QSS
    global _tex_card, _tex_panel, _wasteland_mode

    if t is None:
        try:
            from ui.themes import get_t

            t = get_t()
        except Exception:
            t = {}

    C_BG = t.get("bg", C_BG)
    C_PANEL = t.get("panel", C_PANEL)
    C_PANEL2 = t.get("panel2", C_PANEL2)
    C_LINE = t.get("line", C_LINE)
    C_ACCENT = t.get("accent", C_ACCENT)
    C_ACCENT_DIM = t.get("accent2", t.get("dim", C_ACCENT_DIM))
    C_MUTED = t.get("muted", C_MUTED)
    C_INK = t.get("ink", C_INK)
    C_OK = t.get("green", C_OK)
    C_WARN = t.get("gold", C_WARN)
    C_ERR = t.get("red", C_ERR)
    C_ON_ACCENT = t.get("on_accent", C_ON_ACCENT)
    C_HOVER_RGBA = _hex_to_rgba(C_ACCENT, 0.35)
    C_HOVER_SOFT = _hex_to_rgba(C_ACCENT, 0.08)
    STATUS_COLORS = {"ok": C_OK, "warn": C_WARN, "err": C_ERR, "idle": C_MUTED}

    _wasteland_mode = bool(t.get("wasteland") or t.get("leather"))
    _tex_card = _tex_panel = None
    if _wasteland_mode:
        try:
            from ui.widgets.wasteland_textures import ensure_textures

            paths = ensure_textures(t)
            _tex_card = paths.get("card")
            _tex_panel = paths.get("panel")
        except Exception:
            pass
    _rebuild_card_qss()


def shell_qss(panel: str, line: str, *, border_side: str = "left") -> str:
    """QSS de coque (sidebar ou colonne état)."""
    border = f"border-{border_side}:2px inset {line};" if _wasteland_mode else f"border-{border_side}:1px solid {line};"
    if _tex_panel:
        bg = (
            f"background-color: {panel}; background-image: url({_tex_panel}); "
            f"background-repeat: repeat;"
        )
    else:
        bg = f"background:{panel};"
    hell_rule = ""
    if _wasteland_mode and _tex_card:
        try:
            from ui.widgets.wasteland_textures import ensure_textures

            hell = ensure_textures().get("hell")
            if hell:
                hell_rule = f"""
QFrame#status_column::before, QFrame#expert_sidebar::before {{ }}
QPushButton#primary {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 {C_ACCENT}, stop:1 {C_ERR});
    border: 2px inset {C_LINE};
}}
"""
        except Exception:
            pass
    return (
        CARD_QSS
        + f"\nQFrame#status_column, QFrame#expert_sidebar {{ {bg} {border} }}"
        + hell_rule
    )


def status_dot_style(level: str) -> str:
    color = STATUS_COLORS.get(level, C_WARN)
    return f"color:{color}; font-size:10px;"


# Init au chargement
try:
    sync_from_theme()
except Exception:
    _rebuild_card_qss()
