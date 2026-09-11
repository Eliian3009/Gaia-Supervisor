"""Régression : gaia_opal_run.py doit lancer l'UI après os.py native.

Bug Windows (main @ 5bfa423) : le lanceur faisait Popen(os.py native) avec
stdout/stderr=DEVNULL puis quittait dans le finally du verdict READY —
aucune fenêtre PyQt6, bannière READY invisible.

Ces tests n'ouvrent pas de GUI réelle (Popen injecté + stubs headless).
"""
from __future__ import annotations

import io
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


class _FakeProc:
    """Processus factice : stdout lisible, pas de vrai enfant."""

    def __init__(self, argv, stdout_text: str = "", alive: bool = True, **kwargs):
        self.argv = list(argv)
        self.kwargs = dict(kwargs)
        self.stdout = io.StringIO(stdout_text)
        self._alive = alive
        self.pid = 4242 if alive else 0
        self.returncode = None if alive else 1

    def poll(self):
        return None if self._alive else (self.returncode if self.returncode is not None else 1)

    def terminate(self):
        self._alive = False
        self.returncode = 0

    def kill(self):
        self._alive = False
        self.returncode = 9

    def wait(self, timeout=None):
        self._alive = False
        if self.returncode is None:
            self.returncode = 0
        return self.returncode


def test_ui_argv_targets_gaia_opal_py():
    """L'argv UI pointe sur gaia_opal.py (pas seulement os.py)."""
    from core.opal_boot import ui_argv

    argv = ui_argv(sys.executable, ROOT)
    assert argv[0] == sys.executable
    assert Path(argv[1]).name == "gaia_opal.py"


def test_native_argv_is_os_py_native():
    """Le kernel est lancé via os.py native."""
    from core.opal_boot import native_argv

    argv = native_argv(sys.executable, ROOT)
    assert argv[0] == sys.executable
    assert Path(argv[1]).name == "os.py"
    assert argv[2] == "native"


def test_should_launch_ui_if_ready_or_native_alive():
    """UI si READY vu, ou si le native vit encore après timeout."""
    from core.opal_boot import should_launch_ui

    assert should_launch_ui(ready_seen=True, native_alive=True) is True
    assert should_launch_ui(ready_seen=True, native_alive=False) is True
    assert should_launch_ui(ready_seen=False, native_alive=True) is True
    assert should_launch_ui(ready_seen=False, native_alive=False) is False


def test_child_env_marks_launcher_owns_ui_and_pythonpath():
    """Le native hérite de GAIA_LAUNCHER_OWNS_UI pour ne pas double-lancer l'UI."""
    from core.opal_boot import LAUNCHER_OWNS_UI_ENV, child_env

    env = child_env({"PATH": "/bin"}, ROOT, owns_ui=True)
    assert env[LAUNCHER_OWNS_UI_ENV] == "1"
    pp = env.get("PYTHONPATH", "")
    assert str(ROOT) in pp
    assert str(ROOT / "core") in pp
    assert str(ROOT / "modules") in pp


def test_orchestrate_starts_native_then_ui_without_devnull():
    """orchestrate_boot lance os.py native (PIPE) puis gaia_opal.py — jamais DEVNULL."""
    from core.opal_boot import orchestrate_boot

    calls: list[_FakeProc] = []

    def fake_popen(argv, **kwargs):
        text = ""
        if any(str(a).endswith("os.py") or str(a) == "native" for a in argv):
            text = "=== Gaia-OS Ready (0.0s) ===\n"
        proc = _FakeProc(argv, stdout_text=text, alive=True, **kwargs)
        calls.append(proc)
        return proc

    result = orchestrate_boot(
        python=sys.executable,
        here=ROOT,
        env={"PATH": "/bin"},
        popen=fake_popen,
        wait_ui=False,
        wait_ready_s=2.0,
    )

    assert result["ok"] is True
    assert result["ready"] is True
    assert len(calls) == 2
    native, ui = calls
    assert Path(native.argv[1]).name == "os.py"
    assert native.argv[2] == "native"
    assert native.kwargs.get("stdout") == subprocess.PIPE
    assert native.kwargs.get("stderr") == subprocess.STDOUT
    assert native.kwargs.get("stdout") is not subprocess.DEVNULL
    assert Path(ui.argv[1]).name == "gaia_opal.py"


def test_orchestrate_launches_ui_if_ready_missing_but_native_alive():
    """Timeout READY + process native vivant → l'UI démarre quand même."""
    from core.opal_boot import orchestrate_boot

    calls: list[_FakeProc] = []

    def fake_popen(argv, **kwargs):
        proc = _FakeProc(argv, stdout_text="boot en cours\n", alive=True, **kwargs)
        calls.append(proc)
        return proc

    result = orchestrate_boot(
        python=sys.executable,
        here=ROOT,
        env={},
        popen=fake_popen,
        wait_ui=False,
        wait_ready_s=0.05,
    )

    assert result["ok"] is True
    assert result["ready"] is False
    assert len(calls) == 2
    assert Path(calls[1].argv[1]).name == "gaia_opal.py"


def test_orchestrate_skips_ui_if_native_dies_without_ready():
    """Native mort sans READY → pas d'UI fantôme."""
    from core.opal_boot import orchestrate_boot

    calls: list[_FakeProc] = []

    def fake_popen(argv, **kwargs):
        proc = _FakeProc(argv, stdout_text="Boot failed\n", alive=False, **kwargs)
        calls.append(proc)
        return proc

    result = orchestrate_boot(
        python=sys.executable,
        here=ROOT,
        env={},
        popen=fake_popen,
        wait_ui=False,
        wait_ready_s=0.05,
    )

    assert result["ok"] is False
    assert len(calls) == 1
    assert Path(calls[0].argv[1]).name == "os.py"


def test_orchestrate_real_subprocess_starts_ui_script(tmp_path):
    """Smoke réel (sans Qt) : os.py stub READY + gaia_opal.py stub écrit un marqueur."""
    from core.opal_boot import orchestrate_boot

    marker = tmp_path / "ui-started.txt"
    (tmp_path / "core").mkdir()
    (tmp_path / "modules").mkdir()
    (tmp_path / "os.py").write_text(
        "import sys, time\n"
        "print('=== Gaia-OS Ready (0s) ===', flush=True)\n"
        "time.sleep(30)\n",
        encoding="utf-8",
    )
    (tmp_path / "gaia_opal.py").write_text(
        "import os\n"
        "from pathlib import Path\n"
        "Path(os.environ['GAIA_UI_MARKER']).write_text('ui-started', encoding='utf-8')\n",
        encoding="utf-8",
    )
    env = {**os.environ, "GAIA_UI_MARKER": str(marker)}
    result = orchestrate_boot(
        python=sys.executable,
        here=tmp_path,
        env=env,
        wait_ui=True,
        wait_ready_s=8.0,
    )
    assert result["ok"] is True
    assert result["ready"] is True
    assert marker.read_text(encoding="utf-8") == "ui-started"


def test_os_py_skips_native_ui_when_launcher_owns_it():
    """os.py native ne relance pas gaia_opal.py si le lanceur possède l'UI."""
    from core.opal_boot import LAUNCHER_OWNS_UI_ENV, native_ui_enabled

    assert native_ui_enabled({LAUNCHER_OWNS_UI_ENV: "1"}) is False
    assert native_ui_enabled({}) is True
    src = (ROOT / "os.py").read_text(encoding="utf-8")
    assert "GAIA_LAUNCHER_OWNS_UI" in src
    assert "native_ui_enabled" in src or "_native_ui_enabled" in src


def test_launcher_script_wires_orchestrate_boot():
    """gaia_opal_run.py orchestre bien le boot (plus de Popen DEVNULL orphelin)."""
    src = (ROOT / "gaia_opal_run.py").read_text(encoding="utf-8")
    assert "orchestrate_boot" in src
    assert "core.opal_boot" in src or "from core.opal_boot" in src
    # Le spawn native du lanceur ne doit plus jeter stdout dans DEVNULL.
    assert "stdout=subprocess.DEVNULL" not in src.replace(" ", "")


def test_resolve_interpreter_is_absolute_sys_executable():
    """Les enfants reçoivent le même interpréteur résolu, jamais « python » du PATH."""
    from core.opal_boot import resolve_interpreter

    resolved = resolve_interpreter(sys.executable)
    assert os.path.isabs(resolved)
    assert Path(resolved).name.lower().startswith("python")
    assert resolve_interpreter("python") != "python"
    assert os.path.isabs(resolve_interpreter("python"))
    # Ne pas suivre le symlink venv → /usr/bin ou Program Files (double Python).
    assert resolved == os.path.abspath(sys.executable)
    if os.path.islink(sys.executable):
        assert resolved != os.path.realpath(sys.executable)


def test_should_reexec_venv_even_if_host_has_pyqt():
    """Re-exec venv dès que le venv existe — pas seulement si PyQt6 manque."""
    from core.opal_boot import should_reexec_venv

    host = Path("/usr/bin/python3")
    venv = Path("/tmp/fake-venv-python")
    assert should_reexec_venv(host, venv, venv_exists=True, already_reexec=False) is True
    assert should_reexec_venv(venv, venv, venv_exists=True, already_reexec=False) is False
    assert should_reexec_venv(host, venv, venv_exists=True, already_reexec=True) is False
    assert should_reexec_venv(host, venv, venv_exists=False, already_reexec=False) is False
    src = (ROOT / "gaia_opal_run.py").read_text(encoding="utf-8")
    # Plus de garde `not _has_pyqt and` devant le re-exec venv.
    assert "not _has_pyqt\n    and _venv_py.exists()" not in src
    assert "maybe_relaunch_in_venv" in src or "should_reexec_venv" in src


def test_splash_starts_after_reexec_not_before():
    """Le splash Qt ne doit pas démarrer dans le process hôte qui va execv (double Python)."""
    src = (ROOT / "gaia_opal_run.py").read_text(encoding="utf-8")
    reexec_at = src.find("maybe_relaunch_in_venv")
    if reexec_at < 0:
        reexec_at = src.find("os.execv")
    splash_at = src.find("start_boot_splash")
    assert reexec_at != -1
    assert splash_at != -1
    assert splash_at > reexec_at, "splash avant re-exec → interpréteur hôte (ex. Program Files)"


def test_orchestrate_propagates_same_python_to_native_and_ui():
    """os.py native et gaia_opal.py sont lancés avec le même argv[0] = python résolu."""
    from core.opal_boot import orchestrate_boot, resolve_interpreter

    expected = resolve_interpreter(sys.executable)
    calls: list[_FakeProc] = []

    def fake_popen(argv, **kwargs):
        text = "=== Gaia-OS Ready (0.0s) ===\n" if "os.py" in str(argv) else ""
        proc = _FakeProc(argv, stdout_text=text, alive=True, **kwargs)
        calls.append(proc)
        return proc

    result = orchestrate_boot(
        python=sys.executable,
        here=ROOT,
        env={"PATH": "/usr/bin"},
        popen=fake_popen,
        wait_ui=False,
        wait_ready_s=2.0,
    )
    assert result["ok"] is True
    assert len(calls) == 2
    assert calls[0].argv[0] == expected
    assert calls[1].argv[0] == expected
    assert calls[0].argv[0] == calls[1].argv[0]


def test_ui_process_tees_stderr_not_devnull():
    """Quand os.py (ou le lanceur) démarre l'UI, stderr n'est pas avalé dans DEVNULL."""
    from core.opal_boot import start_process

    captured = {}

    def fake_popen(argv, **kwargs):
        captured.update(kwargs)
        return _FakeProc(argv, **kwargs)

    log = Path("/tmp/gaia-ui-stderr-test.log")
    start_process(
        [sys.executable, "gaia_opal.py"],
        cwd=ROOT,
        env={"PATH": "/bin"},
        popen=fake_popen,
        pipe_output=False,
        tee_log=log,
    )
    assert captured.get("stderr") is not subprocess.DEVNULL
    assert captured.get("stdout") is not subprocess.DEVNULL


def test_os_py_start_native_does_not_swallow_stdio():
    """python os.py native (sans OWNS_UI) ne doit plus Popen(UI, stdout=stderr=DEVNULL)."""
    src = (ROOT / "os.py").read_text(encoding="utf-8")
    start = src.find("def _start_native")
    assert start != -1
    nxt = src.find("\ndef ", start + 1)
    body = src[start: nxt if nxt != -1 else None]
    compact = "".join(body.split())
    assert "stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL" not in compact
    assert "tee_log" in body or "start_native_ui" in body or "native_stdio" in body
