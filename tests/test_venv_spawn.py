"""Windows venvlauncher : un seul interpréteur sous .venv, pas Program Files.

Le python.exe d'un venv Windows n'est pas un symlink (PR #57) : c'est un
*venvlauncher* qui CreateProcess le CPython de `pyvenv.cfg` home
(C:\\Program Files\\Python311\\python.exe). Chaque Popen(sys.executable)
recrée alors une paire launcher + Python311 pour le même script.

Ces tests n'ouvrent pas de GUI. Ils simulent un venv Windows sous tmp_path.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _fake_win_venv(tmp_path: Path) -> dict[str, Path]:
    """Layout venv Windows : launcher sans DLL + home CPython avec DLL."""
    home = tmp_path / "PyHome"
    home.mkdir()
    (home / "python.exe").write_bytes(b"MZ-real-python" + b"\0" * 64)
    (home / "pythonw.exe").write_bytes(b"MZ-real-pythonw" + b"\0" * 64)
    (home / "python311.dll").write_bytes(b"dll-311")
    (home / "python3.dll").write_bytes(b"dll-3")
    (home / "vcruntime140.dll").write_bytes(b"vcruntime")

    venv = tmp_path / ".venv"
    scripts = venv / "Scripts"
    scripts.mkdir(parents=True)
    (venv / "pyvenv.cfg").write_text(f"home = {home}\ninclude-system-site-packages = false\n", encoding="utf-8")
    launcher = scripts / "python.exe"
    launcher.write_bytes(b"MZ-launcher-stub")
    (scripts / "pythonw.exe").write_bytes(b"MZ-launcherw-stub")
    return {
        "home": home,
        "venv": venv,
        "scripts": scripts,
        "launcher": launcher,
        "home_py": home / "python.exe",
    }


def test_is_venv_launcher_when_no_python_dll_beside_exe(tmp_path):
    """Stub Scripts/python.exe sans python3*.dll + pyvenv.cfg parent → launcher."""
    from core.opal_boot import is_venv_launcher

    layout = _fake_win_venv(tmp_path)
    assert is_venv_launcher(layout["launcher"]) is True
    (layout["scripts"] / "python311.dll").write_bytes(b"dll")
    assert is_venv_launcher(layout["launcher"]) is False
    assert is_venv_launcher(layout["home_py"]) is False


def test_is_base_install_python_detects_program_files():
    from core.opal_boot import is_base_install_python

    assert is_base_install_python(Path(r"C:\Program Files\Python311\python.exe")) is True
    assert is_base_install_python(Path(r"C:\Program Files (x86)\Python311\python.exe")) is True
    assert is_base_install_python(Path("/usr/bin/python3")) is True
    assert is_base_install_python(Path("/tmp/project/.venv/Scripts/python-gaia.exe")) is False
    assert is_base_install_python(Path("/tmp/project/.venv/bin/python")) is False


def test_ensure_spawn_python_copies_home_exe_and_dlls(tmp_path):
    """Matérialise python-gaia.exe + DLL à côté, sans écraser le launcher."""
    from core.opal_boot import SPAWN_PYTHON_NAME, ensure_spawn_python, is_venv_launcher

    layout = _fake_win_venv(tmp_path)
    spawn = ensure_spawn_python(layout["venv"])
    assert spawn.name == SPAWN_PYTHON_NAME
    assert spawn.parent == layout["scripts"]
    assert spawn.is_file()
    assert spawn.read_bytes().startswith(b"MZ-real-python")
    assert (layout["scripts"] / "python311.dll").is_file()
    assert (layout["scripts"] / "python3.dll").is_file()
    # Launcher intact — on ne le remplace pas (fichier souvent verrouillé).
    assert layout["launcher"].read_bytes().startswith(b"MZ-launcher-stub")
    assert is_venv_launcher(layout["launcher"]) is True
    assert is_venv_launcher(spawn) is False


def test_resolve_interpreter_prefers_spawn_over_launcher_and_program_files(tmp_path, monkeypatch):
    """argv[0] des enfants = python-gaia.exe, jamais Program Files ni le stub."""
    from core.opal_boot import SPAWN_PYTHON_NAME, ensure_spawn_python, resolve_interpreter

    layout = _fake_win_venv(tmp_path)
    spawn = ensure_spawn_python(layout["venv"])
    monkeypatch.setenv("GAIA_BASE", str(tmp_path))
    monkeypatch.delenv("GAIA_PYTHON", raising=False)

    from_launcher = resolve_interpreter(str(layout["launcher"]), venv_root=layout["venv"])
    assert Path(from_launcher).name == SPAWN_PYTHON_NAME
    assert os.path.normcase(from_launcher) == os.path.normcase(str(spawn))

    from_pf = resolve_interpreter(
        r"C:\Program Files\Python311\python.exe",
        venv_root=layout["venv"],
    )
    assert "program files" not in from_pf.lower()
    assert Path(from_pf).name == SPAWN_PYTHON_NAME


def test_should_reexec_when_current_is_launcher_even_if_path_is_venv(tmp_path):
    """PR #57 ratait ce cas : sys.executable EST déjà Scripts/python.exe (stub)."""
    from core.opal_boot import ensure_spawn_python, should_reexec_venv

    layout = _fake_win_venv(tmp_path)
    spawn = ensure_spawn_python(layout["venv"])
    launcher = layout["launcher"]

    assert should_reexec_venv(
        launcher,
        launcher,
        venv_exists=True,
        already_reexec=False,
        spawn_py=spawn,
        current_is_launcher=True,
    ) is True
    assert should_reexec_venv(
        spawn,
        launcher,
        venv_exists=True,
        already_reexec=False,
        spawn_py=spawn,
        current_is_launcher=False,
    ) is False
    assert should_reexec_venv(
        launcher,
        launcher,
        venv_exists=True,
        already_reexec=True,
        spawn_py=spawn,
        current_is_launcher=True,
    ) is False


def test_orchestrate_boot_spawns_native_and_ui_with_spawn_python(tmp_path, monkeypatch):
    """os.py et gaia_opal.py reçoivent le même python-gaia, pas le launcher."""
    from core.opal_boot import (
        SPAWN_PYTHON_NAME,
        ensure_spawn_python,
        orchestrate_boot,
        resolve_interpreter,
    )

    layout = _fake_win_venv(tmp_path)
    spawn = ensure_spawn_python(layout["venv"])
    monkeypatch.setenv("GAIA_BASE", str(tmp_path))
    monkeypatch.delenv("GAIA_PYTHON", raising=False)

    (tmp_path / "os.py").write_text("print('=== Gaia-OS Ready (0s) ===')\n", encoding="utf-8")
    (tmp_path / "gaia_opal.py").write_text("pass\n", encoding="utf-8")
    (tmp_path / "core").mkdir()
    (tmp_path / "modules").mkdir()

    calls: list[list[str]] = []

    class _Proc:
        def __init__(self, argv, **kwargs):
            self.argv = list(argv)
            self.kwargs = dict(kwargs)
            self.pid = 7
            self.returncode = None
            self.stdout = __import__("io").StringIO("=== Gaia-OS Ready (0s) ===\n")

        def poll(self):
            return None

        def terminate(self):
            self.returncode = 0

        def kill(self):
            self.returncode = 9

        def wait(self, timeout=None):
            self.returncode = 0
            return 0

    def fake_popen(argv, **kwargs):
        proc = _Proc(argv, **kwargs)
        calls.append(proc.argv)
        return proc

    result = orchestrate_boot(
        python=str(layout["launcher"]),
        here=tmp_path,
        env={"PATH": str(layout["home"]), "GAIA_BASE": str(tmp_path)},
        popen=fake_popen,
        wait_ui=False,
        wait_ready_s=2.0,
    )
    assert result["ok"] is True
    assert len(calls) == 2
    expected = resolve_interpreter(str(layout["launcher"]), venv_root=layout["venv"])
    assert Path(expected).name == SPAWN_PYTHON_NAME
    assert calls[0][0] == expected
    assert calls[1][0] == expected
    assert os.path.normcase(calls[0][0]) == os.path.normcase(str(spawn))
    for argv in calls:
        joined = os.path.normcase(" ".join(argv))
        assert "program files" not in joined
        assert os.path.normcase(str(layout["launcher"])) not in os.path.normcase(argv[0])


def test_win32_creationflags_hide_console_for_ui():
    """L'UI ne doit pas voler MainWindowHandle avec une console python.exe."""
    from core.opal_boot import CREATE_NO_WINDOW, win32_creationflags

    ui_flags = win32_creationflags(console=False)
    native_flags = win32_creationflags(console=True)
    assert ui_flags & CREATE_NO_WINDOW
    assert not (native_flags & CREATE_NO_WINDOW)


def test_relaunch_into_windows_uses_breakaway_popen_not_execv():
    """Sous un launcher Windows, execv fait quitter le stub et peut tuer l'arbre."""
    from core.opal_boot import CREATE_BREAKAWAY_FROM_JOB, relaunch_into

    seen: dict = {}

    def fake_popen(argv, **kwargs):
        seen["argv"] = list(argv)
        seen["kwargs"] = dict(kwargs)

        class P:
            pid = 1

        return P()

    def fake_exit(code):
        seen["exit"] = code
        raise SystemExit(code)

    target = Path("/tmp/python-gaia.exe")
    try:
        relaunch_into(
            target,
            Path("/tmp/gaia_opal_run.py"),
            ["--x"],
            platform="win32",
            popen=fake_popen,
            exit_fn=fake_exit,
            execv_fn=lambda *a: seen.setdefault("execv", a),
        )
    except SystemExit as exc:
        assert exc.code == 0
    assert "execv" not in seen
    assert seen["argv"][0] == str(target)
    flags = int(seen["kwargs"].get("creationflags") or 0)
    assert flags & CREATE_BREAKAWAY_FROM_JOB
    assert seen["exit"] == 0


def test_boot_bats_prefer_python_gaia_over_launcher():
    """Lancer-GaiaOpal.bat doit viser python-gaia / pythonw-gaia si présents."""
    common = (ROOT / "scripts" / "launchers" / "_common.bat").read_text(encoding="utf-8")
    boot = (ROOT / "scripts" / "launchers" / "_boot.bat").read_text(encoding="utf-8")
    assert "python-gaia.exe" in common
    assert "pythonw-gaia.exe" in boot or "pythonw-gaia.exe" in common
    assert "ensure_spawn_python" in common or "ensure_venv_python" in common


def test_launcher_relaunch_happens_before_splash():
    src = (ROOT / "gaia_opal_run.py").read_text(encoding="utf-8")
    splash_at = src.find("start_boot_splash")
    relaunch_at = src.find("relaunch_into")
    if relaunch_at < 0:
        relaunch_at = src.find("maybe_relaunch_in_venv")
    if relaunch_at < 0:
        relaunch_at = src.find("os.execv")
    assert splash_at != -1
    assert relaunch_at != -1
    assert splash_at > relaunch_at


def test_gaia_opal_presents_window_before_boot_kernel():
    """MainWindowHandle ≠ 0 : show() ne doit pas attendre boot_os / Gaialyzer."""
    src = (ROOT / "gaia_opal.py").read_text(encoding="utf-8")
    assert "present_main_window" in src
    main_at = src.find("def main(")
    body = src[main_at:]
    present_at = body.find("present_main_window")
    boot_at = body.find("_boot_kernel(")
    assert present_at != -1
    assert boot_at != -1
    timer_at = body.find("QTimer.singleShot")
    assert present_at < boot_at or (timer_at != -1 and present_at < timer_at < boot_at) or (
        timer_at != -1 and present_at < boot_at
    )


def test_main_shows_placeholder_before_gaia_opal_window_ctor():
    """HWND immédiat : placeholder avant GaiaOpalWindow() (ctor peut bloquer 25 s)."""
    src = (ROOT / "gaia_opal.py").read_text(encoding="utf-8")
    main_at = src.find("def main(")
    body = src[main_at:]
    ph = body.find("show_boot_placeholder")
    ctor = body.find("GaiaOpalWindow(")
    assert ph != -1, "placeholder Qt absent — pas de HWND pendant le ctor"
    assert ctor != -1
    assert ph < ctor


def test_present_main_window_pumps_events_and_logs():
    src = (ROOT / "gaia_opal.py").read_text(encoding="utf-8")
    start = src.find("def present_main_window")
    nxt = src.find("\ndef ", start + 1)
    body = src[start: nxt if nxt != -1 else None]
    assert "processEvents" in body
    assert "winId" in body
    assert "write_crash" in body or "gaia-ui-stderr" in body or "crash_guard" in body


def test_docs_venvlauncher_pair_is_expected_not_two_gaia():
    """Paire stub venv + Python311 = launcher Windows, pas deux runtimes Gaia."""
    src = (ROOT / "docs" / "ENTRYPOINTS.md").read_text(encoding="utf-8")
    low = src.lower()
    assert "venvlauncher" in low or "stub" in low
    assert "mainwindowhandle" in low
    assert "paire" in low or "stub+base" in low or "stub + base" in low
    assert "program files" in low



def test_normalize_win32_qt_platform_forces_windows_plugin():
    """QT_QPA_PLATFORM=offscreen (reste de CI) → plugin windows sur un bureau Win32."""
    from core.opal_boot import normalize_win32_qt_platform

    assert normalize_win32_qt_platform("offscreen", test_mode=False) == "windows"
    assert normalize_win32_qt_platform("minimal", test_mode=False) == "windows"
    assert normalize_win32_qt_platform("null", test_mode=False) == "windows"
    assert normalize_win32_qt_platform("", test_mode=False) == "windows"
    assert normalize_win32_qt_platform("offscreen", test_mode=True) == "offscreen"
    kept = normalize_win32_qt_platform("windows:fontengine=freetype", test_mode=False)
    assert kept.startswith("windows")


def test_clamp_rect_to_available_moves_offscreen_window():
    """EnumWindows raté + SHOW_OK : fenêtre hors écran / trop petite → clamp écran primaire."""
    from core.opal_boot import clamp_rect_to_available

    x, y, w, h = clamp_rect_to_available(
        -8000, -4000, 80, 60, 0, 0, 1920, 1080, min_w=900, min_h=600
    )
    assert 0 <= x <= 1920 - w
    assert 0 <= y <= 1080 - h
    assert w >= 900 and h >= 600
    assert x + w <= 1920 and y + h <= 1080


def test_clamp_rect_leaves_onscreen_window():
    from core.opal_boot import clamp_rect_to_available

    assert clamp_rect_to_available(
        100, 80, 1100, 720, 0, 0, 1920, 1080, min_w=900, min_h=600
    ) == (100, 80, 1100, 720)


def test_ensure_qt_fonts_dir_creates_and_sets_env(tmp_path, monkeypatch):
    """QFontDatabase: Cannot find font directory …/PyQt6/Qt6/lib/fonts."""
    from core.opal_boot import ensure_qt_fonts_dir

    monkeypatch.delenv("QT_QPA_FONTDIR", raising=False)
    pyqt = tmp_path / "PyQt6" / "__init__.py"
    pyqt.parent.mkdir()
    pyqt.write_text("", encoding="utf-8")
    fonts = ensure_qt_fonts_dir(pyqt6_file=pyqt)
    assert fonts is not None
    assert fonts.is_dir()
    assert fonts == pyqt.parent / "Qt6" / "lib" / "fonts"
    assert os.environ.get("QT_QPA_FONTDIR") == str(fonts)


def test_dismiss_boot_splash_touches_control_file(tmp_path):
    """Splash WindowStaysOnTopHint vole le focus si l'UI s'affiche avant auto-close 9 s."""
    from core.opal_boot import dismiss_boot_splash, splash_control_path

    p = splash_control_path(tmp_path)
    assert not p.exists()
    assert dismiss_boot_splash(tmp_path) is True
    assert p.is_file()


def test_present_main_window_clamps_dismisses_and_logs_geometry():
    src = (ROOT / "gaia_opal.py").read_text(encoding="utf-8")
    start = src.find("def present_main_window")
    nxt = src.find("\ndef ", start + 1)
    body = src[start: nxt if nxt != -1 else None]
    assert "clamp_window_to_screen" in body
    assert "dismiss_boot_splash" in body
    assert "geo=" in body or "geometry" in body.lower()
    assert "force_toplevel_window" in body or "WindowType.Window" in body


def test_main_fonts_and_splash_before_qapplication_show():
    src = (ROOT / "gaia_opal.py").read_text(encoding="utf-8")
    main = src[src.find("def main(") :]
    assert "ensure_qt_fonts_dir" in main
    assert main.find("ensure_qt_fonts_dir") < main.find("QApplication(")
    assert "dismiss_boot_splash" in main
    assert main.find("dismiss_boot_splash") < main.find("show_boot_placeholder")
    assert "prepare_qt_platform" in main
    prep = src[src.find("def prepare_qt_platform") : src.find("\ndef ", src.find("def prepare_qt_platform") + 1)]
    assert "normalize_win32_qt_platform" in prep or 'QT_QPA_PLATFORM"] = "windows"' in prep


def test_processes_assigned_before_boot_try_finally():
    """gaia_crash.log 2026-09-05 PROCESSES is not defined — ne doit pas revenir."""
    src = (ROOT / "gaia_opal_run.py").read_text(encoding="utf-8")
    assign = src.find("PROCESSES = []")
    boot_marker = src.find("_boot_ok = False")
    finally_at = src.find("\nfinally:")
    assert assign != -1 and boot_marker != -1 and finally_at != -1
    assert assign < boot_marker < finally_at
    assert "PROCESSES" in src[finally_at : finally_at + 500]
    os_src = (ROOT / "os.py").read_text(encoding="utf-8")
    os_assign = os_src.find("PROCESSES = []")
    os_main = os_src.find("def main(")
    assert os_assign != -1 and os_assign < os_main


def test_ui_launch_env_skips_duplicate_preboot_audit():
    """boot.lock concurrent : 2e Gaialyzer dans l'UI ne doit pas précéder show()."""
    from core.opal_boot import should_run_preboot_audit, ui_launch_env

    env = ui_launch_env({"PATH": "/bin"}, ROOT, python=sys.executable)
    assert env.get("GAIA_SKIP_PREBOOT_AUDIT") == "1"
    assert should_run_preboot_audit(env) is False
    assert should_run_preboot_audit({"PATH": "/bin"}) is True


def test_splash_mark_ready_when_ui_starts_not_only_on_ready():
    """Si READY timeout mais UI lancée, le splash StaysOnTop ne doit pas rester devant."""
    src = (ROOT / "gaia_opal_run.py").read_text(encoding="utf-8")
    compact = " ".join(src.split())
    assert 'if _ui_proc is not None or _result.get("ready")' in compact or (
        "if _ui_proc is not None or _result.get('ready')" in compact
    )


def test_boot_os_honours_skip_preboot_audit_env():
    src = (ROOT / "kernel" / "boot.py").read_text(encoding="utf-8")
    assert "should_run_preboot_audit" in src or "GAIA_SKIP_PREBOOT_AUDIT" in src


def test_present_main_window_visible_winid():
    """Offscreen : present_main_window rend un QMainWindow visible (winId ≠ 0)."""
    pytest = __import__("pytest")
    pytest.importorskip("PyQt6")
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    os.environ.setdefault("GAIA_SIM", "1")
    os.environ.setdefault("GAIA_TEST_MODE", "1")
    from PyQt6.QtWidgets import QApplication, QMainWindow

    try:
        from gaia_opal import present_main_window
    except Exception as exc:  # noqa: BLE001 — venv minimal sans deps UI
        pytest.skip(f"gaia_opal import: {exc}")

    app = QApplication.instance() or QApplication([])
    win = QMainWindow()
    win.setWindowTitle("Gaia-Opal · test")
    present_main_window(win)
    assert win.isVisible()
    assert int(win.winId()) != 0
    assert "Gaia" in win.windowTitle() or "Opal" in win.windowTitle()
    win.close()


def test_child_sys_executable_matches_resolved_interpreter(tmp_path):
    """Smoke process tree sans GUI : l'enfant imprime argv[0] / sys.executable."""
    from core.opal_boot import resolve_interpreter

    marker = tmp_path / "exe.txt"
    script = tmp_path / "report_exe.py"
    script.write_text(
        "import sys\nfrom pathlib import Path\n"
        f"Path({str(marker)!r}).write_text(sys.executable, encoding='utf-8')\n",
        encoding="utf-8",
    )
    py = resolve_interpreter(sys.executable)
    proc = subprocess.run([py, str(script)], capture_output=True, text=True, timeout=15)
    assert proc.returncode == 0, proc.stderr
    reported = marker.read_text(encoding="utf-8").strip()
    assert reported
    assert os.path.normcase(os.path.abspath(reported)) == os.path.normcase(os.path.abspath(py))
    assert "program files" not in reported.lower()
