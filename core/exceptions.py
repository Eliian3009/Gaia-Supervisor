"""core/exceptions.py — Anti-crash UI (Volume 39, docs/roadmap/volet-04-ui.md).

Objectif : AUCUNE exception ne tue l'interface.

Installé depuis gaia_opal.main() (avant QApplication) :
- sys.excepthook      : exception non attrapée → log structuré (JSON
                        core.logger) + registre (core.error_log) + dialog
                        QMessageBox si l'UI est visible. L'application
                        NE QUITTE PAS : l'UI continue après la boîte.
- sys.unraisablehook  : exception dans un destructeur → log seul (pas de
                        dialog : bruit inutile).
- threading.excepthook: exception dans un thread → log + dialog (si UI).

API publique :
    install()                          -> installe les hooks (idempotent)
    report_exception(exc, contexte=None, trace=None)
                                       -> log structuré + dialog, ne lève JAMAIS
    safe_reload(module_name)           -> redémarrage à chaud d'un module
    safe_requests_get(url, timeout=15.0)
                                       -> GET réseau avec timeout EXPLICITE
    run_async(fn, *args, on_done=None, on_error=None, **kwargs)
                                       -> worker QThread + signaux Qt (jamais de
                                          touche UI directe depuis un thread)

Normes Gaia : FR ; aucun chemin/port/IP en dur ; ne lève jamais ; imports
PyQt6 paresseux (le module reste importable headless).
"""
import importlib
import sys
import threading
import traceback

_installed = False

# Modules critiques : safe_reload les refuse (recharger l'un d'eux tuerait
# le hook lui-même ou le boot).
_PROTECTED = {
    "core.exceptions",
    "core.logger",
    "core.error_log",
    "bootstrap",
    "gaia_opal",
}


# ====================================================================
# Hooks globaux
# ====================================================================
def _show_error_dialog(title: str, message: str) -> None:
    """QMessageBox critique SI l'UI est visible — déféré (jamais réentrant).

    - aucun QApplication → simple retour (mode headless/CLI) ;
    - thread ≠ main → simple retour (dialog Qt depuis un thread = crash) ;
    - l'affichage est différé via QTimer.singleShot(0, ...) pour ne pas
      re-entrer dans la boucle d'événements au moment de l'exception.
    """
    try:
        from PyQt6.QtWidgets import QApplication, QMessageBox
        from PyQt6.QtCore import QTimer

        app = QApplication.instance()
        if app is None:
            return
        if threading.current_thread() is not threading.main_thread():
            return

        def _show() -> None:
            try:
                box = QMessageBox()
                box.setIcon(QMessageBox.Icon.Critical)
                box.setWindowTitle(title)
                box.setText(message)
                box.setStandardButtons(QMessageBox.StandardButton.Ok)
                box.exec()
            except Exception:
                pass  # un dialog qui échoue ne doit jamais tuer l'UI

        QTimer.singleShot(0, _show)
    except Exception:
        pass


def report_exception(exc, contexte: str = "exception", trace: str = None) -> None:
    """Log structuré + dialog (si UI). Ne lève JAMAIS (appelable partout)."""
    try:
        name = type(exc).__name__
        text = str(exc) or name
        full = trace or "".join(
            traceback.format_exception(type(exc), exc, exc.__traceback__)
        )
        # 1) log JSON structuré (core.logger — gaia.log rotatif)
        try:
            from core.logger import setup_logging, get_logger

            setup_logging()
            get_logger("exceptions").error(
                f"{name}: {text}",
                extra={
                    "contexte": contexte,
                    "source": "core.exceptions",
                    "event": "exception",
                },
            )
        except Exception:
            pass
        # 2) registre dédié (core.error_log — gaia_opal_errors.log)
        try:
            from core.error_log import log_error

            log_error(f"[{contexte}] {name}: {text}\n{full}")
        except Exception:
            pass
        # 3) dialog (UI visible seulement)
        _show_error_dialog(
            "Gaia-Opal — erreur capturée",
            f"{contexte} · {name}: {text}\n\n"
            "L'interface continue de fonctionner "
            "(erreur journalisée dans les logs Gaia).",
        )
    except Exception:
        pass


def _log_only(kind: str, payload: str) -> None:
    """Log sans dialog (unraisable : destructeurs, pas de fenêtre)."""
    try:
        from core.error_log import _write  # registre interne (thread-safe)

        _write(kind, payload)
    except Exception:
        pass
    try:
        from core.logger import setup_logging, get_logger

        setup_logging()
        get_logger("exceptions").warning(f"{kind}: {payload[:400]}")
    except Exception:
        pass


def _excepthook(exc_type, exc_val, exc_tb):
    _handle_uncaught(exc_type, exc_val, exc_tb, "UNCAUGHT")


def _thread_excepthook(args):
    _handle_uncaught(args.exc_type, args.exc_value, args.exc_traceback, "THREAD")


def _unraisablehook(args):
    try:
        name = args.exc_type.__name__ if args.exc_type else "?"
        msg = f"{name}: {args.exc_value}"
        tb = "".join(traceback.format_exception(
            args.exc_type, args.exc_value, args.exc_traceback
        )) if args.exc_traceback else msg
        _log_only("UNRAISABLE", tb)
    except Exception:
        pass


def _handle_uncaught(exc_type, exc_val, exc_tb, source: str) -> None:
    """Point commun excepthook / threading.excepthook."""
    try:
        tb = "".join(traceback.format_exception(exc_type, exc_val, exc_tb))
        if isinstance(exc_val, BaseException):
            report_exception(exc_val, contexte=source, trace=tb)
        else:
            _log_only(source, tb)
    except Exception:
        pass


def install():
    """Installe les hooks globaux anti-crash (idempotent)."""
    global _installed
    if _installed:
        return _installed
    _installed = True
    sys.excepthook = _excepthook
    threading.excepthook = _thread_excepthook
    try:
        sys.unraisablehook = _unraisablehook
    except Exception:
        pass  # Python < 3.8
    return _installed


# ====================================================================
# Redémarrage à chaud d'un module défaillant
# ====================================================================
def safe_reload(module_name: str) -> dict:
    """Re-importe un module en purgeant sys.modules (avec garde).

    - Refuse les modules critiques (_PROTECTED + PyQt6*) : les recharger
      casserait le hook lui-même / le boot / le binding Qt.
    - Purge le module ET ses sous-modules (module.*) avant re-import.
    - En cas d'échec, restaure l'ancien module (état antérieur préservé).

    Retour : {"ok": bool, "module": ModuleType|None, "error": str|None}.
    """
    name = str(module_name or "").strip()
    if not name:
        return {"ok": False, "module": None, "error": "nom de module vide"}
    if name in _PROTECTED or name.startswith("PyQt6"):
        return {
            "ok": False,
            "module": None,
            "error": f"module protégé (safe_reload refusé) : {name}",
        }
    old = sys.modules.get(name)
    try:
        # purge module + sous-modules
        for key in [
            k for k in list(sys.modules)
            if k == name or k.startswith(name + ".")
        ]:
            sys.modules.pop(key, None)
        mod = importlib.import_module(name)
        return {"ok": True, "module": mod, "error": None}
    except Exception as exc:
        if old is not None:
            sys.modules[name] = old  # restauration de l'état antérieur
        return {
            "ok": False,
            "module": None,
            "error": f"{type(exc).__name__}: {exc}",
        }


# ====================================================================
# Appels réseau avec timeout EXPLICITE (norme anti-blocage)
# ====================================================================
def safe_requests_get(url: str, timeout: float = 15.0, headers: dict = None):
    """GET réseau avec timeout obligatoire — retourne (ok, data|error).

    Ne lève jamais : en échec, log + retour (False, message).
    `timeout` est TOUJOURS explicite (jamais None) — un appel réseau sans
    timeout gèlerait l'UI ou un worker indéfiniment.
    """
    try:
        import requests

        resp = requests.get(
            url,
            timeout=float(timeout),
            headers=headers or {"User-Agent": "Gaia-Opal/1.0"},
        )
        resp.raise_for_status()
        return True, resp
    except Exception as exc:
        report_exception(exc, contexte="requête réseau")
        return False, f"{type(exc).__name__}: {exc}"


# ====================================================================
# Worker asynchrone : callbacks vers l'UI UNIQUEMENT via signaux Qt
# ====================================================================
def run_async(fn, *args, on_done=None, on_error=None, **kwargs):
    """Exécute `fn` hors du thread UI ; résultats via signaux Qt.

    - `fn(*args, **kwargs)` tourne dans un threading.Thread daemon ;
    - le résultat est émis via `done` (objet quelconque) ;
    - toute exception est journalisée + émise via `failed` (str) ;
    - les slots `on_done`/`on_error` s'exécutent DANS le thread UI (Qt
      route les signaux entre threads) → jamais de touche UI directe
      depuis le worker.

    Retourne l'objet _Signals (le garder référencé côté appelant).
    """
    from PyQt6.QtCore import QObject, pyqtSignal

    class _Signals(QObject):
        done = pyqtSignal(object)
        failed = pyqtSignal(str)

    signals = _Signals()
    if on_done is not None:
        signals.done.connect(on_done)
    if on_error is not None:
        signals.failed.connect(on_error)

    def _run() -> None:
        try:
            result = fn(*args, **kwargs)
        except Exception as exc:
            report_exception(exc, contexte="worker asynchrone")
            signals.failed.emit(f"{type(exc).__name__}: {exc}")
            return
        signals.done.emit(result)

    threading.Thread(target=_run, daemon=True).start()
    return signals


if __name__ == "__main__":
    install()
    print("core.exceptions : hooks installés")
    print(safe_reload("core.exceptions"))  # doit être refusé (protégé)
