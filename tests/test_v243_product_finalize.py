"""
tests/test_v243_product_finalize.py — V243 : Finalisation produits.

Valide modules/product_finalize.py (GAIA_TEST_MODE=1 → simulation) :
  1. status() liste deliverables + trust local.
  2. kiosk_mode(True) → ok + kiosk True.
  3. build_native_app("android") → ok + artifact .apk.
  4. build_unified() → ok + version 3.0.0-opal + artifacts.
  5. release_v3() → ok + version + components + at.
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
    from modules import product_finalize as pf
    s = pf.status()
    assert s["ok"] is True
    assert s["module"] == "product_finalize.py"
    assert "kiosk" in s["deliverables"]
    assert "release_v3" in s["deliverables"]


def test_kiosk_mode():
    from modules import product_finalize as pf
    r = pf.kiosk_mode(True)
    assert r["ok"] is True
    assert r["kiosk"] is True


def test_build_native():
    from modules import product_finalize as pf
    r = pf.build_native_app("android")
    assert r["ok"] is True
    assert r["artifact"].endswith(".apk")


def test_build_unified():
    from modules import product_finalize as pf
    r = pf.build_unified()
    assert r["ok"] is True
    assert r["version"] == "3.0.0-opal"
    assert len(r["artifacts"]) >= 1


def test_release_v3():
    from modules import product_finalize as pf
    r = pf.release_v3()
    assert r["ok"] is True
    assert r["version"] == "3.0.0-opal"
    assert "components" in r
    assert "at" in r


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
