"""
tests/test_v240_dashboard_families.py — V240 : Tableau de bord unifié par famille.

Valide modules/dashboard_families.py (GAIA_TEST_MODE=1 → simulation) :
  1. status() liste families + trust.
  2. get_families() → ok + count == 6 + families structurées.
  3. launch_app("reseau", "ble_scan") → ok + status retourné.
  4. launch_app("famille_inconnue", "x") → refusé.
  5. get_blocked_features() → ok + blocked vide (roadmap complète).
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
    from modules import dashboard_families as df
    s = df.status()
    assert s["ok"] is True
    assert s["module"] == "dashboard_families.py"
    assert "reseau" in s["families"]
    assert "securite" in s["families"]


def test_get_families():
    from modules import dashboard_families as df
    r = df.get_families()
    assert r["ok"] is True
    assert r["count"] == 6
    # Vérifie que "reseau" a bien BLE + WiFi + scan
    reseau = r["families"]["reseau"]
    ids = [a["id"] for a in reseau["apps"]]
    assert "ble_scan" in ids
    assert "wifi_force" in ids
    assert "network_sweep" in ids


def test_launch_app():
    from modules import dashboard_families as df
    r = df.launch_app("reseau", "ble_scan")
    assert r["ok"] is True
    assert r["family"] == "Réseau"
    assert r["app"] == "Scan/Forçage BLE"
    assert "status" in r


def test_launch_unknown():
    from modules import dashboard_families as df
    r = df.launch_app("famille_inexistante", "x")
    assert r["ok"] is False


def test_blocked_features():
    from modules import dashboard_families as df
    r = df.get_blocked_features()
    assert r["ok"] is True
    assert r["blocked"] == []
    assert "complète" in r["note"]


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
