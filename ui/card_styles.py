"""Styles partagés — cartes (sidebar, colonne état, modules).

Source unique des valeurs : ``ui.theme.THEME`` (aucun hex en dur ici).
Synchronisé avec ``ui.themes`` via ``sync_from_theme()``.
"""
from __future__ import annotations

from ui.card_qss import sync_from_theme, glass_layer, wasteland_active, _rebuild_card_qss
from ui.color_constants import (
    C_BG, C_PANEL, C_PANEL2, C_LINE, C_ACCENT, C_ACCENT_DIM, C_ACCENT2,
    C_MUTED, C_INK, C_OK, C_WARN, C_ERR, C_ON_ACCENT, C_HOVER_RGBA, C_HOVER_SOFT,
    STATUS_COLORS,
)
from ui.wasteland_config import WASTELAND_LAYERS

# Réexport pour compatibilité
__all__ = [
    "C_BG", "C_PANEL", "C_PANEL2", "C_LINE", "C_ACCENT", "C_ACCENT_DIM",
    "C_ACCENT2", "C_MUTED", "C_INK", "C_OK", "C_WARN", "C_ERR", "C_ON_ACCENT",
    "C_HOVER_RGBA", "C_HOVER_SOFT", "STATUS_COLORS", "WASTELAND_LAYERS",
    "sync_from_theme", "glass_layer", "wasteland_active",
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
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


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


# Init au chargement
try:
    sync_from_theme()
except Exception:
    _rebuild_card_qss()
