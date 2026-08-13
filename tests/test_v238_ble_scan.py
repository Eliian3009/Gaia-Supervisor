"""
tests/test_v238_ble_scan.py — V238 : Scan & forçage BLE.

Valide modules/ble_scan.py (GAIA_TEST_MODE=1 → simulation) :
  1. status() liste trust + platform.
  2. scan_ble() → ok + count >= 1 + devices (mac/name/rssi/paired).
  3. pair_device() simulé → ok + paired True.
  4. force_unpair() simulé → ok + unpaired True.
  5. enable_disable_adapter(False) → ok + adapter "disable".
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
    from modules import ble_scan as bs
    s = bs.status()
    assert s["ok"] is True
    assert s["module"] == "ble_scan.py"
    assert "confirmation" in s["trust"].lower()


def test_scan_ble():
    from modules import ble_scan as bs
    r = bs.scan_ble()
    assert r["ok"] is True
    assert r["count"] >= 1
    assert "mac" in r["devices"][0]
    assert "paired" in r["devices"][0]


def test_pair_device():
    from modules import ble_scan as bs
    r = bs.pair_device("AA:BB:CC:DD:EE:01")
    assert r["ok"] is True
    assert r["paired"] is True


def test_force_unpair():
    from modules import ble_scan as bs
    r = bs.force_unpair("AA:BB:CC:DD:EE:01")
    assert r["ok"] is True
    assert r["unpaired"] is True


def test_enable_disable_adapter():
    from modules import ble_scan as bs
    r = bs.enable_disable_adapter(False)
    assert r["ok"] is True
    assert r["adapter"] == "disable"


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
