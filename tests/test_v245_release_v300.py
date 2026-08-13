"""
tests/test_v245_release_v300.py — V245 : Clôture V200→V300 (release finale).

Valide modules/release_v300.py (GAIA_TEST_MODE=1 → simulation) :
  1. status() → version 3.0.0-opal + phases.
  2. release_notes() → version + highlights non vide + trust.
  3. roadmap() → ok + phases + total_vols > 0.
  4. bilan() → modules_total > 20 + blocked 0.
  5. generate_release_doc() → Markdown avec titre + roadmap.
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
    from modules import release_v300 as rv
    s = rv.status()
    assert s["ok"] is True
    assert s["version"] == "3.0.0-opal"
    assert s["phases"] >= 3


def test_release_notes():
    from modules import release_v300 as rv
    r = rv.release_notes()
    assert r["version"] == "3.0.0-opal"
    assert len(r["highlights"]) >= 5
    assert "Trust=0" in r["trust"]


def test_roadmap():
    from modules import release_v300 as rv
    r = rv.roadmap()
    assert r["ok"] is True
    assert r["total_vols"] > 0
    assert len(r["phases"]) >= 3


def test_bilan():
    from modules import release_v300 as rv
    r = rv.bilan()
    assert r["ok"] is True
    assert r["modules_total"] > 20
    assert r["blocked"] == 0


def test_generate_doc():
    from modules import release_v300 as rv
    doc = rv.generate_release_doc()
    assert "# 🚀 GAIA-Opal v3.0.0-opal" in doc
    assert "Roadmap V200→V300" in doc
    assert "V201" in doc


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
