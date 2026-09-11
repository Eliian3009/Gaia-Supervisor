"""Orchestration du boot Gaia-Opal : os.py native → gaia_opal.py (UI).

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
SKIP_BOOT_AUDIT_ENV = "GAIA_SKIP_BOOT_AUDIT"
READY_WAIT_S = 20.0
UI_SETTLE_S = 1.0
UI_SCRIPT = "gaia_opal.py"
OS_SCRIPT = "os.py"


def native_ui_enabled(env: Mapping[str, str] | None = None) -> bool:
    """True si os.py doit lui-même lancer l'UI (usage direct `python os.py native`)."""
    e = os.environ if env is None else env
    return str(e.get(LAUNCHER_OWNS_UI_ENV, "")).strip() != "1"


def skip_boot_audit(env: Mapping[str, str] | None = None) -> bool:
    """L'audit Gaialyzer rglob tout le dépôt (dont .venv) — bloquant sous Windows.

    Sauté au lancement UI interactif ; rester disponible via `python os.py audit`.
    """
    e = os.environ if env is None else env
    if str(e.get(SKIP_BOOT_AUDIT_ENV, "")).strip() == "1":
        return True
    if str(e.get(LAUNCHER_OWNS_UI_ENV, "")).strip() == "1":
        return True
    return False


def should_launch_ui(*, ready_seen: bool, native_alive: bool) -> bool:
    """Lancer l'UI si READY vu, ou si le kernel native vit encore après timeout."""
    return bool(ready_seen or native_alive)


def native_argv(python: str, here: Path) -> list[str]:
    # -u : stdout ligne-par-ligne (sous Windows un PIPE n'est pas un TTY → buffer).
    return [python, "-u", str(Path(here) / OS_SCRIPT), "native"]


def ui_argv(python: str, here: Path, script: str | None = None) -> list[str]:
    name = Path(script or os.environ.get("GAIA_NATIVE", UI_SCRIPT) or UI_SCRIPT).name
    if not name:
        name = UI_SCRIPT
    return [python, str(Path(here) / name)]


def child_env(
    base: Mapping[str, str],
    here: Path,
    *,
    owns_ui: bool = True,
) -> dict[str, str]:
    """PYTHONPATH (repo/core/modules) + drapeau lanceur-possède-UI."""
    env = dict(base)
    extra = [str(here), str(Path(here) / "core"), str(Path(here) / "modules")]
    existing = [p for p in env.get("PYTHONPATH", "").split(os.pathsep) if p]
    env["PYTHONPATH"] = os.pathsep.join(dict.fromkeys(existing + extra))
    env.setdefault("PYTHONUNBUFFERED", "1")
    env.setdefault("PYTHONUTF8", "1")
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


def start_process(
    argv: list[str],
    *,
    cwd: Path,
    env: MutableMapping[str, str],
    popen: Callable[..., Any] = subprocess.Popen,
    pipe_output: bool = True,
) -> Any:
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
    if sys.platform == "win32":
        kw["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    return popen(list(argv), **kw)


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
    ready_event: threading.Event | None = None,
) -> bool:
    """Lit stdout (tee via on_line) jusqu'à READY, mort du process, ou timeout."""
    ev = ready_event if ready_event is not None else threading.Event()
    pump = threading.Thread(
        target=_pump_stdout,
        args=(proc, on_line, ev, marker),
        daemon=True,
        name="gaia-native-stdout",
    )
    pump.start()
    deadline = time.monotonic() + max(0.0, float(timeout))
    while time.monotonic() < deadline:
        if ev.is_set():
            return True
        try:
            if proc.poll() is not None:
                pump.join(timeout=0.4)
                return ev.is_set()
        except Exception:
            return ev.is_set()
        time.sleep(0.05)
    return ev.is_set()


def orchestrate_boot(
    *,
    python: str,
    here: Path,
    env: Mapping[str, str] | None = None,
    popen: Callable[..., Any] = subprocess.Popen,
    wait_ui: bool = True,
    wait_ready_s: float = READY_WAIT_S,
    settle_s: float = UI_SETTLE_S,
    on_line: Callable[[str], None] | None = None,
) -> dict[str, Any]:
    """Démarre os.py native, lance gaia_opal.py dès que le kernel vit.

    N'attend PAS la bannière READY (l'audit Gaialyzer peut geler le boot
    Windows plusieurs minutes). Timeout READY seulement pour le flag `ready`.

    wait_ui=False : retourne dès l'UI lancée (tests / le lanceur attend lui-même).
    """
    here = Path(here)
    child = child_env(env or {}, here, owns_ui=True)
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
        ready_event = threading.Event()
        pump = threading.Thread(
            target=_pump_stdout,
            args=(native, on_line, ready_event, READY_MARKER),
            daemon=True,
            name="gaia-native-stdout",
        )
        pump.start()

        settle_deadline = time.monotonic() + max(0.0, float(settle_s))
        while time.monotonic() < settle_deadline:
            if ready_event.is_set():
                break
            try:
                if native.poll() is not None:
                    break
            except Exception:
                break
            time.sleep(0.05)

        ready = ready_event.is_set()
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
        if on_line is not None:
            try:
                on_line("[Gaia-Opal] lancement gaia_opal.py (UI)\n")
            except Exception:
                pass
        ui = start_process(
            ui_argv(python, here),
            cwd=here,
            env=child,
            popen=popen,
            pipe_output=False,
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
