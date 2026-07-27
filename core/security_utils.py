"""
security_utils.py - Helpers de sécurité DÉFENSIVE pour Gaia-Supervisor.

Principe Gaia : 100% défensif, jamais offensif. Tout reste local.
Ce module est préventif : il n'est pas encore branché sur supervisor.py
(qui n'expose aucun endpoint servant un fichier utilisateur à ce jour),
mais il est prêt à l'emploi si /api/faces ou un futur endpoint sert des
fichiers depuis D:\\Gaia.

Garde-fou principal : safe_join() bloque toute traversée de répertoire
(../, noms absolus, liens) pour rester sous un dossier racine autorisé.
"""
import os


def safe_join(base: str, user_path: str):
    """Retourne le chemin absolu sécurisé sous `base`, ou None si traversal détecté.

    Rejette :
      - entrée vide / None
      - null byte (injection de fin de chaîne)
      - chemins contenant '..' (remontée)
      - chemins absolus (C:\\..., /etc/...)
      - tout ce qui, une fois résolu (et le symlink suivi), sort de `base`
    """
    if not user_path:
        return None
    # null byte : fin de chaîne prématurée (ex: "ref.jpg\x00../../etc/passwd")
    if "\x00" in user_path:
        return None
    # on normalise la base
    base_abs = os.path.abspath(base)
    # on empêche les composants '..' explicites et les séparateurs traîtres
    norm = os.path.normpath(user_path.replace("\\", os.sep).replace("/", os.sep))
    # si le chemin normalisé repart à la racine -> traversal
    if norm.startswith(os.sep) or (len(norm) > 1 and norm[1] == ":"):
        return None
    parts = norm.split(os.sep)
    if ".." in parts or "" in parts:
        return None
    candidate = os.path.abspath(os.path.join(base_abs, norm))
    # on reste strictement sous base (et on suit un éventuel lien symbolique)
    try:
        real = os.path.realpath(candidate)
    except Exception:
        return None
    if real == base_abs or real.startswith(base_abs + os.sep):
        return real
    return None


def is_safe_under(base: str, path: str) -> bool:
    """True si `path` résolu reste sous `base` (symlinks suivis)."""
    return safe_join(base, path) is not None
