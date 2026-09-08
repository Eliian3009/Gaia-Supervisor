"""Bootstrap Gaia-Opal — injecte core/ et modules/ dans sys.path.

Ce fichier est le premier import de gaia_opal.py.
Il prépare l'environnement pour que les imports suivants fonctionnent.
"""
import sys
import os
from pathlib import Path

# Répertoire racine du projet
HERE = Path(__file__).resolve().parent

# Injecter core/ et modules/ dans sys.path
for subdir in ("core", "modules"):
    path = str(HERE / subdir)
    if path not in sys.path:
        sys.path.insert(0, path)

# Importer le bootstrap principal depuis core/
try:
    from core import bootstrap
except ImportError:
    # Fallback : core/bootstrap.py n'existe pas encore
    pass
