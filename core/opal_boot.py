"""Orchestration du boot Gaia-Opal : os.py native → gaia_opal.py (UI).

Le lanceur `gaia_opal_run.py` ne doit plus faire un Popen fire-and-forget
avec stdout/stderr=DEVNULL : sous Windows le parent quitte, la bannière
READY est invisible, et l'UI PyQt6 n'apparaît pas.

Contrat : `{"ok": bool, ...}` (core.gaia_common).
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any, Callable, Mapping, MutableMapping

from core.gaia_common import err, log_event, ok

READY_MARKER = "Gaia-OS Ready"
LAUNCHER_OWNS_UI_ENV = "GAIA_LAUNCHER_OWNS_UI"
PYTHON_ENV = "GAIA_PYTHON"
READY_WAIT_S = 20.0
UI_SCRIPT = "gaia_opal.py"
OS_SCRIPT = "os.py"
UI_LOG_NAME = "gaia-ui-stderr.log"
# Copie réelle du CPython (pas le venvlauncher Windows) — image sous .venv.
SPAWN_PYTHON_NAME = "python-gaia.exe"
SPAWN_PYTHONW_NAME = "pythonw-gaia.exe"
HEADLESS_QT_PLATFORMS = frozenset({"offscreen", "minimal", "null", "vnc"})
SPLASH_DONE_NAME = ".gaia_splash_done"
SKIP_PREBOOT_AUDIT_ENV = "GAIA_SKIP_PREBOOT_AUDIT"
UI_PROCESS_ENV = "GAIA_UI_PROCESS"
# Constantes Win32 (valides même sous Linux pour les tests).
CREATE_NEW_PROCESS_GROUP = 0x00000200
CREATE_NO_WINDOW = 0x08000000
CREATE_BREAKAWAY_FROM_JOB = 0x01000000


def _abspath_keep_venv(path: str | Path) -> str:
    """Chemin absolu SANS suivre les symlinks (le python du venv pointe vers le base)."""
    return os.path.normpath(os.path.abspath(os.path.expanduser(str(path))))


def _same_python(a: Path, b: Path) -> bool:
    try:
        return os.path.normcase(_abspath_keep_venv(a)) == os.path.normcase(_abspath_keep_venv(b))
    except Exception:
        return str(a).lower() == str(b).lower()


def venv_python(base: Path) -> Path:
    """python.exe / bin/python du venv officiel ({GAIA_BASE}/.venv)."""
    root = Path(base)
    if sys.platform == "win32" or (root / ".venv" / "Scripts").is_dir():
        return root / ".venv" / "Scripts" / "python.exe"
    return root / ".venv" / "bin" / "python"


def venv_root_from(path: Path) -> Path:
    """Dossier .venv (celui qui contient pyvenv.cfg), à partir de GAIA_BASE ou du venv."""
    p = Path(path)
    if (p / "pyvenv.cfg").is_file():
        return p
    nested = p / ".venv"
    if (nested / "pyvenv.cfg").is_file() or nested.is_dir():
        return nested
    return p


def is_base_install_python(path: str | Path) -> bool:
    """True pour un CPython système (Program Files, /usr/bin…) — pas le venv."""
    p = _abspath_keep_venv(path).replace("\\", "/").lower()
    name = Path(p).name
    if "program files" in p and "python" in p:
        return True
    if name.startswith("python") and (
        p.startswith("/usr/bin/")
        or p.startswith("/usr/local/bin/")
        or p.startswith("/bin/")
    ):
        return True
    return False


def is_venv_launcher(exe: str | Path) -> bool:
    """True si `exe` est le stub venvlauncher (pas python-gaia).

    Sous Windows, `.venv/Scripts/python.exe` n'est pas un symlink : c'est un
    petit lanceur qui CreateProcess le CPython de `pyvenv.cfg` home
    (souvent C:\\Program Files\\Python311\\python.exe). Path.resolve() ne
    détecte pas ce double process. Après `ensure_spawn_python`, des DLL
    cohabitent avec le stub : on le reconnaît alors via python-gaia.exe.
    """
    path = Path(exe)
    try:
        if not path.is_file():
            return False
    except Exception:
        return False
    if path.name.lower() in {SPAWN_PYTHON_NAME.lower(), SPAWN_PYTHONW_NAME.lower()}:
        return False
    parent = path.parent
    cfg = parent.parent / "pyvenv.cfg"
    if not cfg.is_file():
        cfg = parent / "pyvenv.cfg"
    if not cfg.is_file():
        return False
    spawn_sib = parent / SPAWN_PYTHON_NAME
    try:
        if spawn_sib.is_file() and not _same_python(path, spawn_sib):
            return True
    except Exception:
        pass
    try:
        dlls = list(parent.glob("python3*.dll"))
    except Exception:
        dlls = []
    return not dlls


def read_pyvenv_home(venv_root: Path) -> Path | None:
    cfg = Path(venv_root) / "pyvenv.cfg"
    if not cfg.is_file():
        return None
    try:
        text = cfg.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return None
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.lower().startswith("home") and "=" in stripped:
            _, _, val = stripped.partition("=")
            val = val.strip().strip('"').strip("'")
            if val:
                return Path(val)
    return None


def _copy_if_needed(src: Path, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_file():
        try:
            if dest.stat().st_size == src.stat().st_size:
                return
        except Exception:
            pass
    shutil.copy2(src, dest)


def ensure_spawn_python(venv_root: Path) -> Path:
    """Interpréteur *réel* sous le venv (copie CPython + DLL), pas le launcher.

    POSIX : `{venv}/bin/python`.
    Windows : copie `home/python.exe` → `Scripts/python-gaia.exe` + `python3*.dll`.
    """
    root = venv_root_from(venv_root)
    posix = root / "bin" / "python"
    scripts = root / "Scripts"
    if posix.is_file() and not scripts.is_dir():
        return posix

    home = read_pyvenv_home(root)
    src_py = None
    if home is not None:
        for cand in (home / "python.exe", home / "python"):
            if cand.is_file():
                src_py = cand
                break
    dest = scripts / SPAWN_PYTHON_NAME
    if src_py is None:
        if dest.is_file():
            return dest
        launcher = scripts / "python.exe"
        if launcher.is_file():
            return launcher
        if posix.is_file():
            return posix
        return Path(sys.executable)

    scripts.mkdir(parents=True, exist_ok=True)
    _copy_if_needed(src_py, dest)
    src_w = home / "pythonw.exe"
    if src_w.is_file():
        _copy_if_needed(src_w, scripts / SPAWN_PYTHONW_NAME)
    try:
        for dll in home.glob("python3*.dll"):
            _copy_if_needed(dll, scripts / dll.name)
        for dll in home.glob("vcruntime*.dll"):
            _copy_if_needed(dll, scripts / dll.name)
    except Exception:
        pass
    return dest if dest.is_file() else src_py


def _spawn_ready(venv_root: Path | None, *, pythonw: bool = False) -> Path | None:
    if venv_root is None:
        return None
    root = venv_root_from(Path(venv_root))
    scripts = root / "Scripts"
    name = SPAWN_PYTHONW_NAME if pythonw else SPAWN_PYTHON_NAME
    cand = scripts / name
    if cand.is_file():
        return cand
    posix = root / "bin" / "python"
    if posix.is_file():
        return posix
    return None


def resolve_interpreter(python: str | None = None, *, venv_root: Path | str | None = None) -> str:
    """Interpréteur canonique : chemin absolu, jamais le `python` du PATH.

    Si `python` est un nom nu (`python`, `python3`), on retombe sur
    `sys.executable` (celui du process courant / venv), pas sur un lookup PATH
    qui ramènerait C:\\Program Files\\Python311\\python.exe.

    Si `python-gaia.exe` a été matérialisé, on le préfère au venvlauncher et
    au CPython de Program Files (sinon chaque Popen recrée une paire).
    """
    root: Path | None
    if venv_root is not None:
        root = Path(venv_root)
    elif os.environ.get("GAIA_BASE"):
        root = Path(os.environ["GAIA_BASE"])
    else:
        root = None
    spawn = _spawn_ready(root)

    raw = (python or os.environ.get(PYTHON_ENV) or sys.executable or "").strip()
    name = Path(raw).name.lower() if raw else ""
    if not raw or raw in {"python", "python3", "python.exe", "pythonw.exe", "py"} or (
        os.sep not in raw and "/" not in raw and "\\" not in raw
    ):
        raw = sys.executable
    try:
        resolved = _abspath_keep_venv(raw)
    except Exception:
        resolved = raw
    if name in {"pythonw.exe", "pythonw"}:
        sibling = Path(resolved).with_name("python.exe")
        if os.path.exists(str(sibling)):
            resolved = _abspath_keep_venv(sibling)
        if spawn is None and root is not None:
            spawn = _spawn_ready(root, pythonw=True)
    if spawn is not None and (is_venv_launcher(resolved) or is_base_install_python(resolved)):
        resolved = _abspath_keep_venv(spawn)
    env_cur = os.environ.get(PYTHON_ENV, "")
    if spawn is not None and env_cur and (
        is_venv_launcher(env_cur) or is_base_install_python(env_cur)
    ):
        os.environ[PYTHON_ENV] = resolved
    else:
        os.environ.setdefault(PYTHON_ENV, resolved)
    return resolved


def should_reexec_venv(
    current: Path,
    venv_py: Path,
    *,
    venv_exists: bool | None = None,
    already_reexec: bool = False,
    spawn_py: Path | str | None = None,
    current_is_launcher: bool | None = None,
) -> bool:
    """True s'il faut relancer vers le venv / python-gaia (même si l'hôte a PyQt6).

    Cas Windows manqué par PR #57 : `sys.executable` EST déjà
    `.venv/Scripts/python.exe` (le stub). Il faut quand même relancer vers
    `python-gaia.exe` pour ne pas enchaîner launcher → Program Files.
    """
    if already_reexec:
        return False
    exists = venv_py.exists() if venv_exists is None else bool(venv_exists)
    if not exists:
        return False
    target = Path(venv_py)
    if spawn_py is not None:
        sp = Path(spawn_py)
        if sp.exists() or current_is_launcher:
            target = sp
    return not _same_python(Path(current), target)


def win32_creationflags(*, console: bool) -> int:
    """Flags CreateProcess : groupe + pas de console pour l'UI (HWND Qt)."""
    flags = CREATE_NEW_PROCESS_GROUP
    if not console:
        flags |= CREATE_NO_WINDOW
    return flags


def relaunch_into(
    target: Path | str,
    script: Path | str,
    args: list[str] | None = None,
    *,
    platform: str | None = None,
    popen: Callable[..., Any] | None = None,
    exit_fn: Callable[[int], Any] | None = None,
    execv_fn: Callable[..., Any] | None = None,
) -> None:
    """Remplace le process courant par `target`. Ne revient pas si succès.

    Windows + venvlauncher : Popen + CREATE_BREAKAWAY_FROM_JOB puis _exit(0)
    (os.execv fait quitter le stub parent et peut tuer l'arbre). POSIX : execv.
    """
    argv = [str(target), str(script), *(args or [])]
    plat = platform if platform is not None else sys.platform
    if plat == "win32":
        _popen = popen or subprocess.Popen
        flags = CREATE_NEW_PROCESS_GROUP | CREATE_BREAKAWAY_FROM_JOB
        _popen(argv, close_fds=False, creationflags=flags)
        (exit_fn or os._exit)(0)
        return
    (execv_fn or os.execv)(str(target), argv)


def maybe_relaunch_in_venv(base: Path, script: Path, argv: list[str] | None = None) -> str:
    """Assure python-gaia et relance si on n'y est pas encore. Retourne l'exe."""
    root = Path(base)
    venv_dir = venv_root_from(root)
    venv_py = venv_python(root)
    if not venv_py.exists() and (Path(script).resolve().parent / ".venv").exists():
        root = Path(script).resolve().parent
        venv_dir = venv_root_from(root)
        venv_py = venv_python(root)
    spawn = ensure_spawn_python(venv_dir) if venv_dir.exists() or (venv_dir / "pyvenv.cfg").is_file() else Path(sys.executable)
    already = os.environ.get("GAIA_REEXEC") == "1"
    launcher = is_venv_launcher(Path(sys.executable))
    if should_reexec_venv(
        Path(sys.executable),
        venv_py,
        already_reexec=already,
        spawn_py=spawn,
        current_is_launcher=launcher,
    ):
        os.environ["GAIA_REEXEC"] = "1"
        os.environ[PYTHON_ENV] = str(spawn)
        print(f"[Gaia-Opal] re-exec venv -> {spawn}")
        relaunch_into(spawn, script, argv if argv is not None else list(sys.argv[1:]))
    resolved = resolve_interpreter(str(spawn if Path(spawn).exists() else sys.executable), venv_root=venv_dir)
    os.environ[PYTHON_ENV] = resolved
    return resolved


def native_ui_enabled(env: Mapping[str, str] | None = None) -> bool:
    """True si os.py doit lui-même lancer l'UI (usage direct `python os.py native`)."""
    e = os.environ if env is None else env
    return str(e.get(LAUNCHER_OWNS_UI_ENV, "")).strip() != "1"


def should_launch_ui(*, ready_seen: bool, native_alive: bool) -> bool:
    """Lancer l'UI si READY vu, ou si le kernel native vit encore après timeout."""
    return bool(ready_seen or native_alive)


def native_argv(python: str, here: Path) -> list[str]:
    return [resolve_interpreter(python), str(Path(here) / OS_SCRIPT), "native"]


def ui_argv(python: str, here: Path, script: str | None = None) -> list[str]:
    name = Path(script or os.environ.get("GAIA_NATIVE", UI_SCRIPT) or UI_SCRIPT).name
    if not name:
        name = UI_SCRIPT
    return [resolve_interpreter(python), str(Path(here) / name)]


def child_env(
    base: Mapping[str, str],
    here: Path,
    *,
    owns_ui: bool = True,
    python: str | None = None,
) -> dict[str, str]:
    """PYTHONPATH (repo/core/modules) + drapeau lanceur-possède-UI + GAIA_PYTHON."""
    env = dict(base)
    extra = [str(here), str(Path(here) / "core"), str(Path(here) / "modules")]
    existing = [p for p in env.get("PYTHONPATH", "").split(os.pathsep) if p]
    env["PYTHONPATH"] = os.pathsep.join(dict.fromkeys(existing + extra))
    env[PYTHON_ENV] = resolve_interpreter(python or env.get(PYTHON_ENV))
    if owns_ui:
        env[LAUNCHER_OWNS_UI_ENV] = "1"
    return env


def ui_launch_env(
    base: Mapping[str, str],
    here: Path,
    *,
    python: str | None = None,
    owns_ui: bool = True,
) -> dict[str, str]:
    """Env du process `gaia_opal.py` : pas de 2e Gaialyzer avant/pendant show()."""
    env = child_env(base, here, owns_ui=owns_ui, python=python)
    env[UI_PROCESS_ENV] = "1"
    env[SKIP_PREBOOT_AUDIT_ENV] = "1"
    return env


def should_run_preboot_audit(env: Mapping[str, str] | None = None) -> bool:
    """False dans le process UI (audit déjà fait par os.py native)."""
    e = os.environ if env is None else env
    return str(e.get(SKIP_PREBOOT_AUDIT_ENV, "")).strip() != "1"


def normalize_win32_qt_platform(current: str | None, *, test_mode: bool = False) -> str:
    """Plugin QPA pour un bureau Windows (pas offscreen/minimal laissés par la CI)."""
    raw = (current or "").strip()
    if test_mode:
        return raw
    key = raw.lower().split(":", 1)[0]
    if key == "windows":
        return raw
    return "windows"


def clamp_rect_to_available(
    wx: int,
    wy: int,
    ww: int,
    wh: int,
    ax: int,
    ay: int,
    aw: int,
    ah: int,
    *,
    min_w: int = 640,
    min_h: int = 480,
) -> tuple[int, int, int, int]:
    """Ramène un rectangle hors écran / minuscule dans `availableGeometry`."""
    wx, wy, ww, wh = int(wx), int(wy), int(ww), int(wh)
    ax, ay, aw, ah = int(ax), int(ay), max(int(aw), 1), max(int(ah), 1)
    min_w, min_h = int(min_w), int(min_h)
    intersects = not (
        wx + ww <= ax or wy + wh <= ay or wx >= ax + aw or wy >= ay + ah
    )
    if intersects and ww >= min_w and wh >= min_h:
        return wx, wy, ww, wh
    ww = min(max(ww, min_w), aw)
    wh = min(max(wh, min_h), ah)
    wx = max(ax, min(wx, ax + aw - ww))
    wy = max(ay, min(wy, ay + ah - wh))
    return wx, wy, ww, wh


def ensure_qt_fonts_dir(*, pyqt6_file: str | Path | None = None) -> Path | None:
    """Crée `PyQt6/Qt6/lib/fonts` et pose `QT_QPA_FONTDIR` (warning QFontDatabase)."""
    try:
        if pyqt6_file is None:
            import PyQt6

            pyqt6_file = PyQt6.__file__
        fonts = Path(pyqt6_file).resolve().parent / "Qt6" / "lib" / "fonts"
        fonts.mkdir(parents=True, exist_ok=True)
        os.environ.setdefault("QT_QPA_FONTDIR", str(fonts))
        return fonts
    except Exception:
        return None


def splash_control_path(base: Path | str | None = None) -> Path:
    root = Path(base) if base is not None else Path(os.environ.get("GAIA_BASE") or ".")
    return root / SPLASH_DONE_NAME


def dismiss_boot_splash(base: Path | str | None = None) -> bool:
    """Touche `.gaia_splash_done` pour fade-out du splash (WindowStaysOnTopHint)."""
    p = splash_control_path(base)
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.touch()
        return True
    except Exception:
        return False


def terminate_proc(proc: Any, timeout: float = 5.0) -> None:
    if proc is None:
        return
    try:
        if proc.poll() is not None:
            return
    except Exception:
        return
    try:
        proc.terminate()
        proc.wait(timeout=timeout)
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass


def ui_stderr_log(here: Path) -> Path:
    logs = Path(here) / "logs"
    try:
        logs.mkdir(parents=True, exist_ok=True)
    except Exception:
        logs = Path(here)
    return logs / UI_LOG_NAME


def start_process(
    argv: list[str],
    *,
    cwd: Path,
    env: MutableMapping[str, str],
    popen: Callable[..., Any] = subprocess.Popen,
    pipe_output: bool = True,
    tee_log: Path | None = None,
) -> Any:
    """Lance un enfant. argv[0] doit déjà être resolve_interpreter().

    pipe_output=True : stdout pipé (kernel READY).
    tee_log : stdout+stderr append dans un journal (UI — plus de DEVNULL).
    """
    argv = list(argv)
    if argv:
        argv[0] = resolve_interpreter(argv[0])
    kw: dict[str, Any] = {
        "cwd": str(cwd),
        "env": dict(env),
        "stdin": subprocess.DEVNULL,
    }
    if pipe_output:
        kw.update(
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )
    elif tee_log is not None:
        log_path = Path(tee_log)
        try:
            log_path.parent.mkdir(parents=True, exist_ok=True)
            logf = open(log_path, "a", encoding="utf-8", errors="replace")
        except Exception:
            logf = None
        if logf is not None:
            kw.update(stdout=logf, stderr=logf)
    if sys.platform == "win32":
        kw["creationflags"] = win32_creationflags(console=pipe_output)
    return popen(list(argv), **kw)


def start_native_ui(
    *,
    python: str,
    here: Path,
    env: Mapping[str, str] | None = None,
    popen: Callable[..., Any] = subprocess.Popen,
) -> Any:
    """UI lancée par os.py native (le lanceur n'a pas OWNS_UI). Stderr → log."""
    here = Path(here)
    child = ui_launch_env(env or os.environ, here, python=python, owns_ui=False)
    return start_process(
        ui_argv(python, here),
        cwd=here,
        env=child,
        popen=popen,
        pipe_output=False,
        tee_log=ui_stderr_log(here),
    )


def _pump_stdout(proc: Any, on_line: Callable[[str], None] | None, ready_event: threading.Event, marker: str) -> None:
    try:
        stdout = getattr(proc, "stdout", None)
        if stdout is None:
            return
        for line in stdout:
            if not isinstance(line, str):
                try:
                    line = line.decode("utf-8", errors="replace")
                except Exception:
                    line = str(line)
            if on_line is not None:
                try:
                    on_line(line)
                except Exception:
                    pass
            if marker and marker in line:
                ready_event.set()
    except Exception:
        pass


def wait_native_ready(
    proc: Any,
    *,
    timeout: float = READY_WAIT_S,
    marker: str = READY_MARKER,
    on_line: Callable[[str], None] | None = None,
) -> bool:
    """Lit stdout (tee via on_line) jusqu'à READY, mort du process, ou timeout."""
    ready_event = threading.Event()
    pump = threading.Thread(
        target=_pump_stdout,
        args=(proc, on_line, ready_event, marker),
        daemon=True,
        name="gaia-native-stdout",
    )
    pump.start()
    deadline = time.monotonic() + max(0.0, float(timeout))
    while time.monotonic() < deadline:
        if ready_event.is_set():
            return True
        try:
            if proc.poll() is not None:
                # Laisser le pump vider le pipe restant.
                pump.join(timeout=0.4)
                return ready_event.is_set()
        except Exception:
            return ready_event.is_set()
        time.sleep(0.05)
    return ready_event.is_set()


def orchestrate_boot(
    *,
    python: str,
    here: Path,
    env: Mapping[str, str] | None = None,
    popen: Callable[..., Any] = subprocess.Popen,
    wait_ui: bool = True,
    wait_ready_s: float = READY_WAIT_S,
    on_line: Callable[[str], None] | None = None,
) -> dict[str, Any]:
    """Démarre os.py native, attend READY (ou timeout si vivant), puis gaia_opal.py.

    wait_ui=False : retourne dès l'UI lancée (tests / le lanceur attend lui-même).
    """
    here = Path(here)
    python = resolve_interpreter(python)
    child = child_env(env or {}, here, owns_ui=True, python=python)
    native = None
    ui = None
    try:
        native = start_process(
            native_argv(python, here),
            cwd=here,
            env=child,
            popen=popen,
            pipe_output=True,
        )
        log_event("opal_boot", f"native pid={getattr(native, 'pid', '?')}")
        ready = wait_native_ready(native, timeout=wait_ready_s, on_line=on_line)
        try:
            alive = native.poll() is None
        except Exception:
            alive = False
        if not should_launch_ui(ready_seen=ready, native_alive=alive):
            terminate_proc(native)
            return err(
                "kernel native arrêté avant READY — UI non lancée",
                ready=False,
                native=native,
                ui=None,
            )
        ui_env = ui_launch_env(child, here, python=python, owns_ui=True)
        ui = start_process(
            ui_argv(python, here),
            cwd=here,
            env=ui_env,
            popen=popen,
            pipe_output=False,
            tee_log=ui_stderr_log(here),
        )
        log_event("opal_boot", f"ui pid={getattr(ui, 'pid', '?')} ready={ready}")
        if wait_ui:
            try:
                ui.wait()
            except KeyboardInterrupt:
                pass
            finally:
                terminate_proc(ui)
                terminate_proc(native)
        return ok(ready=ready, native=native, ui=ui)
    except Exception as exc:  # noqa: BLE001
        terminate_proc(ui)
        terminate_proc(native)
        return err(str(exc), ready=False, native=native, ui=ui)
