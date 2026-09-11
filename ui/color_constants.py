"""ui/color_constants.py — Constantes de couleur dérivées du thème.

Source de vérité : ui.theme.THEME (synchronisé via sync_from_theme).
Les valeurs ci-dessous sont les défauts (thème cuivre/noir « Copper Console »).
"""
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

# ── Cuivre / Noir — palette dédiée (verre + glassmorphism) ──────────────────
# Ces constantes sont stables même quand THEME change (usage copper-console).
C_COPPER = "#B87333"          # accent cuivre principal
C_COPPER_BRIGHT = "#CD853F"   # cuivre clair (hover, highlights)
C_COPPER_DARK = "#8B4513"     # cuivre sombre (bordures, ombres)
C_COPPER_GLOW = "#d97736"     # lueur cuivre (LED, indicateurs)
C_COPPER_MID = "#a6582a"      # cuivre moyen (gradients)
C_BG_DARK = "#0d0d0d"         # fond principal noir
C_BG_ALT = "#1a1a1a"          # fond alternatif (panneaux)
C_BG_SURFACE = "#241e1a"      # surface cartes
C_GLASS_BG = "rgba(255,255,255,13)"       # fond verre semi-transparent (alpha Qt 0–255)
C_GLASS_BORDER = "rgba(255,255,255,26)"    # bordure verre
C_GLASS_BORDER_COPPER = "rgba(184,115,51,64)"  # bordure verre cuivre
C_TEXT_PRIMARY = "#f5f5f5"    # texte principal blanc cassé
C_TEXT_MUTED = "#a0a0a0"      # texte muté gris
C_TEXT_DIM = "#73655d"        # texte très dim

STATUS_COLORS = {
    "ok": C_OK,
    "warn": C_WARN,
    "err": C_ERR,
    "idle": C_MUTED,
}

# Compat import `from ui.color_constants import CARD_QSS`.
# La valeur live est reconstruite via ui.card_qss._rebuild_card_qss().
CARD_QSS = ""
