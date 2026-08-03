"""Régression : le serveur web :8001 ne démarre plus sans escape."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_supervisor_main_refuses_without_allow_web():
    env = {**os.environ, "PYTHONPATH": str(ROOT)}
    env.pop("GAIA_ALLOW_WEB", None)
    r = subprocess.run(
        [sys.executable, str(ROOT / "supervisor.py")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        env=env,
        timeout=30,
    )
    assert r.returncode == 2
    out = (r.stdout or "") + (r.stderr or "")
    assert "désactivé" in out or "desactive" in out.lower() or ":8001" in out


def test_smoke_test_refuses():
    r = subprocess.run(
        [sys.executable, str(ROOT / "smoke_test.py")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert r.returncode == 2


def test_gaia_app_refuses_without_allow_web():
    env = {**os.environ, "PYTHONPATH": str(ROOT), "QT_QPA_PLATFORM": "offscreen"}
    env.pop("GAIA_ALLOW_WEB", None)
    r = subprocess.run(
        [sys.executable, str(ROOT / "gaia_app.py")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        env=env,
        timeout=30,
    )
    assert r.returncode == 2
