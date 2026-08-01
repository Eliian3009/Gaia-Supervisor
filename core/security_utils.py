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
from typing import Optional


def safe_join(base: str, user_path: str) -> Optional[str]:
    """Retourne le chemin absolu sécurisé sous `base`, ou None si traversal détecté.

    Rejette :
      - entrée vide / None
      - null byte (injection de fin de chaîne)
      - chemins absolus (/, C:\\, \\\\serveur\\partage, C:foo)
      - composants '..' (remontée)
      - tout ce qui, une fois résolu (symlinks suivis), sort de `base`
    """
    if not user_path:
        return None
    # Null byte : troncature prématurée (ex: "ref.jpg\x00../../etc/passwd")
    if "\x00" in user_path:
        return None

    # Résolution réelle de la base (suit les symlinks) pour comparaison fiable
    try:
        base_real = os.path.realpath(os.path.abspath(base))
    except Exception:
        return None

    # --- Détection chemins absolus / dangereux (plateforme-spécifique) ---
    if os.name == 'nt':
        # Windows : absolu (C:\...), UNC (\\server\share), relatif-lecteur (C:foo)
        if os.path.isabs(user_path):
            return None
        if len(user_path) >= 2 and user_path[1] == ':' and user_path[0].isalpha():
            return None  # C:foo, D:bar, etc.
        if user_path.startswith('\\\\') or user_path.startswith('//'):
            return None  # UNC
    else:
        # Unix : seul os.path.isabs détecte correctement (/, //, ///)
        if os.path.isabs(user_path):
            return None
        # Sur Unix, '\' est un caractère valide dans un nom de fichier → on NE le convertit PAS.

    # Normalisation (efface '.', '..', séparateurs doubles) — ne touche pas aux '\' sur Unix
    norm = os.path.normpath(user_path)

    # Vérification composants '..' restants (normpath ne les retire pas s'ils mènent hors racine)
    parts = norm.split(os.sep)
    if ".." in parts:
        return None

    # Construction candidat et résolution réelle (suit symlinks dans le chemin final)
    candidate = os.path.join(base_real, norm)
    try:
        real = os.path.realpath(candidate)
    except Exception:
        return None

    # Comparaison robuste : normcase sur Windows (FS insensible à la casse)
    if os.name == 'nt':
        real_cmp = os.path.normcase(real)
        base_cmp = os.path.normcase(base_real)
    else:
        real_cmp = real
        base_cmp = base_real

    # Vérification stricte : real == base OU real commence par base + séparateur
    if real_cmp == base_cmp or real_cmp.startswith(base_cmp + os.sep):
        return real
    return None


def is_safe_under(base: str, path: str) -> bool:
    """True si `path` résolu reste sous `base` (symlinks suivis)."""
    return safe_join(base, path) is not None