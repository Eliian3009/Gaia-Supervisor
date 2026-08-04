"""Lanceur Gaia-Opal avec journalisation (erreurs + actions).

Redirige stdout/stderr vers logs/gaia-opal-<ts>.log (au niveau Python,
plus fiable que les redirections cmd). Active GAIA_ACTION_LOG=1 pour le
trace des actions utilisateur (core/action_log).

Utilise par Lancer-GaiaOpal-Log.bat. Boot natif: os.py native.
"""
from __future__ import annotations

import datetime
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
os.environ.setdefault("GAIA_BASE", str(HERE))
os.environ["GAIA_ACTION_LOG"] = "1"

LOGS = HERE / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
LOG_PATH = LOGS / f"gaia-opal-{TS}.log"

# Redirige stdout/stderr vers le fichier (append, flush line) + conserve la console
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
        try: self._t.flush()
        except Exception: pass
        try: self._c.flush()
        except Exception: pass

_logf = open(LOG_PATH, "a", encoding="utf-8")
sys.stdout = _Tee(_logf, sys.stdout)
sys.stderr = _Tee(_logf, sys.stderr)

print(f"[Gaia-Opal] demarre {TS} | log={LOG_PATH}")

# Boot natif
sys.path.insert(0, str(HERE))
try:
    import os as _os_mod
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
