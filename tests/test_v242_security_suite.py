"""
tests/test_v242_security_suite.py — V242 : Suite sécurité renforcée.

Valide modules/security_suite.py (GAIA_TEST_MODE=1 → simulation) :
  1. status() liste capabilities + trust local.
  2. pentest() simulé → ok + score 100.
  3. rgpd_export() → ok + export_path.
  4. sandbox_verify() → ok + verified.
  5. run_security_suite() → pentest + rgpd + sandbox + vault + recovery + audit.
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
    from modules import security_suite as ss
    s = ss.status()
    assert s["ok"] is True
    assert s["module"] == "security_suite.py"
    assert "pentest" in s["capabilities"]
    assert "local" in s["trust"]


def test_pentest():
    from modules import security_suite as ss
    r = ss.pentest()
    assert r["ok"] is True
    assert r["score"] == 100


def test_rgpd_export():
    from modules import security_suite as ss
    r = ss.rgpd_export("demo")
    assert r["ok"] is True
    assert "export_path" in r


def test_sandbox_verify():
    from modules import security_suite as ss
    r = ss.sandbox_verify("plugin_x")
    assert r["ok"] is True
    assert r["verified"] is True


def test_run_suite():
    from modules import security_suite as ss
    r = ss.run_security_suite()
    assert r["ok"] is True
    assert "pentest" in r and "rgpd" in r and "sandbox" in r
    assert "vault" in r and "recovery" in r and "audit" in r
    assert "at" in r


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
