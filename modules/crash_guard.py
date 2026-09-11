"""crash_guard.py — Volume V1 « Lancement » : garde anti « la fenêtre disparaît ».

Problème couvert
----------------
Gaia-Opal est lancé par `pythonw.exe` (pas de console) et `os.py` démarre l'UI
native avec `stdout=DEVNULL` / `stderr=DEVNULL`. Si une exception remonte
AVANT que `core/exceptions.install()` (V39) ait pu s'installer — typiquement un
`ImportError` sur PyQt6, un thème/QSS cassé, un DLL manquant — le processus
meurt sans une seule trace : la fenêtre « disparaît ».

Ce module est la ceinture de sécurité de tout premier niveau :

* **stdlib uniquement** — aucun import de PyQt6, de `core/`, ni de `kernel/`.
  Il s'installe donc même quand tout le reste du repo est cassé.
* **s'installe en premier**, avant tout import lourd (voir `gaia_opal_run.py`).
* **écrit un log lisible** : `{GAIA_BASE}/logs/gaia_crash.log` (UTF-8, append).
* **rend le crash visible** : boîte de dialogue Windows native (ctypes, aucune
  dépendance) quand il n'y a pas de console pour lire l'erreur.
* **complémentaire de `core/exceptions.py`** : la chaîne de hooks précédente est
  toujours rappelée, donc l'anti-crash UI V39 continue de fonctionner par-dessus.

Norme Gaia
----------
Zéro chemin en dur : la base vient de `GAIA_BASE` > `gc.cfg('base')` >
`gaia.json['base']` > `gc.GAIA_BASE` > repli OS
(Windows ``%SystemDrive%\\Gaia``, Linux / Omarchy ``$HOME/Gaia``).
Tous les fichiers sont ouverts en ``encoding='utf-8'``. 100 % offline.

Usage
-----
    from crash_guard import install_crash_guard
    install_crash_guard()            # -> Path du log de crash

    # chemin explicite (tests, diagnostic)
    install_crash_guard(log_path="/tmp/gaia_crash.log")

Variables d'environnement (toutes optionnelles) :
    GAIA_CRASH_LOG     chemin complet du log de crash (prioritaire)
    GAIA_CRASH_DIALOG  '1' force la boîte de dialogue, '0' l'interdit
    GAIA_CRASH_PAUSE   '1' garde la console ouverte après un crash
"""
from __future__ import annotations

import datetime
import json
import os
import sys
import threading
import traceback
from pathlib import Path

__all__ = [
    "install_crash_guard",
    "uninstall_crash_guard",
    "is_installed",
    "crash_log_path",
    "resolve_base",
    "write_crash",
]

# Défaut documenté (NORME : unique occurrence tolérée, en dernier recours seulement)
def _base_default() -> str:
    env_win = os.environ.get("GAIA_BASE_WINDOWS")
    if env_win:
        return str(Path(env_win).expanduser().resolve())
    if sys.platform == "win32":
        drive = os.environ.get("SystemDrive", "C:")
        return str((Path(drive) / "Gaia").resolve())
    home = os.environ.get("HOME") or str(Path.home())
    return str((Path(home) / "Gaia").expanduser().resolve())
_CRASH_LOG_NAME = "gaia_crash.log"
_SEP = "=" * 78

_installed = False
_log_path: Path | None = None
_prev_excepthook = None
_prev_threadhook = None
_prev_unraisablehook = None


# ─────────────────────────── résolution des chemins ───────────────────────────
def _repo_root() -> Path:
    """Racine du repo (dossier parent de modules/)."""
    return Path(__file__).resolve().parent.parent


def resolve_base() -> str:
    """Racine des données Gaia, sans jamais coder de chemin en dur.

    Ordre (identique à `gaia_opal_run.py`, V1) : env `GAIA_BASE` >
    `gaia_common.cfg('base')` > `gaia.json['base']` du repo >
    `gaia_common.GAIA_BASE` > repli Windows ``%SystemDrive%\\Gaia``
    ou Linux ``$HOME/Gaia``.

    `gaia_common.GAIA_BASE` passe APRÈS `gaia.json` : sans env `GAIA_BASE`, sa
    détection retombe sur le dossier du repo (`_detect_gaia_base`), ce qui
    écrirait les logs à côté du code au lieu de la vraie base de données.
    """
    env_base = (os.environ.get("GAIA_BASE") or "").strip()
    if env_base:
        return env_base

    # 1) config explicite via gaia_common, si déjà importable (bootstrap passé)
    try:
        import gaia_common as gc  # type: ignore

        base = gc.cfg("base", None)
        if base:
            return str(base)
    except Exception:
        pass

    # 2) gaia.json à la racine du repo (source lue aussi par gaia_opal_run.py)
    try:
        cfg_file = _repo_root() / "gaia.json"
        if cfg_file.is_file():
            data = json.loads(cfg_file.read_text(encoding="utf-8"))
            base = data.get("base")
            if base:
                return str(base)
    except Exception:
        pass

    # 3) détection gaia_common (repli : peut pointer sur le repo lui-même)
    try:
        import gaia_common as gc  # type: ignore

        base = getattr(gc, "GAIA_BASE", None)
        if base:
            return str(base)
    except Exception:
        pass

    return _base_default()


def _explicit_cfg(key: str):
    """Valeur de `key` EXPLICITEMENT écrite dans un gaia.json (jamais un DEFAULT).

    On ne passe pas par `gc.cfg('base_logs')` : cette clé a toujours une valeur
    par défaut dérivée de `gc.GAIA_BASE`, qui retombe sur le dossier du repo
    quand `GAIA_BASE` n'est pas dans l'env — les logs partiraient à côté du code.
    """
    for cand in (_repo_root() / "gaia.json",
                 Path(resolve_base()) / "config" / "gaia.json"):
        try:
            if cand.is_file():
                value = json.loads(cand.read_text(encoding="utf-8")).get(key)
                if value:
                    return str(value)
        except Exception:
            continue
    return None


def _logs_dir() -> Path:
    """Répertoire des logs : `base_logs` du gaia.json si posé, sinon <base>/logs."""
    override = _explicit_cfg("base_logs")
    if override:
        return Path(override)
    return Path(resolve_base()) / "logs"


def crash_log_path(log_path=None) -> Path:
    """Chemin du log de crash (sans créer le fichier).

    Priorité : argument explicite > env GAIA_CRASH_LOG > <logs>/gaia_crash.log.
    """
    if log_path:
        return Path(log_path)
    env_log = (os.environ.get("GAIA_CRASH_LOG") or "").strip()
    if env_log:
        return Path(env_log)
    return _logs_dir() / _CRASH_LOG_NAME


def _ensure_parent(path: Path) -> Path:
    """Crée le dossier parent ; repli sur le repo si la base est inaccessible."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        return path
    except Exception:
        fallback = _repo_root() / "logs" / path.name
        try:
            fallback.parent.mkdir(parents=True, exist_ok=True)
        except Exception:
            pass
        return fallback


# ───────────────────────────── écriture du crash ──────────────────────────────
def _context_lines() -> list[str]:
    return [
        f"date       : {datetime.datetime.now().isoformat(timespec='seconds')}",
        f"python     : {sys.executable}",
        f"version    : {sys.version.split()[0]}",
        f"argv       : {list(sys.argv)}",
        f"cwd        : {os.getcwd()}",
        f"GAIA_BASE  : {resolve_base()}",
        f"pid        : {os.getpid()}",
        f"thread     : {threading.current_thread().name}",
    ]


def write_crash(exc_type, exc_value, exc_tb, origin: str = "excepthook",
                log_path=None) -> Path:
    """Écrit un bloc de crash lisible dans le log et retourne son chemin.

    Ne lève jamais : un échec d'écriture ne doit pas masquer le crash d'origine.
    """
    target = _ensure_parent(crash_log_path(log_path or _log_path))
    trace = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
    block = "\n".join(
        [
            "",
            _SEP,
            f"CRASH GAIA-OPAL — origine : {origin}",
            _SEP,
            *_context_lines(),
            "-" * 78,
            trace.rstrip(),
            _SEP,
            "",
        ]
    )
    try:
        with open(target, "a", encoding="utf-8") as fh:
            fh.write(block)
            fh.flush()
    except Exception:
        pass
    return target


def _echo_stderr(text: str) -> None:
    """Affiche sur stderr si une console existe (pythonw -> sys.stderr None)."""
    try:
        if sys.stderr is not None:
            sys.stderr.write(text)
            sys.stderr.flush()
    except Exception:
        pass


def _has_console() -> bool:
    """Vrai si un flux d'erreur exploitable existe (donc crash lisible)."""
    if sys.stderr is None:
        return False
    exe = os.path.basename(sys.executable or "").lower()
    if exe.startswith("pythonw"):
        return False
    try:
        return sys.stderr.fileno() >= 0
    except Exception:
        return False


def _want_dialog() -> bool:
    """Boîte de dialogue : forcée par env, sinon seulement sans console."""
    flag = (os.environ.get("GAIA_CRASH_DIALOG") or "").strip()
    if flag == "1":
        return True
    if flag == "0":
        return False
    return not _has_console()


def _show_dialog(title: str, message: str) -> None:
    """Popup Windows natif (ctypes, stdlib). Silencieux si indisponible."""
    try:
        import ctypes

        # MB_OK | MB_ICONERROR | MB_SETFOREGROUND
        ctypes.windll.user32.MessageBoxW(None, message[:1800], title, 0x10 | 0x10000)
    except Exception:
        pass


def _maybe_pause() -> None:
    """Garde la console ouverte si GAIA_CRASH_PAUSE=1 et entrée interactive."""
    if (os.environ.get("GAIA_CRASH_PAUSE") or "").strip() != "1":
        return
    try:
        if sys.stdin is not None and sys.stdin.isatty():
            input("\n[crash_guard] Appuie sur Entrée pour fermer... ")
    except Exception:
        pass


def _handle(exc_type, exc_value, exc_tb, origin: str = "excepthook") -> Path:
    """Traitement commun : log + stderr + dialogue. Ne lève jamais."""
    target = write_crash(exc_type, exc_value, exc_tb, origin=origin)
    trace = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
    _echo_stderr(
        f"\n[crash_guard] {origin} — {getattr(exc_type, '__name__', exc_type)}: "
        f"{exc_value}\n{trace}\n[crash_guard] Journal : {target}\n"
    )
    if _want_dialog():
        _show_dialog(
            "Gaia-Opal — erreur au démarrage",
            f"{getattr(exc_type, '__name__', exc_type)}: {exc_value}\n\n"
            f"Journal complet :\n{target}",
        )
    _maybe_pause()
    return target


# ───────────────────────────────── les hooks ──────────────────────────────────
def _excepthook(exc_type, exc_value, exc_tb):
    if issubclass(exc_type, KeyboardInterrupt):
        if callable(_prev_excepthook):
            _prev_excepthook(exc_type, exc_value, exc_tb)
        return
    try:
        _handle(exc_type, exc_value, exc_tb, origin="sys.excepthook")
    except Exception:
        pass
    # chaîne : laisse core/exceptions.py (V39) et l'affichage Qt faire leur part
    try:
        if callable(_prev_excepthook) and _prev_excepthook is not sys.__excepthook__:
            _prev_excepthook(exc_type, exc_value, exc_tb)
    except Exception:
        pass


def _threadhook(args):
    try:
        _handle(
            args.exc_type, args.exc_value, args.exc_traceback,
            origin=f"threading.excepthook[{getattr(args.thread, 'name', '?')}]",
        )
    except Exception:
        pass
    try:
        if callable(_prev_threadhook):
            _prev_threadhook(args)
    except Exception:
        pass


def _unraisablehook(args):
    try:
        _handle(
            args.exc_type, args.exc_value, args.exc_traceback,
            origin=f"sys.unraisablehook[{args.err_msg or 'unraisable'}]",
        )
    except Exception:
        pass
    try:
        if callable(_prev_unraisablehook):
            _prev_unraisablehook(args)
    except Exception:
        pass


# ────────────────────────────── API publique ──────────────────────────────────
def is_installed() -> bool:
    """Vrai si la garde est active dans ce processus."""
    return _installed


def install_crash_guard(log_path=None) -> Path:
    """Installe la garde anti-crash. Idempotent, ne lève jamais.

    Retourne le chemin du journal de crash utilisé.
    """
    global _installed, _log_path, _prev_excepthook, _prev_threadhook
    global _prev_unraisablehook

    _log_path = crash_log_path(log_path)
    if _installed:
        return _log_path

    try:
        _ensure_parent(_log_path).parent.mkdir(parents=True, exist_ok=True)
    except Exception:
        pass

    _prev_excepthook = sys.excepthook
    sys.excepthook = _excepthook

    try:
        _prev_threadhook = threading.excepthook
        threading.excepthook = _threadhook
    except Exception:
        _prev_threadhook = None

    try:
        _prev_unraisablehook = sys.unraisablehook
        sys.unraisablehook = _unraisablehook
    except Exception:
        _prev_unraisablehook = None

    _installed = True
    return _log_path


def uninstall_crash_guard() -> None:
    """Restaure les hooks d'origine (tests / réinstallation propre)."""
    global _installed, _prev_excepthook, _prev_threadhook, _prev_unraisablehook
    if not _installed:
        return
    try:
        if _prev_excepthook is not None:
            sys.excepthook = _prev_excepthook
        if _prev_threadhook is not None:
            threading.excepthook = _prev_threadhook
        if _prev_unraisablehook is not None:
            sys.unraisablehook = _prev_unraisablehook
    except Exception:
        pass
    _prev_excepthook = _prev_threadhook = _prev_unraisablehook = None
    _installed = False


if __name__ == "__main__":  # diagnostic manuel : python modules/crash_guard.py
    p = install_crash_guard()
    print(f"[crash_guard] base      : {resolve_base()}")
    print(f"[crash_guard] journal   : {p}")
    print(f"[crash_guard] installe  : {is_installed()}")
