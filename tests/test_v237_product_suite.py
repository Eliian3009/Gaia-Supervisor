"""
tests/test_v237_product_suite.py — V237 : Suite produits finaux.

Valide modules/product_suite.py (GAIA_TEST_MODE=1 → simulation) :
  1. status() liste components + trust local.
  2. build_pwa() → ok + pwa + features.
  3. api_gateway() → ok + version + endpoints.
  4. generate_docs() → ok + doc + sections.
  5. release_v3() → ok + version 3.0.0-opal + components.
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
    from modules import product_suite as ps
    s = ps.status()
    assert s["ok"] is True
    assert s["module"] == "product_suite.py"
    assert "pwa" in s["components"]
    assert "release" in s["components"]


def test_build_pwa():
    from modules import product_suite as ps
    r = ps.build_pwa()
    assert r["ok"] is True
    assert "pwa" in r
    assert isinstance(r["features"], list)


def test_api_gateway():
    from modules import product_suite as ps
    r = ps.api_gateway()
    assert r["ok"] is True
    assert r["version"] == "v2"
    assert len(r["endpoints"]) >= 1


def test_generate_docs():
    from modules import product_suite as ps
    r = ps.generate_docs()
    assert r["ok"] is True
    assert "doc" in r


def test_release_v3():
    from modules import product_suite as ps
    r = ps.release_v3()
    assert r["ok"] is True
    assert r["version"] == "3.0.0-opal"
    assert "components" in r
    assert "at" in r


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
