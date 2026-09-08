"""ui/themes.py — Source UNIQUE des thèmes Gaia-Opal.

Thèmes commutable à chaud. Défaut : **Orange Rouille** (Wasteland).
Norme : aucun autre fichier ne redéfinit THEMES ; tout importe depuis ici.
"""
from ui.theme_definitions import THEMES, THEME_NAMES, THEME_DEFAULT
from ui.theme_engine import get_t, set_theme, apply_theme_opal

# Réexport pour compatibilité
__all__ = ["THEMES", "THEME_NAMES", "THEME_DEFAULT", "get_t", "set_theme", "apply_theme_opal"]
