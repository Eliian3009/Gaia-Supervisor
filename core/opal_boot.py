"""Orchestration du boot Ga-iA-Opal-V0.1 : os.py native → gaia_opal.py (UI).

Le lanceur `gaia_opal_run.py` ne doit plus faire un Popen fire-and-forget
avec stdout/stderr=DEVNULL : sous Windows le parent quitte, la bannière
READY est invisible, et l'UI PyQt6 n'apparaît pas.

Contrat : `{"ok": bool, ...}` (core.gaia_common).
"""
from __future__ import annotations

import os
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
    if sys.platform == "win32":
        return root / ".venv" / "Scripts" / "python.exe"
    return root / ".venv" / "bin" / "python"


def resolve_interpreter(python: str | None = None) -> str:
    """Interpréteur canonique : chemin absolu, jamais le `python` du PATH.

    Si `python` est un nom nu (`python`, `python3`), on retombe sur
    `sys.executable` (celui du process courant / venv), pas sur un lookup PATH
    qui ramènerait C:\\Program Files\\Python311\\python.exe.
    """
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
    os.environ.setdefault(PYTHON_ENV, resolved)
    return resolved


def should_reexec_venv(
    current: Path,
    venv_py: Path,
    *,
    venv_exists: bool | None = None,
    already_reexec: bool = False,
) -> bool:
    """True s'il faut execv vers le venv (même si l'hôte a déjà PyQt6)."""
    if already_reexec:
        return False
    exists = venv_py.exists() if venv_exists is None else bool(venv_exists)
    if not exists:
        return False
    return not _same_python(Path(current), Path(venv_py))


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
        kw["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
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
    child = child_env(env or os.environ, here, owns_ui=False, python=python)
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
        ui = start_process(
            ui_argv(python, here),
            cwd=here,
            env=child,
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
