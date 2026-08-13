"""
tests/test_v239_usb_programmer.py — V239 : Reprogrammation & appairage USB.

Valide modules/usb_programmer.py (GAIA_TEST_MODE=1 → simulation) :
  1. status() liste tools + trust.
  2. list_usb() → ok + count >= 1 + devices (vid/pid/name).
  3. flash_firmware() firmware inexistant → refusé.
  4. flash_firmware() simulé → ok + flashed True.
  5. mount_smb() simulé → ok + mounted True.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ["GAIA_TEST_MODE"] = "1"
os.environ["PYTHONPATH"] = ""

ROOT = Path(r"C:/Users/sangoku/Documents/Gaia-Opal-Work")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, f"{ROOT}/core")


def test_status():
    from modules import usb_programmer as up
    s = up.status()
    assert s["ok"] is True
    assert s["module"] == "usb_programmer.py"
    assert "dfu-util" in s["tools"]


def test_list_usb():
    from modules import usb_programmer as up
    r = up.list_usb()
    assert r["ok"] is True
    assert r["count"] >= 1
    assert "vid" in r["devices"][0]


def test_flash_missing():
    from modules import usb_programmer as up
    r = up.flash_firmware("Arduino Uno", "firmware_inexistant.hex")
    assert r["ok"] is False
    assert "introuvable" in r["error"]


def test_flash_sim():
    from modules import usb_programmer as up
    # Crée un faux firmware
    p = Path("fake_fw.hex")
    p.write_text("sim firmware", encoding="utf-8")
    r = up.flash_firmware("Arduino Uno", "fake_fw.hex")
    p.unlink()
    assert r["ok"] is True
    assert r["flashed"] is True


def test_mount_smb():
    from modules import usb_programmer as up
    r = up.mount_smb("\\\\server\\share", "user", "smb_pass_ref")
    assert r["ok"] is True
    assert r["mounted"] is True


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
