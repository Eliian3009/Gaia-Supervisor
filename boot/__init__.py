"""
boot/ — Modules noyau Gaia-OS (kernel space).
Chargés au démarrage, enregistrés dans le vocabulaire.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for d in [str(ROOT), str(ROOT / "modules"), str(ROOT / "core")]:
    if d not in sys.path:
        sys.path.insert(0, d)
