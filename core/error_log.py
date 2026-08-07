"""core/error_log.py - Registre d'erreurs runtime pour Gaia-Opal.

Capture toute exception non geree (sys.excepthook, threading.excepthook),
les messages Qt (qInstallMessageHandler) et expose un helper log_error().
Ecrit dans GAIA_BASE/logs/gaia_opal_errors.log (append, horodate) + console.

100% offline, pas d'import lourd au top-level (PyQt importe lazy).
"""
import sys
import os
import traceback
import threading
import datetime
from pathlib import Path

try:
    from gaia_common import cfg
except Exception:
    def cfg(key, default=None):
        return default

# Racine configurable (norme Gaia : GAIA_BASE env-overridable, aucun chemin en dur)
try:
    from gaia_common import GAIA_BASE as _GC_BASE
except Exception:
    _GC_BASE = None
_GAIA_BASE = Path(_GC_BASE or os.environ.get("GAIA_BASE")
                  or (Path(os.environ.get("SystemDrive", "C:")) / "Gaia")).resolve()
_LOG_DIR = _GAIA_BASE / "logs"
_LOG_FILE = _LOG_DIR / "gaia_opal_errors.log"

_lock = threading.Lock()
_installed = False


def _ts():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _write(kind: str, msg: str):
    """Ecrit une entree horodatee dans le fichier + console (thread-safe)."""
    line = f"[{_ts()}] [{kind}] {msg}\n"
    try:
        _LOG_DIR.mkdir(parents=True, exist_ok=True)
        with _lock:
            with open(_LOG_FILE, "a", encoding="utf-8") as f:
                f.write(line)
    except Exception:
        pass  # ne jamais planter sur une erreur de log
    # aussi console (pour le mode debug EXE)
    try:
        print(line, end="", flush=True)
    except Exception:
        pass


def log_error(msg: str):
    """Log une erreur applicative (appele depuis le code si besoin)."""
    _write("ERROR", msg)


def log_warning(msg: str):
    _write("WARN", msg)


def log_info(msg: str):
    _write("INFO", msg)


def _excepthook(exc_type, exc_val, exc_tb):
    """Hook global : toute exception non attrapee -> registre."""
    tb = "".join(traceback.format_exception(exc_type, exc_val, exc_tb))
    _write("UNCAUGHT", f"{exc_type.__name__}: {exc_val}\n{tb}")


def _thread_excepthook(args):
    """Hook thread : exception dans un thread -> registre."""
    tb = "".join(traceback.format_exception(args.exc_type, args.exc_value, args.exc_traceback))
    _write("THREAD", f"{args.exc_type.__name__}: {args.exc_value}\n{tb}")


def _qt_message_handler(msg_type, context, message):
    """Handler messages Qt (warnings/erreurs/critiques)."""
    # msg_type: 0 QtDebugMsg, 1 QtWarningMsg, 2 QtCriticalMsg, 3 QtFatalMsg, 4 QtInfoMsg
    # PyQt6 passe un enum QtMsgType -> utiliser .value (pas int() qui echoue sur l'enum)
    mt = msg_type.value if hasattr(msg_type, "value") else msg_type
    kind = {1: "QT_WARN", 2: "QT_CRIT", 3: "QT_FATAL", 4: "QT_INFO", 0: "QT_DEBUG"}.get(mt, "QT_?")
    where = f" ({context.file}:{context.line})" if context and context.file else ""
    _write(kind, f"{message}{where}")
    # les fatals Qt peuvent segfault l'EXE -> on les log avant
    if mt == 3:  # QtFatalMsg
        _write("QT_FATAL", "Message fatal Qt -> l'EXE peut se fermer.")


def install():
    """Installe tous les hooks (idempotent). A appeler au demarrage de gaia_opal.py."""
    global _installed
    if _installed:
        return
    _installed = True
    # 1) excepthook global
    sys.excepthook = _excepthook
    # 2) excepthook thread
    threading.excepthook = _thread_excepthook
    # 3) handler Qt (lazy import pour ne pas casser si PyQt absent)
    try:
        from PyQt6.QtCore import qInstallMessageHandler
        qInstallMessageHandler(_qt_message_handler)
    except Exception as e:
        _write("WARN", f"error_log: handler Qt non installe ({e})")
    # 4) log de demarrage
    _write("INFO", "Registre d'erreurs actif (error_log.install())")


if __name__ == "__main__":
    install()
    # test rapide
    log_info("test registre")
    raise RuntimeError("test exception non attrapee")
