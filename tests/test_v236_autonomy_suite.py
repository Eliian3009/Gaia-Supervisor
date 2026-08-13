"""
tests/test_v236_autonomy_suite.py — V236 : Suite autonomie IA.

Valide modules/autonomy_suite.py (GAIA_TEST_MODE=1 → simulation) :
  1. status() liste capabilities + trust local.
  2. loop_engineering_v2() → ok + rtoc + anti-stagnation.
  3. predictive_planner() → ok + predictions non vide.
  4. behavioral_companion() → ok + mood + suggestion.
  5. run_autonomy() → loop + companion + at.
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
    from modules import autonomy_suite as au
    s = au.status()
    assert s["ok"] is True
    assert s["module"] == "autonomy_suite.py"
    assert "loop_engineering_v2" in s["capabilities"]
    assert "local" in s["trust"]


def test_loop_engineering():
    from modules import autonomy_suite as au
    r = au.loop_engineering_v2("Test task", max_iter=3)
    assert r["ok"] is True
    assert "rtoc" in r
    assert isinstance(r["rtoc"], list)
    assert "stagnation_detected" in r


def test_predictive_planner():
    from modules import autonomy_suite as au
    r = au.predictive_planner([{"type": "wake"}])
    assert r["ok"] is True
    assert len(r["predictions"]) >= 1


def test_behavioral_companion():
    from modules import autonomy_suite as au
    r = au.behavioral_companion("fatigue")
    assert r["ok"] is True
    assert "mood" in r
    assert "suggestion" in r


def test_run_autonomy():
    from modules import autonomy_suite as au
    r = au.run_autonomy("Réviser V236", "focused")
    assert r["ok"] is True
    assert "loop" in r and "companion" in r
    assert "at" in r


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
