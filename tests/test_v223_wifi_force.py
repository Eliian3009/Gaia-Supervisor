"""
tests/test_v223_wifi_force.py — V223 : Forçage réseau (WiFi/RJ45) automatisé.

Valide modules/wifi_force_recovery.py (GAIA_TEST_MODE=1 → simulations sans exécution réelle) :
  1. diagnose_wifi() retourne interfaces + gateway + ping_ok (structure cohérente).
  2. force_reconnect() refuse un nom d'interface vide (Trust=0).
  3. force_reconnect("Ethernet") simule OK (GAIA_TEST_MODE).
  4. bridge_rj45() pingue 10.0.0.1 + 10.0.0.2 (simulé OK en test).
  5. status() liste les fonctions exposées.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

# Obligatoire : active le mode test (simule les commandes réseau sans exécuter)
os.environ["GAIA_TEST_MODE"] = "1"
os.environ["PYTHONPATH"] = ""

ROOT = Path(r"C:/Users/sangoku/Documents/Gaia-Opal-Work")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_diagnose():
    from modules import wifi_force_recovery as wfr
    d = wfr.diagnose_wifi()
    assert d["ok"] is True
    assert isinstance(d["interfaces"], list)
    assert isinstance(d["gateway"], str)
    assert isinstance(d["ping_ok"], bool)
    assert "details" in d


def test_force_reconnect_empty():
    from modules import wifi_force_recovery as wfr
    r = wfr.force_reconnect("")
    assert r["ok"] is False
    assert "interface" in r["error"].lower() or "non spécifiée" in r["error"]


def test_force_reconnect_simule_ok():
    from modules import wifi_force_recovery as wfr
    assert os.environ["GAIA_TEST_MODE"] == "1"
    r = wfr.force_reconnect("Ethernet")
    assert r["ok"] is True
    assert r["interface"] == "Ethernet"
    assert r["action"] == "disable+enable"


def test_bridge_rj45():
    from modules import wifi_force_recovery as wfr
    r = wfr.bridge_rj45("10.0.0.1", "10.0.0.2")
    # En mode test, les pings sont simulés OK
    if os.environ.get("GAIA_TEST_MODE") == "1":
        assert r["ok"] is True
        assert r["pc_ip"] == "10.0.0.1"
        assert r["minipc_ip"] == "10.0.0.2"
        assert r["pc_reachable"] is True
        assert r["minipc_reachable"] is True
    else:
        assert "ok" in r
        assert "details" in r


def test_status():
    from modules import wifi_force_recovery as wfr
    s = wfr.status()
    assert s["ok"] is True
    assert "wifi_force_recovery.py" == s["module"]
    for fn in ("diagnose_wifi", "force_reconnect", "reset_tcpip", "flush_dns", "set_dns", "bridge_rj45"):
        assert fn in s["functions"]


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
