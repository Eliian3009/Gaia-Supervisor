#!/usr/bin/env python3
"""Gaia-OS Tablette — Interface tactile pour calendrier, météo, nouvelles.

Lancé automatiquement par le service systemd gaia-tablette.
Configure GAIA_TABLET_MODE=1 pour l'interface tactile.
"""
import os
import sys

# Mode tablette
os.environ["GAIA_TABLET_MODE"] = "1"

# Ajouter le répertoire au path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Lancer Gaia-Opal en mode tablette
if __name__ == "__main__":
    try:
        from gaia_opal import main
        main()
    except ImportError:
        print("Erreur: gaia_opal.py introuvable")
        sys.exit(1)
