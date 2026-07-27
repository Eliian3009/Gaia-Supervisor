"""bootstrap.py - Rend la reorg de Gaia-Supervisor transparente pour les imports.

Strategie: supervisor.py et gaia_app.py restent a la racine (entry points uvicorn/
__main__). Les autres modules sont dans core/ et modules/. Ce bootstrap injecte
ces dossiers dans sys.path afin que tous les imports locaux FLAT existants
('import supervisor', 'from gaia_common import ...') continuent de resoudre,
SANS refactorer 44 fichiers en imports relatifs.

Usage: mettre 'import bootstrap' en TOUT PREMIER dans supervisor.py et gaia_app.py.
Idempotent (ne double pas les paths). Trust=0, offline.
"""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_DIRS = [_HERE, os.path.join(_HERE, "core"), os.path.join(_HERE, "modules")]


def _add_paths():
    for d in _DIRS:
        if os.path.isdir(d) and d not in sys.path:
            sys.path.insert(0, d)


_add_paths()
