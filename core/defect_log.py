"""core/defect_log.py - Journal des defauts UI/runtime pendant l'usage de Gaia.

Capture chaque probleme rencontre en temps reel (ModuleNotFoundError, echecs
d'import de modules reseau/bluetooth, exceptions non gerees) et l'ecrit dans
GAIA_BASE/logs/gaia_defects.log avec horodatage + contexte (module, appel, stack).

Objectif (mode correction iterative de sangoku) : voir apparaitre les defauts
AU FUR ET A MESURE qu'il utilise Gaia, pour les corriger un par un.

100% offline, import lourd paresseux, ne plante jamais sur une erreur de log.
"""
import sys
import os
import traceback
import threading
import datetime
from pathlib import Path

try:
    from gaia_common import GAIA_BASE as _GC_BASE
except Exception:
    _GC_BASE = None

_GAIA_BASE = Path(_GC_BASE or os.environ.get("GAIA_BASE")
                  or (Path(os.environ.get("SystemDrive", "C:")) / "Gaia")).resolve()
_LOG_DIR = _GAIA_BASE / "logs"
_LOG_FILE = _LOG_DIR / "gaia_defects.log"

_lock = threading.Lock()
_installed = False


def _ts():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]


def _write(context: str, msg: str, stack: str = ""):
    """Ecrit une entree horodatee dans le fichier + console (thread-safe)."""
    line = f"[{_ts()}] [DEFECT] {context} :: {msg}\n"
    if stack:
        line += "    stack:\n" + "\n".join("      " + s for s in stack.splitlines()[:12]) + "\n"
    try:
        _LOG_DIR.mkdir(parents=True, exist_ok=True)
        with _lock:
            with open(_LOG_FILE, "a", encoding="utf-8") as f:
                f.write(line)
    except Exception:
        pass
    # console aussi (mode debug EXE)
    try:
        print("[DEFECT]", context, "::", msg, file=sys.stderr)
    except Exception:
        pass


def log_defect(context: str, exc: BaseException | str, stack: bool = True):
    """API publique : journalise un defaut avec contexte.

    context : ex. "import bluetooth_devices", "network panel bt_scan"
    exc     : exception ou message texte
    """
    if isinstance(exc, BaseException):
        msg = f"{type(exc).__name__}: {exc}"
        st = traceback.format_exc() if stack else ""
    else:
        msg = str(exc)
        st = ""
    _write(context, msg, st)


def install_defect_hook():
    """Installe un excepthook global qui journalise TOUTE exception non geree
    (y compris les ModuleNotFoundError des imports UI) avec contexte UI."""
    global _installed
    if _installed:
        return

    _real_exc = sys.excepthook
    _real_thread = threading.excepthook

    def _hook(exc_type, exc_val, exc_tb):
        try:
            log_defect("unhandled", exc_val, stack=True)
        except Exception:
            pass
        if callable(_real_exc):
            try:
                _real_exc(exc_type, exc_val, exc_tb)
            except Exception:
                pass

    def _thread_hook(args):
        try:
            log_defect("thread-unhandled", getattr(args, "exc_value", None) or "?", stack=True)
        except Exception:
            pass
        if callable(_real_thread):
            try:
                _real_thread(args)
            except Exception:
                pass

    sys.excepthook = _hook
    threading.excepthook = _thread_hook
    _installed = True
