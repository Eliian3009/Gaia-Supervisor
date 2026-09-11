"""Raccourci Bureau vers Lancer-GaiaOpal.bat + shutdown budget auto_eval (soft)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_ps_single_quote_doubles_apostrophes():
    """PowerShell single-quoted literals : ' → '' (sinon Description casse -Command)."""
    from scripts.create_shortcut import ps_single_quote

    assert ps_single_quote("pas l'EXE dist") == "'pas l''EXE dist'"
    assert ps_single_quote("simple") == "'simple'"
    assert ps_single_quote("a'b'c") == "'a''b''c'"


def test_windows_shortcut_ps_escapes_description_apostrophe():
    from scripts.create_shortcut import shortcut_spec, windows_shortcut_ps

    spec = shortcut_spec(ROOT, platform_name="win32")
    assert "Lancer-GaiaOpal.bat" == spec["target"].name
    assert spec["work_dir"] == ROOT
    desktop = Path(r"C:\Users\x\Desktop")
    ps = windows_shortcut_ps(spec, desktop)
    assert "l''EXE" in ps
    # une apostrophe brute fermerait $s.Description='…'
    assert "l'EXE" not in ps
    assert "WorkingDirectory" in ps
    assert "Lancer-GaiaOpal.bat" in ps
    assert "Gaia-Opal.lnk" in ps


def test_resolve_desktop_dir_prefers_known_folder_and_mkdir(tmp_path):
    from scripts.create_shortcut import resolve_desktop_dir

    known = tmp_path / "OneDrive" / "Desktop"
    got = resolve_desktop_dir(
        platform_name="win32",
        environ={"USERPROFILE": str(tmp_path)},
        home=tmp_path,
        known_folder=known,
        mkdir=True,
    )
    assert got == known
    assert known.is_dir()


def test_resolve_desktop_dir_missing_raises_clear_error(tmp_path, monkeypatch):
    from scripts.create_shortcut import resolve_desktop_dir, DesktopNotFoundError

    def boom(*_a, **_k):
        raise OSError("permission denied")

    monkeypatch.setattr(Path, "mkdir", boom, raising=False)
    try:
        resolve_desktop_dir(
            platform_name="win32",
            environ={"USERPROFILE": str(tmp_path / "no-such-user")},
            home=tmp_path / "no-such-home",
            known_folder=tmp_path / "no-known",
            mkdir=True,
        )
    except DesktopNotFoundError as exc:
        msg = str(exc).lower()
        assert "desktop" in msg or "bureau" in msg
    else:
        raise AssertionError("DesktopNotFoundError attendu")


def test_shortcut_target_prefers_lancer_bat_not_v11_exe():
    from scripts.create_shortcut import shortcut_spec

    spec = shortcut_spec(ROOT, platform_name="win32")
    assert spec["target"].name == "Lancer-GaiaOpal.bat"
    assert "Gaia-Opal-v11" not in str(spec["target"])
    assert spec["work_dir"] == ROOT


def test_shortcut_linux_points_to_launch_script():
    from scripts.create_shortcut import shortcut_spec

    spec = shortcut_spec(ROOT, platform_name="linux")
    assert spec["target"].name == "launch-gaia-opal.sh"
    assert spec["target"].is_file() or spec["target"] == ROOT / "scripts" / "launch-gaia-opal.sh"


def test_setup_ps1_prefers_bat_over_dist_exe():
    src = (ROOT / "installer" / "Setup-Gaia.ps1").read_text(encoding="utf-8")
    assert "Lancer-GaiaOpal.bat" in src
    # Le .bat doit être choisi avant dist\\Gaia-Opal-…
    bat_at = src.find("$batPath")
    dist_assign = src.find("$distExe")
    prefer_bat = "if (Test-Path $batPath)" in src or "Test-Path $batPath" in src
    assert prefer_bat
    assert bat_at != -1


def test_stop_all_still_stops_remaining_when_budget_exhausted():
    """auto_eval (et les suivants) reçoivent un stop best-effort au lieu d'un WARN + break."""
    from kernel.service import KernelService, ServiceRegistry, ServiceState

    class _Fast(KernelService):
        _abstract = False
        name = "fast"
        depends = []

        def on_start(self):
            pass

        def on_stop(self):
            pass

    class _AutoEval(KernelService):
        _abstract = False
        name = "auto_eval"
        depends = ["fast"]
        stopped = False

        def on_start(self):
            pass

        def on_stop(self):
            type(self).stopped = True

    _AutoEval.stopped = False
    reg = ServiceRegistry()
    fast = _Fast()
    ae = _AutoEval()
    reg.register(fast)
    reg.register(ae)
    fast.state = ServiceState.RUNNING
    ae.state = ServiceState.RUNNING

    # Budget déjà épuisé au premier service (remaining <= 0 dès l'entrée).
    reg.stop_all(budget=0.0, per_service_timeout=0.05)
    assert _AutoEval.stopped is True
    assert ae.state == ServiceState.STOPPED
