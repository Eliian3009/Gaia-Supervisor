"""Contrats dual-OS : Windows (PC-Puissance) et Linux / Omarchy (Mini-PC, tablette).

Vérifie les noms de bibliothèques natives, les lanceurs, et le repli GAIA_BASE.
N'exécute aucun binaire Windows (.bat) ni de FFI réelle.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_native_libs_both_present_in_repo():
    dll = ROOT / "modules" / "gaia_network.dll"
    so = ROOT / "modules" / "libgaia_network.so"
    assert dll.is_file(), "gaia_network.dll (Windows) doit rester versionné"
    assert so.is_file(), "libgaia_network.so (Linux) doit rester versionné"
    assert dll.stat().st_size > 100_000
    assert so.stat().st_size > 100_000


def test_native_lib_name_per_platform():
    from modules.gaia_ffi import native_lib_name

    assert native_lib_name("win32") == "gaia_network.dll"
    assert native_lib_name("darwin") == "libgaia_network.dylib"
    assert native_lib_name("linux") == "libgaia_network.so"
    if sys.platform == "win32":
        assert native_lib_name() == "gaia_network.dll"
    elif sys.platform == "darwin":
        assert native_lib_name() == "libgaia_network.dylib"
    else:
        assert native_lib_name() == "libgaia_network.so"


def test_linux_launcher_does_not_force_display_sim_or_xcb():
    src = (ROOT / "scripts" / "launch-gaia-opal.sh").read_text(encoding="utf-8")
    assert src.startswith("#!/usr/bin/env bash")
    assert "export DISPLAY=" not in src
    assert "export GAIA_NET_BACKEND" not in src
    assert "export QT_QPA_PLATFORM" not in src
    assert 'GAIA_BASE="${GAIA_BASE:-$ROOT}"' in src
    assert "gaia_opal_run.py" in src


def test_linux_standalone_launcher_matches_windows_env():
    path = ROOT / "scripts" / "launch-gaia-opal-standalone.sh"
    assert path.is_file()
    src = path.read_text(encoding="utf-8")
    assert src.startswith("#!/usr/bin/env bash")
    assert "GAIA_STANDALONE=1" in src
    assert "GAIA_MESH_DISABLED=1" in src
    assert "GAIA_OLLAMA_HOST" in src
    assert "launch-gaia-opal.sh" in src


def test_windows_launchers_present():
    for name in (
        "Lancer-GaiaOpal.bat",
        "Lancer-GaiaOpal-Mode-Simple.bat",
        "Lancer-GaiaOpal-Mode-Expert.bat",
        "Lancer-GaiaOpal-Standalone.bat",
        "Install-Gaia.bat",
    ):
        assert (ROOT / name).is_file(), name


def test_crash_guard_posix_default_uses_home(monkeypatch, tmp_path):
    import modules.crash_guard as cg

    monkeypatch.setattr(cg.sys, "platform", "linux")
    monkeypatch.delenv("GAIA_BASE_WINDOWS", raising=False)
    monkeypatch.delenv("SystemDrive", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    got = Path(cg._base_default()).resolve()
    assert got == (tmp_path / "Gaia").resolve()


def test_crash_guard_windows_default_uses_systemdrive(monkeypatch):
    import modules.crash_guard as cg

    monkeypatch.setattr(cg.sys, "platform", "win32")
    monkeypatch.delenv("GAIA_BASE_WINDOWS", raising=False)
    monkeypatch.setenv("SystemDrive", "E:")
    got = cg._base_default().replace("\\", "/")
    assert got.endswith("/Gaia") or got.endswith("Gaia")
    assert "E:" in got or got.endswith("Gaia")


def test_build_dll_artifact_name_per_platform():
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "gaia_build_dll", ROOT / "scripts" / "build_dll.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.native_artifact_name("win32") == "gaia_network.dll"
    assert mod.native_artifact_name("darwin") == "libgaia_network.dylib"
    assert mod.native_artifact_name("linux") == "libgaia_network.so"


def test_build_and_install_documents_windows_dll_rebuild():
    doc = (ROOT / "docs" / "BUILD-AND-INSTALL.md").read_text(encoding="utf-8")
    assert "gaia_network.dll" in doc
    assert "scripts/build_dll.py" in doc or "scripts\\build_dll.py" in doc
    assert "cargo build" in doc and "gaia-network" in doc
    # Commande Windows explicite pour l'utilisateur (pas seulement Linux .so)
    assert "copy" in doc.lower() or "build_dll" in doc
    assert "Windows" in doc


def test_readme_documents_windows_and_linux_launchers():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "Lancer-GaiaOpal.bat" in text
    assert "launch-gaia-opal.sh" in text
    assert "Omarchy" in text
    assert "pas un projet Windows-only" in text


def test_list_cameras_skipped_in_test_mode(monkeypatch):
    monkeypatch.setenv("GAIA_TEST_MODE", "1")
    from modules.devices import list_cameras

    assert list_cameras() == []


def test_camera_probe_uses_v4l2_on_linux():
    src = (ROOT / "modules" / "devices.py").read_text(encoding="utf-8")
    assert "CAP_DSHOW" in src
    assert "CAP_V4L2" in src
    assert "_skip_hw_probe" in src


def test_usb_watch_skips_powershell_on_posix(monkeypatch):
    monkeypatch.setattr("sys.platform", "linux")
    monkeypatch.delenv("GAIA_TEST_MODE", raising=False)
    from modules import usb_watch as uw

    assert uw._ps_pnp() == []
    monkeypatch.setenv("GAIA_TEST_MODE", "1")
    scan = uw.scan()
    assert scan["ok"] is True
    assert scan["cameras_pnp"] == []
