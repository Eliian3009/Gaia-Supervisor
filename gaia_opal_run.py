"""Lanceur Ga-iA-Opal-V0.1 — Volume V1 « Lancement » : démarrage fiable.

Chaîne de démarrage garantie, dans cet ordre :

1. **GAIA_BASE** résolu sans chemin en dur : env `GAIA_BASE` >
   `gaia.json["base"]` > dossier du repo. Le venv officiel en découle
   (`{GAIA_BASE}/.venv`).
2. **Garde anti-crash** (`modules/crash_guard.py`, stdlib uniquement) installée
   AVANT tout import lourd : plus de « la fenêtre disparaît sans rien dire ».
   Tout crash part dans `{GAIA_BASE}/logs/gaia_crash.log` + popup si aucune
   console n'est là pour l'afficher.
3. **Re-exec dans le venv** si le Python courant n'a pas PyQt6 (sinon l'UI ne
   s'affiche jamais). Anti-boucle par `GAIA_REEXEC=1`, arguments préservés.
4. **HiDPI** : politique d'arrondi PassThrough (rendu net à 125 %/150 %) posée
   AVANT la création de QApplication (env var + appel explicite PyQt6).
5. **Log parallèle** : stdout/stderr dupliqués dans
   `{GAIA_BASE}/logs/gaia-opal-<ts>.log` (UTF-8), même détaché de la console.
6. **Bannière `Gaia-OS Ready`** : le lanceur pipe stdout d'`os.py native` (tee
   console + journal), attend READY (timeout court). Si le kernel vit encore
   sans bannière, **l'UI `gaia_opal.py` est quand même lancée**. Le lanceur
   reste vivant jusqu'à la fermeture de l'UI (sinon Windows tue le groupe).

Norme Gaia : aucun chemin/port/IP en dur, UTF-8 partout, 100 % offline.
"""
from __future__ import annotations

import datetime
import json
import os
import sys
from pathlib import Path

# Norme Gaia : PYTHONPATH doit etre vide au lancement — sinon le venv Hermes
# (Hermes agent) pollue le sys.path du venv Gaia et casse cv2/numpy
# (cv2 4.9.0.80 + numpy 1.26.4). On le retire avant tout import lourd/re-exec.
os.environ.pop("PYTHONPATH", None)

HERE = Path(__file__).resolve().parent

READY_MARKER = "Gaia-OS Ready"
READY_BANNER = f"=== {READY_MARKER} ==="

# --- 1) Resoudre GAIA_BASE (env > config/gaia.json > gaia.json > repo) ---
_base = os.environ.get("GAIA_BASE")
if not _base:
    for _cfg_path in (HERE / "config" / "gaia.json", HERE / "gaia.json"):
        try:
            cfg = json.loads(_cfg_path.read_text(encoding="utf-8"))
            _base = cfg.get("base")
            if _base:
                break
        except Exception:
            pass
if not _base:
    _base = str(HERE)
os.environ["GAIA_BASE"] = _base

# --- 1bis) Garde anti-crash « la fenetre disparait » ---
# stdlib pure : s'installe meme si PyQt6/core/kernel sont casses, et couvre
# donc le pire cas (ImportError PyQt6 sous pythonw, sortie DEVNULL, 0 trace).
# Installee AVANT le re-exec : les deux processus (hote et venv) sont couverts.
for _p in (str(HERE), str(HERE / "modules")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

CRASH_LOG = None
try:
    from crash_guard import install_crash_guard

    CRASH_LOG = install_crash_guard()
except Exception as _exc:  # noqa: BLE001 - la garde ne doit jamais bloquer le boot
    print(f"[Gaia-Opal] AVERTISSEMENT: crash_guard indisponible ({_exc})")

# Splash Qt : APRÈS le re-exec venv (pas avant). Un splash lancé dans le process
# hôte survit à os.execv et laisse C:\Program Files\Python311\python.exe à côté
# du venv. Le splash est un process enfant (modules/boot_splash.py), pas un
# second QApplication dans le même process que l'UI.

# --- 1ter) HiDPI : rendu net a 125 %/150 % (politique d'arrondi PassThrough) ---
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
# UTF-8 de bout en bout (logs, console cmd en cp1252, sous-processus)
os.environ.setdefault("PYTHONUTF8", "1")
os.environ.setdefault("PYTHONIOENCODING", "utf-8")

# --- 1quater) Mode Standalone V2 ---
# Si GAIA_STANDALONE=1, on désactive le mesh et on force localhost
if os.environ.get("GAIA_STANDALONE", "0") == "1":
    os.environ["GAIA_MESH_DISABLED"] = "1"
    os.environ["GAIA_OLLAMA_HOST"] = "127.0.0.1"
    os.environ["GAIA_OLLAMA_MODEL"] = "qwen3.8-27b-gaia"
    print("[Gaia-Opal] MODE STANDALONE V2 activé (localhost, modèle optimisé)")

# --- 2) Re-exec dans le venv officiel (même si l'hôte a déjà PyQt6) ---
# Sinon Windows garde C:\Program Files\Python311\python.exe pour os.py / UI
# dès que le Python système a PyQt6. Toute la chaîne = sys.executable du venv.
try:
    from core.opal_boot import resolve_interpreter, should_reexec_venv, venv_python

    _venv_py = venv_python(Path(_base))
    if not _venv_py.exists():
        _venv_py = venv_python(HERE)
    if should_reexec_venv(
        Path(sys.executable),
        _venv_py,
        already_reexec=os.environ.get("GAIA_REEXEC") == "1",
    ):
        os.environ["GAIA_REEXEC"] = "1"
        _venv_exe = resolve_interpreter(str(_venv_py))
        print(f"[Gaia-Opal] re-exec venv -> {_venv_exe}")
        os.execv(_venv_exe, [_venv_exe, str(__file__), *sys.argv[1:]])
    os.environ["GAIA_PYTHON"] = resolve_interpreter(sys.executable)
except Exception as _exc:  # noqa: BLE001
    print(f"[Gaia-Opal] AVERTISSEMENT: re-exec venv ({_exc})")

try:
    import PyQt6  # noqa: F401

    _has_pyqt = True
except Exception:
    _has_pyqt = False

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

# Splash après re-exec : même interpréteur que os.py / gaia_opal.py.
_BOOT_SPLASH = None
try:
    from boot_splash import start_boot_splash

    _BOOT_SPLASH = start_boot_splash()
except Exception as _exc:  # noqa: BLE001
    print(f"[Gaia-Opal] AVERTISSEMENT: boot_splash indisponible ({_exc})")

os.environ["GAIA_ACTION_LOG"] = "1"

# NORME : bootstrap = premier import applicatif (injecte core/ et modules/ dans
# sys.path). Place APRES le re-exec : inutile de le payer dans le process hote.
try:
    import bootstrap  # noqa: F401
except Exception as _exc:  # noqa: BLE001
    print(f"[Gaia-Opal] AVERTISSEMENT: bootstrap indisponible ({_exc})")

try:
    from core.gaia_real_env import apply_real_backends

    apply_real_backends()
except Exception:
    pass


# --- 3) Redirection log (parallele : console + fichier) ---
def _resolve_logs_dir() -> Path:
    """Répertoire des logs : {GAIA_BASE}/logs, repli sur {repo}/logs."""
    for cand in (Path(_base) / "logs", HERE / "logs"):
        try:
            cand.mkdir(parents=True, exist_ok=True)
            return cand
        except Exception:
            continue
    return HERE


LOGS = _resolve_logs_dir()
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
LOG_PATH = LOGS / f"gaia-opal-{TS}.log"


class _Tee:
    """Duplique un flux vers le log et la console, et guette la bannière READY."""

    def __init__(self, target, console, marker: str = READY_MARKER):
        self._t = target
        self._c = console
        self._marker = marker
        self.seen = False

    def write(self, s):
        try:
            if self._marker and self._marker in s:
                self.seen = True
                try:
                    _BOOT_SPLASH.mark_ready()
                except Exception:
                    pass
        except Exception:
            pass
        try:
            self._t.write(s)
            self._t.flush()
        except Exception:
            pass
        try:
            if self._c is not None:
                self._c.write(s)
                self._c.flush()
        except Exception:
            pass

    def flush(self):
        for stream in (self._t, self._c):
            try:
                if stream is not None:
                    stream.flush()
            except Exception:
                pass

    def isatty(self):
        try:
            return bool(self._c is not None and self._c.isatty())
        except Exception:
            return False


_logf = open(LOG_PATH, "a", encoding="utf-8")
_out = _Tee(_logf, sys.stdout)
_err = _Tee(_logf, sys.stderr)
sys.stdout = _out
sys.stderr = _err

print(f"[Gaia-Opal] demarre {TS} | base={_base} | python={sys.executable}")
print(f"[Gaia-Opal] log={LOG_PATH} | crash={CRASH_LOG} | pyqt6={_has_pyqt}")

sys.path.insert(0, str(HERE))
PROCESSES = []  # initialisé au niveau module pour PyInstaller
_boot_ok = False
_ui_proc = None
_native_proc = None
try:
    try:
        _BOOT_SPLASH.set_stage("Boot du kernel Gaia-OS…")
    except Exception:
        pass
    print("[Gaia-Opal] boot os.py native ...")
    # Sous PyInstaller, runpy.run_path échoue (namespace __main__ gelé).
    # Chaîne documentée : os.py native (kernel) puis gaia_opal.py (UI).
    # stdout du native est pipé (tee) pour voir READY — jamais DEVNULL.
    from core.opal_boot import orchestrate_boot

    def _on_native_line(line: str) -> None:
        try:
            if not line.endswith("\n"):
                line = line + "\n"
            sys.stdout.write(line)
            sys.stdout.flush()
        except Exception:
            pass

    from core.opal_boot import resolve_interpreter as _resolve_py

    _result = orchestrate_boot(
        python=_resolve_py(sys.executable),
        here=HERE,
        env=dict(os.environ),
        on_line=_on_native_line,
        wait_ui=False,
    )
    _native_proc = _result.get("native")
    _ui_proc = _result.get("ui")
    if _native_proc is not None:
        PROCESSES.append(("native", _native_proc))
    if _ui_proc is not None:
        PROCESSES.append(("ui", _ui_proc))
    _boot_ok = bool(_result.get("ok"))
    if _result.get("ready"):
        try:
            _BOOT_SPLASH.mark_ready()
        except Exception:
            pass
    # Ne pas quitter : sous Windows, la fin du parent tue console/enfants.
    _wait_target = _ui_proc or _native_proc
    if _wait_target is not None:
        try:
            _wait_target.wait()
        except KeyboardInterrupt:
            pass
except SystemExit:
    _boot_ok = True
except Exception as exc:  # noqa: BLE001
    print(f"[Gaia-Opal] ERREUR FATALE: {type(exc).__name__}: {exc}")
    import traceback

    traceback.print_exc()
    try:
        from crash_guard import write_crash

        print(f"[Gaia-Opal] journal de crash : {write_crash(*sys.exc_info(), origin='gaia_opal_run')}")
    except Exception:
        pass
finally:
    for _name, _proc in list(PROCESSES):
        try:
            from core.opal_boot import terminate_proc as _term

            _term(_proc)
        except Exception:
            try:
                if _proc.poll() is None:
                    _proc.terminate()
            except Exception:
                pass
    # --- 4) Verdict de boot : la banniere 'Gaia-OS Ready' a-t-elle ete atteinte ?
    try:
        if _out.seen or _err.seen:
            print(f"[Gaia-Opal] {READY_BANNER} (banniere confirmee par os.py)")
        elif _boot_ok and _ui_proc is not None:
            print(
                f"[Gaia-Opal] ATTENTION: '{READY_MARKER}' non vu — "
                f"UI lancée (process native encore vivant). Voir {LOG_PATH}"
            )
        elif _boot_ok:
            print(f"[Gaia-Opal] ATTENTION: '{READY_MARKER}' jamais atteint — boot incomplet.")
            print(f"[Gaia-Opal] Voir {LOG_PATH} et {CRASH_LOG}")
        else:
            print(f"[Gaia-Opal] ECHEC: '{READY_MARKER}' jamais atteint — voir {CRASH_LOG}")
    except Exception:
        pass
    try:
        _BOOT_SPLASH.mark_ready()
    except Exception:
        pass
    try:
        _logf.close()
    except Exception:
        pass
