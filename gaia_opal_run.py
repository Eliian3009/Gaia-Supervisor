"""Lanceur Gaia-Opal avec journalisation (erreurs + actions utilisateur).

- Resout GAIA_BASE (env > gaia.json['base'] > dossier du repo) -> venv = GAIA_BASE/.venv
- Re-exec dans le venv si le python courant n'a pas PyQt6 (sinon l'UI ne s'affiche pas)
- Redirige stdout/stderr vers logs/gaia-opal-<ts>.log (Python-side, capte meme detache)
- Active GAIA_ACTION_LOG=1 pour le trace des actions (core/action_log)
- HiDPI : politique d'arrondi PassThrough (rendu net a 125 %/150 %) posee
  AVANT la creation de QApplication (env var + appel explicite PyQt6)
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

# --- 1bis) HiDPI : rendu net a 125 %/150 % (politique d'arrondi PassThrough) ---
# PyQt6 est nativement HiDPI (QT_ENABLE_HIGHDPI_SCALING toujours actif en Qt6) :
# toutes les tailles UI sont en pixels logiques (DIP) et suivent l'echelle
# Windows. On force en plus la politique d'arrondi PassThrough pour conserver
# les facteurs fractionnaires (1.25, 1.5) au lieu de l'arrondi Qt par defaut —
# evite un rendu flou / un layout « en escalier » sur ecrans 125 %/150 %.
# L'env var survit au re-exec venv (os.execv herite de l'environnement) et est
# relue par Qt a la construction de QApplication ; l'appel explicite ci-dessous
# couvre le chemin sans re-exec. Dans les deux cas : AVANT la creation de
# QApplication (faite dans os.py -> gaia_opal.py main()).
os.environ.setdefault("QT_SCALE_FACTOR_ROUNDING_POLICY", "PassThrough")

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

# Politique HiDPI explicite (chemin sans re-exec : QApplication sera creee plus
# tard dans CE process par os.py -> gaia_opal.py ; l'appel doit la preceder).
try:
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QGuiApplication

    QGuiApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
except Exception:
    pass  # PyQt6 absent ici -> re-exec venv ; l'env var QT_SCALE_FACTOR_ROUNDING_POLICY suffit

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
