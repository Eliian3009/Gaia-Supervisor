"""
tests/test_v235_security_audit.py — V235 : Audit sécurité continu.

Valide core/security_audit.py (GAIA_TEST_MODE=1 → simulation) :
  1. status() liste checks + trust encrypted.
  2. scan_hardcoded_secrets() → findings (list) + count.
  3. scan_open_ports() → ok + danger_ports (list).
  4. verify_backup_integrity() → ok + backups count.
  5. run_audit() → score + ports + secrets + backups + at.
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
    from core import security_audit as sa
    s = sa.status()
    assert s["ok"] is True
    assert s["module"] == "security_audit.py"
    assert "ports" in s["checks"]
    assert "secrets" in s["checks"]


def test_scan_secrets():
    from core import security_audit as sa
    r = sa.scan_hardcoded_secrets()
    assert r["ok"] is True
    assert isinstance(r["findings"], list)
    assert "count" in r


def test_scan_ports():
    from core import security_audit as sa
    r = sa.scan_open_ports()
    assert "ok" in r
    assert "danger_ports" in r


def test_backup_integrity():
    from core import security_audit as sa
    r = sa.verify_backup_integrity()
    assert "ok" in r
    assert "backups" in r


def test_run_audit():
    from core import security_audit as sa
    r = sa.run_audit()
    assert r["ok"] is True
    assert 0 <= r["score"] <= 100
    assert "ports" in r and "secrets" in r and "backups" in r
    assert "at" in r


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
