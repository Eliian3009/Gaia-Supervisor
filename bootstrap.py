"""bootstrap.py - Rend la reorg de Gaia-Supervisor transparente pour les imports.

Strategie: supervisor.py et gaia_app.py restent a la racine (entry points uvicorn/
__main__). Les autres modules sont dans core/, modules/ et kernel/. Ce bootstrap
injecte ces dossiers dans sys.path afin que tous les imports locaux FLAT existants
('import supervisor', 'from gaia_common import ...') continuent de resoudre,
SANS refactorer 44 fichiers en imports relatifs.

Gere tous les contextes:
  - lancement direct (python gaia_app.py / uvicorn supervisor:app) depuis n'importe
    quel cwd : _HERE = dirname(abspath(__file__)) = racine repo.
  - .exe PyInstaller one-file : __file__ pointe dans _MEIPASS (tmp) -> on retombe
    sur dirname(abspath(sys.argv[0])) (dossier du .exe) puis core/ modules/.
  - import depuis un dossier tiers : fallback via sys.argv[0].

Usage: mettre 'import bootstrap' en TOUT PREMIER dans supervisor.py et gaia_app.py.
Idempotent (ne double pas les paths). Trust=0, offline.
"""
import os
import sys
from typing import List, Set


def _norm(path: str) -> str:
    """Normalise un chemin pour comparaison fiable dans sys.path."""
    return os.path.normcase(os.path.normpath(os.path.realpath(path)))


def _candidate_roots() -> List[str]:
    """Retourne une liste ordonnée de racines candidates (sans doublons)."""
    seen: Set[str] = set()
    out: List[str] = []

    def add(cand: str) -> None:
        n = _norm(cand)
        if n not in seen and os.path.isdir(n):
            seen.add(n)
            out.append(n)

    # 1. Emplacement de ce fichier (cas normal, repo source)
    add(os.path.dirname(os.path.abspath(__file__)))

    # 2. PyInstaller one-file : _MEIPASS (tmp) + dossier de l'executable
    #    Certains builds exposent _MEIPASS2, d'autres _MEIPASS.
    for attr in ("_MEIPASS2", "_MEIPASS"):
        meipass = getattr(sys, attr, None)
        if meipass:
            add(meipass)

    # 3. Dossier du script lance (sys.argv[0] peut etre relatif, vide, ou '-c')
    try:
        argv0 = sys.argv[0]
        if argv0 and not argv0.startswith("-"):
            add(os.path.dirname(os.path.abspath(argv0)))
    except Exception:
        pass

    # 4. CWD en dernier recours
    add(os.getcwd())

    return out


def _resolve_root() -> str:
    """Choisit la premiere racine candidate qui contient le dossier 'core'."""
    for cand in _candidate_roots():
        if os.path.isdir(os.path.join(cand, "core")):
            return cand
    # Fallback : racine du fichier bootstrap (meme si core/ absent)
    return _norm(os.path.dirname(os.path.abspath(__file__)))


_ROOT = _resolve_root()
_DIRS = [
    _ROOT,
    os.path.join(_ROOT, "core"),
    os.path.join(_ROOT, "modules"),
    os.path.join(_ROOT, "kernel"),
]


def _add_paths() -> None:
    """Insere les repertoires valides en tete de sys.path (idempotent)."""
    existing = {_norm(p) for p in sys.path}
    for d in _DIRS:
        nd = _norm(d)
        if os.path.isdir(nd) and nd not in existing:
            sys.path.insert(0, nd)
            existing.add(nd)


_add_paths()