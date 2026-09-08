"""ui/color_constants.py — Constantes de couleur dérivées du thème."""
from __future__ import annotations

from ui.theme import THEME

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
