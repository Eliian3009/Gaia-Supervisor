#!/usr/bin/env python3
"""DÉPRÉCIÉ v1.1 — utiliser gaia_opal.py / Lancer-GaiaOpal.bat.

Le code historique est archivé dans legacy/archived/gaia_app.py
"""
from __future__ import annotations

import sys
import warnings

warnings.warn(
    "gaia_app.py supprimé en v1.1 — utilisez Lancer-GaiaOpal.bat ou python gaia_opal.py",
    DeprecationWarning,
    stacklevel=2,
)
print("Gaia-Opal v1.1 : gaia_app.py n'est plus supporté.")
print("→ Lancer-GaiaOpal.bat  ou  python gaia_opal.py")
sys.exit(2)
