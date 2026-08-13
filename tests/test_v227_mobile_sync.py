"""
tests/test_v227_mobile_sync.py — V227 : Synchronisation mobile (iPhone ↔ Mesh).

Valide modules/mobile_sync.py (GAIA_TEST_MODE=1 → simulation) :
  1. status() liste mobile_dir + mesh_nodes.
  2. sync_presence() retourne iphone_ip + present (bool).
  3. sync_documents() simulé → synced >= 1 + mode "sim".
  4. sync_all() fusionne presence + documents + agenda.
  5. _mobile_dir() crée le dossier si absent.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ["GAIA_TEST_MODE"] = "1"
os.environ["PYTHONPATH"] = ""
os.environ["GAIA_BASE"] = "C:/Users/sangoku/Documents/Gaia-Opal-Work/.tmp_test_mobile"

ROOT = Path(r"C:/Users/sangoku/Documents/Gaia-Opal-Work")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, f"{ROOT}/core")


def test_status():
    from modules import mobile_sync as ms
    s = ms.status()
    assert s["ok"] is True
    assert s["module"] == "mobile_sync.py"
    assert isinstance(s["mesh_nodes"], list)
    assert len(s["mesh_nodes"]) >= 1


def test_sync_presence():
    from modules import mobile_sync as ms
    r = ms.sync_presence()
    assert r["ok"] is True
    assert "iphone_ip" in r
    assert isinstance(r["present"], bool)


def test_sync_documents():
    from modules import mobile_sync as ms
    r = ms.sync_documents()
    assert r["ok"] is True
    assert r["synced"] >= 1
    assert r["mode"] == "sim"


def test_sync_all():
    from modules import mobile_sync as ms
    r = ms.sync_all()
    assert "presence" in r
    assert "documents" in r
    assert "agenda" in r
    assert "at" in r


def test_mobile_dir():
    from modules import mobile_sync as ms
    d = ms._mobile_dir()
    assert d.exists()
    assert d.is_dir()


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
