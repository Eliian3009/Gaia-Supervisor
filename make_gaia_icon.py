"""Genere une icone Gaia (theme brun/amber) dans D:\\Gaia\\assets\\gaia.ico.
Utilise PIL (present dans le venv). Simple, offline, non-destructif.
"""
import os
from pathlib import Path
try:
    from PIL import Image, ImageDraw
except Exception as e:
    print("PIL indisponible:", e); raise SystemExit(1)

# Sortie derivee de GAIA_BASE (NORME : aucun chemin en dur)
OUT = str(Path(os.environ.get("GAIA_BASE")
               or (Path(os.environ.get("SystemDrive", "C:")) / "Gaia")) / "assets" / "gaia.ico")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

# palette chaude (coherente theme Gaia)
BG = (26, 14, 12)        # #1a0e0c
PANEL = (34, 21, 18)     # #221512
AMBER = (207, 154, 106)  # #cf9a6a accent
CREAM = (227, 213, 198)  # #e3d5c6

def make(size):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # fond rond brun
    m = int(size * 0.08)
    d.ellipse([m, m, size - m, size - m], fill=PANEL)
    d.ellipse([m, m, size - m, size - m], outline=AMBER, width=max(1, int(size * 0.04)))
    # "G" stylise : un arc amber
    cx, cy = size // 2, size // 2
    r = int(size * 0.26)
    w = max(2, int(size * 0.11))
    d.arc([cx - r, cy - r, cx + r, cy + r], start=35, end=320, fill=AMBER, width=w)
    # point central cream
    pr = max(2, int(size * 0.07))
    d.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], fill=CREAM)
    return img

sizes = [16, 24, 32, 48, 64, 128, 256]
imgs = [make(s) for s in sizes]
imgs[0].save(OUT, sizes=[(s, s) for s in sizes], append_images=imgs[1:])
print("icone ecrite:", OUT, os.path.getsize(OUT), "octets")
