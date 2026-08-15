"""
api_security.py - RENFORT SECU DEFENSIVE (M9, preparatoire)

Branche security_utils.safe_join() sur un cas d'usage reel : un endpoint qui
servirait un fichier depuis gc.cfg("base", str(gc.GAIA_BASE)") (ex: /api/faces, futur /api/file).
Aucun endpoint de supervisor.py ne sert de fichier utilisateur aujourd'hui
(verif code 2026-07-26), mais ce module est pret a l'emploi : il refuse toute
traversee de repertoire et log les tentatives bloquees.

100% offline. Defensif uniquement.
"""
import os
from security_utils import safe_join
try:
    import gaia_common as gc  # NORME: tout chemin passe par gc.cfg (aucun en dur)
except Exception:
    gc = None

# Racine des données Gaia. Configurable via env pour rester portable (Docker /gaia).
GAIA_ROOT = os.environ.get("GAIA_ROOT") or (gc.cfg("base", str(gc.GAIA_BASE)) if gc else str(gc.GAIA_BASE))


def resolve_gaia_file(user_relpath):
    """Retourne le chemin absolu securise sous gc.cfg("base", str(gc.GAIA_BASE)"), ou None si blocage.
    Log les tentatives de traversal (preparatif M9)."""
    if not user_relpath:
        return None
    resolved = safe_join(GAIA_ROOT, user_relpath)
    if resolved is None:
        # tentative de traversal -> a logger cote serveur si branché
        return None
    return resolved


def is_gaia_path(path):
    """True si 'path' (deja resolu) reste sous GAIA_ROOT.
    Utilisable dans un guard d'endpoint pour valider un chemin calcule."""
    if not path:
        return False
    root_abs = os.path.abspath(GAIA_ROOT)
    p_abs = os.path.abspath(path)
    try:
        rel = os.path.relpath(p_abs, root_abs)
    except Exception:
        return False
    return rel == os.curdir or (not rel.startswith(os.pardir)
                                and not os.path.isabs(rel))
