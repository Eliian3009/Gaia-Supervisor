"""
tests/test_v232_settings_hub.py — V232 : Paramètres unifiés (sync comptes).

Valide modules/settings_hub.py (GAIA_TEST_MODE=1 → simulation) :
  1. status() liste sections + trust encrypted.
  2. get_accounts() → accounts non vide + configured (bool).
  3. sync_account("google") → ok (délégué V225).
  4. get_network_status() → ok + mesh True.
  5. get_security_status() → ok + mfa_enabled + trust_level.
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
    from modules import settings_hub as sh
    s = sh.status()
    assert s["ok"] is True
    assert s["module"] == "settings_hub.py"
    assert "accounts" in s["sections"]
    assert "encrypted" in s["trust"]


def test_get_accounts():
    from modules import settings_hub as sh
    r = sh.get_accounts()
    assert r["ok"] is True
    assert len(r["accounts"]) >= 1
    assert "configured" in r["accounts"][0]


def test_sync_account():
    from modules import settings_hub as sh
    r = sh.sync_account("google")
    assert "ok" in r


def test_network_status():
    from modules import settings_hub as sh
    r = sh.get_network_status()
    assert r["ok"] is True
    assert r["mesh"] is True


def test_security_status():
    from modules import settings_hub as sh
    r = sh.get_security_status()
    assert r["ok"] is True
    assert "mfa_enabled" in r
    assert "trust_level" in r


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
