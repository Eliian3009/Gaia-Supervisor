"""ui/card_qss.py — QSS des cartes (sidebar, colonne état, modules).

Intègre le thème cuivre/noir avec glassmorphism depuis copper-console.css.
"""
from __future__ import annotations

from ui.color_constants import (
    C_BG, C_PANEL, C_PANEL2, C_LINE, C_ACCENT, C_ACCENT_DIM, C_ACCENT2,
    C_MUTED, C_INK, C_OK, C_WARN, C_ERR, C_ON_ACCENT, C_HOVER_RGBA, C_HOVER_SOFT,
    C_COPPER, C_COPPER_BRIGHT, C_COPPER_DARK, C_COPPER_GLOW, C_COPPER_MID,
    C_BG_DARK, C_BG_ALT, C_BG_SURFACE,
    C_GLASS_BG, C_GLASS_BORDER, C_GLASS_BORDER_COPPER,
    C_TEXT_PRIMARY, C_TEXT_MUTED, C_TEXT_DIM,
)
from ui.wasteland_config import WASTELAND_LAYERS
from ui.theme import THEME

_wasteland_mode = False
_tex_master: str | None = None


def _hex_to_rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


def _glass_rgba(hex_color: str, alpha: float = 0.72) -> str:
    return _hex_to_rgba(hex_color, alpha)


def _surface_qss(tint: str, path: str | None, *, glass: bool = False) -> str:
    if not path:
        return f"background: {tint};"
    return (
        f"background-color: {tint}; "
        f"background-image: url({path}); "
        f"background-repeat: repeat; "
        f"background-attachment: fixed;"
    )


def glass_layer(layer: str, *, color: str | None = None) -> str:
    """Fond verre homogène (sans texture) — laisse voir le canvas parent."""
    if color is not None:
        key_alpha = WASTELAND_LAYERS.get(layer, ("panel2", 0.78))
        return _glass_rgba(color, key_alpha[1])
    key, alpha = WASTELAND_LAYERS.get(layer, ("panel2", 0.78))
    hex_map = {"bg": C_BG, "panel": C_PANEL, "panel2": C_PANEL2}
    return _glass_rgba(hex_map.get(key, C_PANEL2), alpha)


def wasteland_active() -> bool:
    return _wasteland_mode


def _rebuild_card_qss() -> str:
    global _tex_master
    radius = THEME["radius"]
    _tex_master = None
    try:
        from ui.widgets.wasteland_textures import ensure_textures
        from ui.themes import get_t
        t = get_t()
        if t.get("wasteland") or t.get("leather"):
            _tex_master = ensure_textures(t).get("master")
    except Exception:
        pass

    if _wasteland_mode and _tex_master:
        card_bg = f"background: {glass_layer('card')};"
        border_outer = f"1px solid {_hex_to_rgba(C_ACCENT, 0.22)}"
        border_inner = f"1px solid {_hex_to_rgba(C_LINE, 0.9)}"
        card_border = f"border: {border_inner}; border-top: {border_outer};"
        hover_glow = f"border-color: {_hex_to_rgba(C_ACCENT, 0.55)};"
    else:
        card_bg = _surface_qss(C_PANEL2, _tex_master)
        card_border = f"border: 1px solid {C_LINE};"
        hover_glow = f"border-color: {C_HOVER_RGBA};"

    # ── Glassmorphism QSS — cuivre/noir ──────────────────────────────────────
    return f"""
QFrame#status_card, QFrame#module_card, QFrame#nav_group {{
    {card_bg}
    {card_border}
    border-radius: {radius};
}}
QFrame#status_card:hover, QFrame#module_card:hover, QFrame#nav_group:hover {{
    {hover_glow}
}}
QLabel#card_title {{ color: {C_ACCENT}; font-size: 13px; font-weight: 700; background: transparent; letter-spacing: 0.03em; }}
QLabel#card_body {{ color: {C_MUTED}; font-size: 10px; background: transparent; line-height: 1.35; }}
QLabel#nav_group_title {{ color: {C_ACCENT}; font-size: 10px; font-weight: 700; background: transparent; }}
QPushButton#nav_module {{ background: transparent; color: {C_INK}; border: none; border-radius: 9px; padding: 8px 10px 8px 12px; text-align: left; font-size: 12px; font-weight: 500; }}
QPushButton#nav_module:hover {{ background: {C_HOVER_SOFT}; color: {C_ACCENT2}; }}
QPushButton#nav_module:checked {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {_hex_to_rgba(C_ACCENT, 0.28)}, stop:1 {_hex_to_rgba(C_ACCENT, 0.05)}); border-left: 3px solid {C_ACCENT2}; padding-left: 9px; color: {C_ACCENT2}; font-weight: 700; }}
QFrame#nav_group_rail {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 transparent, stop:0.2 {C_ACCENT_DIM}, stop:0.8 {C_ACCENT}, stop:1 transparent); border: none; border-radius: 2px; margin: 6px 0; }}
QLabel#nav_group_count {{ color: {C_MUTED}; font-size: 9px; padding: 1px 6px; background: {_hex_to_rgba(C_PANEL2, 0.9) if not _wasteland_mode else glass_layer("card")}; border-radius: 8px; }}
QPushButton#nav_chevron {{ color: {C_MUTED}; font-size: 10px; border: none; background: transparent; }}
QLineEdit#nav_search {{ background: {glass_layer("input") if _wasteland_mode else C_PANEL}; color: {C_INK}; border: 1px solid {_hex_to_rgba(C_LINE, 0.85)}; border-radius: 10px; padding: 7px 12px; font-size: 11px; }}
QLineEdit#nav_search:focus {{ border-color: {C_ACCENT}; }}
QFrame#sidebar_brand {{ background: {glass_layer("header") if _wasteland_mode else "transparent"}; }}
QFrame#sidebar_quick_zone, QFrame#sidebar_controls, QFrame#sidebar_footer {{ background: transparent; }}
QLabel#brand_tagline {{ color: {C_MUTED}; font-size: 10px; background: transparent; }}
QLabel#ctrl_label {{ color: {C_MUTED}; font-size: 9px; font-weight: 600; min-width: 36px; }}
QFrame#center_stage {{ background: transparent; }}
QFrame#center_topbar {{ background: {glass_layer("header") if _wasteland_mode else "transparent"}; }}
QLabel#center_crumb {{ color: {C_MUTED}; font-size: 10px; font-weight: 600; letter-spacing: 0.06em; background: transparent; }}
QLabel#center_module_title {{ color: {C_ACCENT2}; font-size: 20px; font-weight: 800; letter-spacing: 0.02em; background: transparent; }}
QLabel#center_module_hint {{ color: {C_MUTED}; font-size: 11px; background: transparent; max-width: 280px; }}
QFrame#center_accent_line {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 transparent, stop:0.1 {C_ACCENT_DIM}, stop:0.5 {C_ACCENT}, stop:0.9 {C_ACCENT_DIM}, stop:1 transparent); border: none; max-height: 2px; }}
QFrame#module_shell {{ background: {glass_layer("card") if _wasteland_mode else C_PANEL2}; border: 1px solid {_hex_to_rgba(C_ACCENT, 0.12) if _wasteland_mode else C_LINE}; border-radius: 14px; margin: 0; }}
QFrame#module_header {{ background: {glass_layer("header") if _wasteland_mode else C_PANEL}; border: none; border-bottom: 1px solid {_hex_to_rgba(C_LINE, 0.6)}; border-radius: 14px 14px 0 0; }}
QLabel#module_title {{ color: {C_ACCENT2}; font-size: 17px; font-weight: 800; }}
QLabel#module_subtitle {{ color: {C_MUTED}; font-size: 11px; line-height: 1.4; }}
QPushButton#card_action {{ background: transparent; color: {C_MUTED}; border: 1px solid transparent; border-radius: 8px; padding: 2px 6px; font-size: 9px; }}
QPushButton#card_action:hover {{ color: {C_ACCENT}; border-color: {C_LINE}; background: {C_HOVER_SOFT}; }}
QPushButton#refresh_btn {{ background: {C_PANEL2}; color: {C_MUTED}; border: 1px solid {C_LINE}; border-radius: 14px; padding: 4px 10px; font-size: 10px; }}
QPushButton#refresh_btn:hover {{ color: {C_ACCENT}; border-color: {C_ACCENT_DIM}; }}
"""


def sync_from_theme(t: dict | None = None) -> None:
    """Synchronise les tokens cartes avec le thème actif."""
    global _wasteland_mode
    from ui.color_constants import (
        C_BG, C_PANEL, C_PANEL2, C_LINE, C_ACCENT, C_ACCENT_DIM, C_ACCENT2,
        C_MUTED, C_INK, C_OK, C_WARN, C_ERR, C_ON_ACCENT, C_HOVER_RGBA, C_HOVER_SOFT,
    )
    from ui.theme import THEME, sync as sync_theme_tokens

    if t is None:
        try:
            from ui.themes import get_t
            t = get_t()
        except Exception:
            t = {}

    sync_theme_tokens(t)

    # Mise à jour des constantes globales
    import ui.color_constants as cc
    cc.C_BG = THEME["bg"]
    cc.C_PANEL = THEME["bg_alt"]
    cc.C_PANEL2 = THEME["surface"]
    cc.C_LINE = THEME["border"]
    cc.C_ACCENT = THEME["accent"]
    cc.C_ACCENT2 = THEME["accent_hover"]
    cc.C_ACCENT_DIM = THEME["accent_dim"]
    cc.C_MUTED = THEME["fg_muted"]
    cc.C_INK = THEME["fg"]
    cc.C_OK = THEME["success"]
    cc.C_WARN = THEME["warning"]
    cc.C_ERR = THEME["danger"]
    cc.C_ON_ACCENT = THEME["on_accent"]
    cc.C_HOVER_RGBA = THEME["hover_rgba"]
    cc.C_HOVER_SOFT = THEME["hover_soft"]
    cc.STATUS_COLORS = {"ok": cc.C_OK, "warn": cc.C_WARN, "err": cc.C_ERR, "idle": cc.C_MUTED}

    _wasteland_mode = bool(t.get("wasteland") or t.get("leather"))
    _rebuild_card_qss()


# Init au chargement
try:
    sync_from_theme()
except Exception:
    _rebuild_card_qss()
