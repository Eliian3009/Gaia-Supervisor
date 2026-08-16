"""bootstrap.py - Rend la reorg de Gaia-Supervisor transparente pour les imports.

Strategie: supervisor.py et gaia_app.py restent a la racine (entry points uvicorn/
__main__). Les autres modules sont dans core/ et modules/. Ce bootstrap injecte
ces dossiers dans sys.path afin que tous les imports locaux FLAT existants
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

def _resolve_root():
    # 1. emplacement de ce fichier (cas normal)
    here = os.path.dirname(os.path.abspath(__file__))
    if os.path.isdir(os.path.join(here, "core")):
        return here
    # 2. mode PyInstaller one-file : _MEIPASS est le dossier temporaire, le .exe
    #    est dans sys.argv[0] ; on cherche core/ autour du .exe.
    if getattr(sys, "_MEIPASS", None):
        for cand in (sys._MEIPASS, os.path.dirname(os.path.abspath(sys.argv[0]))):
            if os.path.isdir(os.path.join(cand, "core")):
                return cand
    # 3. fallback : dossier du script lance
    exe = os.path.dirname(os.path.abspath(sys.argv[0]))
    if os.path.isdir(os.path.join(exe, "core")):
        return exe
    # 4. dernier recours : cwd
    if os.path.isdir(os.path.join(os.getcwd(), "core")):
        return os.getcwd()
    return here

_ROOT = _resolve_root()
# IMPORTANT: ne PAS ajouter kernel/ au path — sinon `import kernel` charge
# kernel/kernel.py comme module top-level et casse les imports relatifs du package.
_DIRS = [
    _ROOT,
    os.path.join(_ROOT, "core"),
    os.path.join(_ROOT, "modules"),
    os.path.join(_ROOT, "ui"),
    os.path.join(_ROOT, "tools"),
    os.path.join(_ROOT, "apps"),
    os.path.join(_ROOT, "kernel"),
]

# Répertoire d'extensions externes (cv2/numpy hors-site-packages verrouillé par
# l'antivirus). Ajouté en tête pour primer sur le site-packages du venv.
# NORME : dérivé de GAIA_BASE (env > gaia.json['base'] > racine repo), jamais en dur.
def _resolve_site_ext():
    base = os.environ.get("GAIA_BASE")
    if not base:
        try:
            import json
            cfg_path = os.path.join(_ROOT, "config", "gaia.json")
            with open(cfg_path, encoding="utf-8") as _f:
                base = json.load(_f).get("base")
        except Exception:
            base = None
    if not base:
        base = _ROOT
    cand = os.path.join(base, "site_ext")
    return cand if os.path.isdir(cand) else None

_SITE_EXT = _resolve_site_ext()
if _SITE_EXT and _SITE_EXT not in sys.path:
    sys.path.insert(0, _SITE_EXT)


def _add_paths():
    # retire un éventuel kernel/ déjà injecté (sessions anciennes / PYTHONPATH)
    kdir = os.path.join(_ROOT, "kernel")
    while kdir in sys.path:
        sys.path.remove(kdir)
    for d in _DIRS:
        if os.path.isdir(d) and d not in sys.path:
            sys.path.insert(0, d)


_add_paths()
