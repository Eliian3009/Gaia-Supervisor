"""
boot/ — Modules noyau Gaia-OS (kernel space).
Chargés au démarrage, enregistrés dans le vocabulaire.

Ce module configure `sys.path` pour que les packages `core/` et `modules/`
soient importables directement (ex: `from core.bus import ...`).
"""
import sys
from pathlib import Path

# Dossiers à ajouter au chemin d'import (relatifs à la racine du projet)
_BOOT_PATHS = ("core", "modules")


def setup_sys_path() -> None:
    """
    Insère la racine du projet et ses sous-dossiers prioritaires dans `sys.path`.

    L'insertion se fait en tête (index 0) pour garantir la priorité sur les
    packages installés système. L'ordre final dans sys.path sera :
    1. <root>/modules
    2. <root>/core
    3. <root>
    (le dernier inséré se retrouve en premier).
    """
    here = Path(__file__).resolve().parent
    root = here.parent

    # On insère dans l'ordre inverse pour obtenir la priorité voulue :
    # root en dernier -> se retrouve en premier dans sys.path
    for subdir in reversed(_BOOT_PATHS):
        path = root / subdir
        if path.is_dir():
            path_str = str(path)
            if path_str not in sys.path:
                sys.path.insert(0, path_str)

    # Racine du projet (pour les imports `from gaia_xxx import ...` si besoin)
    root_str = str(root)
    if root_str not in sys.path:
        sys.path.insert(0, root_str)


# Exécution immédiate au chargement du module (comportement "boot")
setup_sys_path()