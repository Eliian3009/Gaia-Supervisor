"""ui/wasteland_config.py — Configuration des textures Wasteland."""
from __future__ import annotations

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
