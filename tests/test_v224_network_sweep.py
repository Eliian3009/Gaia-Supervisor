"""
tests/test_v224_network_sweep.py — V224 : Scan réseau avancé.

Valide core/network_sweep.py (GAIA_TEST_MODE=1 → simulation sans vrai scan) :
  1. status() liste les ports + réseaux autorisés.
  2. _is_local_network() accepte 10.0.0.x, 127.0.0.1, refuse un réseau public.
  3. scan_host("10.0.0.1") → alive=True, ports 11434+8001 ouverts.
  4. sweep_network("10.0.0.0/24") → rapport avec 2 hosts actifs (PC + Mini-PC).
  5. sweep_network refuse un réseau public (Trust=0).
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
    from core import network_sweep as ns
    s = ns.status()
    assert s["ok"] is True
    assert "network_sweep.py" == s["module"]
    assert isinstance(s["ports"], list)
    assert 11434 in s["ports"]  # Ollama
    assert 3389 in s["dangerous"]  # RDP


def test_is_local_network():
    from core import network_sweep as ns
    assert ns._is_local_network("10.0.0.1") is True
    assert ns._is_local_network("127.0.0.1") is True
    assert ns._is_local_network("192.168.1.1") is True  # privé
    # Refus réseau public (ex: 8.8.8.8)
    assert ns._is_local_network("8.8.8.8") is False


def test_scan_host():
    from core import network_sweep as ns
    h = ns.scan_host("10.0.0.1")
    assert h.alive is True
    assert 11434 in h.open_ports  # Ollama
    assert 8001 in h.open_ports   # Gaia-Opal
    assert h.services[11434] == "Ollama API"


def test_sweep_network():
    from core import network_sweep as ns
    r = ns.sweep_network("10.0.0.0/24")
    assert r["ok"] is True
    assert r["active"] >= 2  # PC + Mini-PC simulés
    # En mode test : limité à 2 IPs (PC + Mini-PC) pour vitesse
    if os.environ.get("GAIA_TEST_MODE") == "1":
        assert r["scanned"] == 2
    else:
        assert r["scanned"] == 254
    # Vérifie qu'un host a bien Ollama
    all_open = []
    for h in r["hosts"]:
        all_open.extend(h["open_ports"])
    assert 11434 in all_open  # Ollama présent


def test_sweep_refuse_reseau_public():
    from core import network_sweep as ns
    r = ns.sweep_network("8.8.8.0/24")
    assert r["ok"] is False
    assert r["code"] == "not_local_network"


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
