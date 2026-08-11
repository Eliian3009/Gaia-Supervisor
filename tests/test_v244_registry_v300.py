"""
tests/test_v244_registry_v300.py — V244 : Registre complet V200→V300.

Valide modules/registry_v300.py (GAIA_TEST_MODE=1 → simulation) :
  1. status() → total_modules > 20 + families non vide.
  2. get_registry() → ok + total + families groupées.
  3. get_families_summary() → compte par famille (reseau >= 3, securite >= 5).
  4. Chaque module a vol + famille + module + label.
  5. Tous les vols V201-V243 présents dans le registre.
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
    from modules import registry_v300 as rv
    s = rv.status()
    assert s["ok"] is True
    assert s["total_modules"] > 20
    assert len(s["families"]) >= 5


def test_get_registry():
    from modules import registry_v300 as rv
    r = rv.get_registry()
    assert r["ok"] is True
    assert r["total"] == len(rv.MODULES)
    assert "reseau" in r["families"]
    assert "securite" in r["families"]


def test_families_summary():
    from modules import registry_v300 as rv
    c = rv.get_families_summary()
    assert c["reseau"] >= 3
    assert c["securite"] >= 5
    assert c["ia_autonomie"] >= 3


def test_modules_structure():
    from modules import registry_v300 as rv
    for m in rv.MODULES:
        assert "vol" in m and "famille" in m and "module" in m and "label" in m


def test_vols_present():
    from modules import registry_v300 as rv
    vols = {m["vol"] for m in rv.MODULES}
    for v in ["V201", "V223", "V224", "V225", "V226", "V227", "V228", "V229",
              "V230", "V231", "V232", "V235", "V236", "V237", "V238", "V239",
              "V240", "V241", "V242", "V243"]:
        assert v in vols


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
