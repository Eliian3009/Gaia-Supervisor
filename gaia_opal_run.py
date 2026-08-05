"""Lanceur Gaia-Opal avec journalisation (erreurs + actions utilisateur).

- Resout GAIA_BASE (env > gaia.json['base'] > dossier du repo) -> venv = GAIA_BASE/.venv
- Re-exec dans le venv si le python courant n'a pas PyQt6 (sinon l'UI ne s'affiche pas)
- Redirige stdout/stderr vers logs/gaia-opal-<ts>.log (Python-side, capte meme detache)
- Active GAIA_ACTION_LOG=1 pour le trace des actions (core/action_log)
"""
from __future__ import annotations

import datetime
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# --- 1) Resoudre GAIA_BASE ---
_base = os.environ.get("GAIA_BASE")
if not _base:
    try:
        cfg = json.loads((HERE / "gaia.json").read_text(encoding="utf-8"))
        _base = cfg.get("base")
    except Exception:
        _base = None
if not _base:
    _base = str(HERE)
os.environ["GAIA_BASE"] = _base

# --- 2) Re-exec dans le venv officiel si PyQt6 manque ---
_venv_py = Path(_base) / ".venv" / "Scripts" / "python.exe"
_has_pyqt = False
try:
    import PyQt6  # noqa: F401
    _has_pyqt = True
except Exception:
    _has_pyqt = False

if _venv_py.exists() and Path(sys.executable).resolve() != _venv_py.resolve() and not _has_pyqt:
    # Relance dans le venv (fd herites -> la redirection console tient)
    os.execv(str(_venv_py), [str(_venv_py), str(__file__)])

os.environ["GAIA_ACTION_LOG"] = "1"

try:
    from core.gaia_real_env import apply_real_backends
    apply_real_backends()
except Exception:
    pass

# --- 3) Redirection log ---
LOGS = HERE / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
LOG_PATH = LOGS / f"gaia-opal-{TS}.log"


class _Tee:
    def __init__(self, target, console):
        self._t = target
        self._c = console

    def write(self, s):
        try:
            self._t.write(s); self._t.flush()
        except Exception:
            pass
        try:
            self._c.write(s); self._c.flush()
        except Exception:
            pass

    def flush(self):
        try:
            self._t.flush()
        except Exception:
            pass
        try:
            self._c.flush()
        except Exception:
            pass


_logf = open(LOG_PATH, "a", encoding="utf-8")
sys.stdout = _Tee(_logf, sys.stdout)
sys.stderr = _Tee(_logf, sys.stderr)

print(f"[Gaia-Opal] demarre {TS} | base={_base} | python={sys.executable} | log={LOG_PATH}")

sys.path.insert(0, str(HERE))
try:
    import runpy
    print("[Gaia-Opal] boot os.py native ...")
    runpy.run_path(str(HERE / "os.py"), run_name="__main__")
except SystemExit:
    pass
except Exception as exc:  # noqa: BLE001
    print(f"[Gaia-Opal] ERREUR FATALE: {type(exc).__name__}: {exc}")
    import traceback
    traceback.print_exc()
finally:
    try:
        _logf.close()
    except Exception:
        pass
