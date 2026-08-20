"""Styles partagés — cartes (sidebar, colonne état, modules).

Source unique des valeurs : ``ui.theme.THEME`` (aucun hex en dur ici).
Synchronisé avec ``ui.themes`` via ``sync_from_theme()``.
"""
from __future__ import annotations

from typing import Any

from ui.theme import THEME, sync as sync_theme_tokens

# Tokens actifs — dérivés de THEME (mis à jour via sync_from_theme)
C_BG = THEME["bg"]
C_PANEL = THEME["bg_alt"]
C_PANEL2 = THEME["surface"]
C_LINE = THEME["border"]
C_ACCENT = THEME["accent"]
C_ACCENT_DIM = THEME["accent_dim"]
C_ACCENT2 = THEME["accent_hover"]
C_MUTED = THEME["fg_muted"]
C_INK = THEME["fg"]
C_OK = THEME["success"]
C_WARN = THEME["warning"]
C_ERR = THEME["danger"]
C_ON_ACCENT = THEME["on_accent"]
C_HOVER_RGBA = THEME["hover_rgba"]
C_HOVER_SOFT = THEME["hover_soft"]

STATUS_COLORS = {
    "ok": C_OK,
    "warn": C_WARN,
    "err": C_ERR,
    "idle": C_MUTED,
}

CARD_QSS = ""
_tex_master: str | None = None
_wasteland_mode = False

# Pile de surfaces Wasteland — texture unique sur #gaia_canvas, reste en verre
WASTELAND_LAYERS: dict[str, tuple[str, float]] = {
    "canvas": ("bg", 0.76),       # texture + teinte (racine uniquement)
    "shell": ("panel", 0.58),     # colonnes latérales
    "bar": ("panel", 0.64),       # barres novice (header, input, média)
    "card": ("panel2", 0.78),     # cartes modules / état
    "header": ("panel2", 0.82),   # en-têtes module
    "input": ("panel2", 0.86),    # champs, zones résultat
    "bubble": ("panel2", 0.80),   # bulles chat
}


def _surface_qss(tint: str, path: str | None, *, glass: bool = False) -> str:
    if not path:
        return f"background: {tint};"
    return (
        f"background-color: {tint}; "
        f"background-image: url({path}); "
        f"background-repeat: repeat; "
        f"background-attachment: fixed;"
    )


def wasteland_active() -> bool:
    return _wasteland_mode


def glass_layer(layer: str, *, color: str | None = None) -> str:
    """Fond verre homogène (sans texture) — laisse voir le canvas parent."""
    if color is not None:
        key_alpha = WASTELAND_LAYERS.get(layer, ("panel2", 0.78))
        return _glass_rgba(color, key_alpha[1])
    key, alpha = WASTELAND_LAYERS.get(layer, ("panel2", 0.78))
    hex_map = {
        "bg": C_BG,
        "panel": C_PANEL,
        "panel2": C_PANEL2,
    }
    return _glass_rgba(hex_map.get(key, C_PANEL2), alpha)


def canvas_background_qss(t: dict[str, Any] | None = None) -> str:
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


def _glass_rgba(hex_color: str, alpha: float = 0.72) -> str:
    return _hex_to_rgba(hex_color, alpha)


def _hex_to_rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


def _rebuild_card_qss() -> None:
    global CARD_QSS
    radius = THEME["radius"]
    hdr_radius = THEME["radius_lg"]
    if _wasteland_mode and _tex_master:
        card_bg = f"background: {glass_layer('card')};"
        header_bg = f"background: {glass_layer('header')};"
        border_outer = f"1px solid {_hex_to_rgba(C_ACCENT, 0.22)}"
        border_inner = f"1px solid {_hex_to_rgba(C_LINE, 0.9)}"
        card_border = f"border: {border_inner}; border-top: {border_outer};"
        hover_glow = f"border-color: {_hex_to_rgba(C_ACCENT, 0.55)};"
    else:
        card_bg = _surface_qss(C_PANEL2, _tex_master)
        header_bg = _surface_qss(C_PANEL2, _tex_master)
        card_border = f"border: 1px solid {C_LINE};"
        hover_glow = f"border-color: {C_HOVER_RGBA};"
    CARD_QSS = f"""
QFrame#status_card, QFrame#module_card, QFrame#nav_group {{
    {card_bg}
    {card_border}
    border-radius: {radius};
}}
QFrame#status_card:hover, QFrame#module_card:hover, QFrame#nav_group:hover {{
    {hover_glow}
}}
QLabel#card_title {{
    color: {C_ACCENT};
    font-size: 13px;
    font-weight: 700;
    background: transparent;
    letter-spacing: 0.03em;
}}
QLabel#card_body {{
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
    border-radius: 9px;
    padding: 8px 10px 8px 12px;
    text-align: left;
    font-size: 12px;
    font-weight: 500;
}}
QPushButton#nav_module:hover {{
    background: {C_HOVER_SOFT};
    color: {C_ACCENT2};
}}
QPushButton#nav_module:checked {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 {_hex_to_rgba(C_ACCENT, 0.28)}, stop:1 {_hex_to_rgba(C_ACCENT, 0.05)});
    border-left: 3px solid {C_ACCENT2};
    padding-left: 9px;
    color: {C_ACCENT2};
    font-weight: 700;
}}
QPushButton#nav_quick {{
    background: {glass_layer("card") if _wasteland_mode else C_PANEL2};
    color: {C_INK};
    border: 1px solid {_hex_to_rgba(C_ACCENT, 0.14) if _wasteland_mode else C_LINE};
    border-radius: 10px;
    padding: 8px 4px;
    font-size: 10px;
    font-weight: 600;
    min-width: 58px;
    max-width: 64px;
}}
QPushButton#nav_quick:hover {{
    border-color: {_hex_to_rgba(C_ACCENT, 0.45)};
    color: {C_ACCENT2};
}}
QPushButton#nav_quick:checked {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 {_hex_to_rgba(C_ACCENT, 0.35)}, stop:1 {_hex_to_rgba(C_ACCENT, 0.08)});
    border-color: {C_ACCENT};
    color: {C_ACCENT2};
}}
QFrame#nav_group_rail {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 transparent, stop:0.2 {C_ACCENT_DIM}, stop:0.8 {C_ACCENT}, stop:1 transparent);
    border: none;
    border-radius: 2px;
    margin: 6px 0;
}}
QLabel#nav_group_count {{
    color: {C_MUTED};
    font-size: 9px;
    padding: 1px 6px;
    background: {_hex_to_rgba(C_PANEL2, 0.9) if not _wasteland_mode else glass_layer("card")};
    border-radius: 8px;
}}
QPushButton#nav_chevron {{
    color: {C_MUTED};
    font-size: 10px;
    border: none;
    background: transparent;
}}
QLineEdit#nav_search {{
    background: {glass_layer("input") if _wasteland_mode else C_PANEL};
    color: {C_INK};
    border: 1px solid {_hex_to_rgba(C_LINE, 0.85)};
    border-radius: 10px;
    padding: 7px 12px;
    font-size: 11px;
}}
QLineEdit#nav_search:focus {{
    border-color: {C_ACCENT};
}}
QFrame#sidebar_brand {{
    background: {glass_layer("header") if _wasteland_mode else "transparent"};
}}
QFrame#sidebar_quick_zone, QFrame#sidebar_controls, QFrame#sidebar_footer {{
    background: transparent;
}}
QLabel#brand_tagline {{
    color: {C_MUTED};
    font-size: 10px;
    background: transparent;
}}
QLabel#ctrl_label {{
    color: {C_MUTED};
    font-size: 9px;
    font-weight: 600;
    min-width: 36px;
}}
QFrame#center_stage {{
    background: transparent;
}}
QFrame#center_topbar {{
    background: {glass_layer("header") if _wasteland_mode else "transparent"};
}}
QLabel#center_crumb {{
    color: {C_MUTED};
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 0.06em;
    background: transparent;
}}
QLabel#center_module_title {{
    color: {C_ACCENT2};
    font-size: 20px;
    font-weight: 800;
    letter-spacing: 0.02em;
    background: transparent;
}}
QLabel#center_module_hint {{
    color: {C_MUTED};
    font-size: 11px;
    background: transparent;
    max-width: 280px;
}}
QFrame#center_accent_line {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 transparent, stop:0.1 {C_ACCENT_DIM},
        stop:0.5 {C_ACCENT}, stop:0.9 {C_ACCENT_DIM}, stop:1 transparent);
    border: none;
    max-height: 2px;
}}
QFrame#module_shell {{
    background: {glass_layer("card") if _wasteland_mode else C_PANEL2};
    border: 1px solid {_hex_to_rgba(C_LINE, 0.7) if _wasteland_mode else C_LINE};
    border-top: 1px solid {_hex_to_rgba(C_ACCENT, 0.22) if _wasteland_mode else C_LINE};
    border-bottom: 1px solid {_hex_to_rgba(C_LINE, 0.9) if _wasteland_mode else C_LINE};
    border-radius: 14px;
    margin: 0;
}}
QFrame#module_header {{
    background: {glass_layer("header") if _wasteland_mode else C_PANEL};
    border: none;
    border-bottom: 1px solid {_hex_to_rgba(C_LINE, 0.6)};
    border-radius: 14px 14px 0 0;
}}
QLabel#module_title {{
    color: {C_ACCENT2};
    font-size: 17px;
    font-weight: 800;
}}
QLabel#module_subtitle {{
    color: {C_MUTED};
    font-size: 11px;
    line-height: 1.4;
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
        stop:0 {C_ACCENT_DIM}, stop:0.5 {C_ACCENT}, stop:1 {C_ACCENT2});
}}
QTextEdit#preview_box, QLabel#friendly_result {{
    background: {glass_layer("input") if _wasteland_mode else C_PANEL};
    color: {C_INK};
    border: 1px solid {_hex_to_rgba(C_LINE, 0.7) if _wasteland_mode else C_LINE};
    border-top: 1px solid {_hex_to_rgba(C_ACCENT, 0.18) if _wasteland_mode else C_LINE};
    border-bottom: 1px solid {_hex_to_rgba(C_LINE, 0.95) if _wasteland_mode else C_LINE};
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
QLabel#brand_title {{
    color: {C_ACCENT2};
    font-size: 28px;
    font-weight: 800;
    letter-spacing: 2px;
    background: transparent;
}}
QLabel#brand_sub {{
    color: {C_ACCENT};
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.06em;
    background: transparent;
}}
QLabel#section_title {{
    color: {C_ACCENT};
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.08em;
    background: transparent;
}}
QFrame#accent_sep {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 transparent, stop:0.15 {C_ACCENT_DIM},
        stop:0.5 {C_ACCENT}, stop:0.85 {C_ACCENT_DIM}, stop:1 transparent);
    max-height: 1px;
    min-height: 1px;
    border: none;
}}
QPushButton#theme_btn {{
    background: {glass_layer("card") if _wasteland_mode else C_PANEL2};
    color: {C_INK};
    border: 1px solid {_hex_to_rgba(C_ACCENT, 0.2) if _wasteland_mode else C_LINE};
    border-radius: 8px;
    padding: 5px 10px;
    font-size: 10px;
    text-align: left;
}}
QPushButton#theme_btn:hover {{
    color: {C_ACCENT2};
    border-color: {_hex_to_rgba(C_ACCENT, 0.45) if _wasteland_mode else C_ACCENT};
    background: {_hex_to_rgba(C_ACCENT, 0.1) if _wasteland_mode else C_PANEL};
}}
QLabel#chip_badge {{
    color: {C_MUTED};
    font-size: 9px;
    padding: 3px 10px;
    background: {glass_layer("card") if _wasteland_mode else C_PANEL2};
    border: 1px solid {_hex_to_rgba(C_ACCENT, 0.16) if _wasteland_mode else C_LINE};
    border-radius: 10px;
}}
QPushButton#secondary {{
    background: {C_PANEL2};
    color: {C_MUTED};
    border: 1px solid {_hex_to_rgba(C_LINE, 0.9) if _wasteland_mode else C_LINE};
    border-radius: 6px;
    padding: 4px 8px;
    font-size: 11px;
}}
QPushButton#secondary:hover {{
    color: {C_ACCENT};
    border-color: {_hex_to_rgba(C_ACCENT, 0.45) if _wasteland_mode else C_ACCENT};
}}
QLabel#center_agent_badge {{
    border-radius: 8px;
    padding: 2px 8px;
    font-size: 10px;
    font-weight: 600;
}}
QFrame#live_card {{
    background: {glass_layer("card") if _wasteland_mode else C_PANEL2};
    border: 1px solid {_hex_to_rgba(C_LINE, 0.7) if _wasteland_mode else C_LINE};
    border-top: 1px solid {_hex_to_rgba(C_ACCENT, 0.18) if _wasteland_mode else C_LINE};
    border-bottom: 1px solid {_hex_to_rgba(C_LINE, 0.9) if _wasteland_mode else C_LINE};
    border-radius: 8px;
}}
QListWidget#live_feed {{
    background: transparent;
    border: none;
}}
QLabel#studio3d_preview {{
    color: {C_MUTED};
    background: {glass_layer("input") if _wasteland_mode else C_PANEL};
    border: 1px solid {_hex_to_rgba(C_LINE, 0.7) if _wasteland_mode else C_LINE};
    border-top: 1px solid {_hex_to_rgba(C_ACCENT, 0.18) if _wasteland_mode else C_LINE};
    border-bottom: 1px solid {_hex_to_rgba(C_LINE, 0.95) if _wasteland_mode else C_LINE};
    border-radius: 8px;
    padding: 8px;
}}
QFrame#mode_switch {{
    background: {glass_layer("bar") if _wasteland_mode else C_PANEL2};
    border: 1px solid {_hex_to_rgba(C_ACCENT, 0.22) if _wasteland_mode else C_LINE};
    border-radius: 19px;
}}
QFrame#mode_switch_pill {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
        stop:0 {C_ACCENT2}, stop:0.45 {C_ACCENT}, stop:1 {C_ERR});
    border-radius: 15px;
    border: 1px solid {_hex_to_rgba(C_ACCENT2, 0.55)};
}}
"""


def sync_from_theme(t: dict[str, Any] | None = None) -> None:
    """Synchronise les tokens cartes avec le thème actif (via THEME)."""
    global C_BG, C_PANEL, C_PANEL2, C_LINE, C_ACCENT, C_ACCENT_DIM
    global C_MUTED, C_INK, C_OK, C_WARN, C_ERR, C_ON_ACCENT, C_ACCENT2
    global C_HOVER_RGBA, C_HOVER_SOFT, STATUS_COLORS, CARD_QSS
    global _tex_master, _wasteland_mode

    if t is None:
        try:
            from ui.themes import get_t

            t = get_t()
        except Exception:
            t = {}

    # Source canonique : THEME (rafraîchi depuis le thème actif)
    sync_theme_tokens(t)

    C_BG = THEME["bg"]
    C_PANEL = THEME["bg_alt"]
    C_PANEL2 = THEME["surface"]
    C_LINE = THEME["border"]
    C_ACCENT = THEME["accent"]
    C_ACCENT2 = THEME["accent_hover"]
    C_ACCENT_DIM = THEME["accent_dim"]
    C_MUTED = THEME["fg_muted"]
    C_INK = THEME["fg"]
    C_OK = THEME["success"]
    C_WARN = THEME["warning"]
    C_ERR = THEME["danger"]
    C_ON_ACCENT = THEME["on_accent"]
    C_HOVER_RGBA = THEME["hover_rgba"]
    C_HOVER_SOFT = THEME["hover_soft"]
    STATUS_COLORS = {"ok": C_OK, "warn": C_WARN, "err": C_ERR, "idle": C_MUTED}

    _wasteland_mode = bool(t.get("wasteland") or t.get("leather"))
    _tex_master = None
    if _wasteland_mode:
        try:
            from ui.widgets.wasteland_textures import ensure_textures

            paths = ensure_textures(t)
            _tex_master = paths.get("master")
        except Exception:
            pass
    _rebuild_card_qss()


def center_stage_qss(panel: str, line: str) -> str:
    """QSS zone centrale (topbar + modules)."""
    sync_from_theme()
    return CARD_QSS + "\nQFrame#center_stage { background: transparent; }"


def shell_qss(panel: str, line: str, *, border_side: str = "left") -> str:
    """QSS de coque (sidebar ou colonne état) — verre sur canvas unique."""
    if _wasteland_mode:
        bg = f"background: {glass_layer('shell', color=panel)};"
        border = f"border-{border_side}: 1px solid {_hex_to_rgba(C_ACCENT, 0.18)};"
    else:
        bg = f"background: {panel};"
        border = f"border-{border_side}:1px solid {line};"
    polish = ""
    if _wasteland_mode:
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
    return CARD_QSS + f"\nQFrame#status_column, QFrame#expert_sidebar {{ {bg} {border} }}" + polish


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
        bg = _glass_rgba(C_PANEL2, WASTELAND_LAYERS["card"][1]) if _wasteland_mode else C_PANEL2
        border = _hex_to_rgba(C_ACCENT, 0.16) if _wasteland_mode else C_LINE
    return (
        f"color:{color}; font-size:9px; padding:3px 10px; "
        f"background:{bg}; border:1px solid {border}; border-radius:10px;"
    )


# Init au chargement
try:
    sync_from_theme()
except Exception:
    _rebuild_card_qss()
