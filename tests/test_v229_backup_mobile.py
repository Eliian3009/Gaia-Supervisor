"""
tests/test_v229_backup_mobile.py — V229 : Backup mobile (iPhone ↔ Mesh).

Valide modules/backup_mobile.py (GAIA_TEST_MODE=1 → simulation) :
  1. status() liste backup_dir + encryption AES-256-GCM.
  2. create_backup() → ok + path + size + hash.
  3. list_backups() → count >= 1 après création.
  4. restore_backup() → ok + snapshot déchiffré.
  5. _backup_dir() crée le dossier si absent.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ["GAIA_TEST_MODE"] = "1"
os.environ["PYTHONPATH"] = ""
os.environ["GAIA_BASE"] = "C:/Users/sangoku/Documents/Gaia-Opal-Work/.tmp_test_backup"

ROOT = Path(r"C:/Users/sangoku/Documents/Gaia-Opal-Work")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, f"{ROOT}/core")


def test_status():
    from modules import backup_mobile as bm
    s = bm.status()
    assert s["ok"] is True
    assert s["module"] == "backup_mobile.py"
    assert "AES-256-GCM" in s["encryption"]


def test_create_backup():
    from modules import backup_mobile as bm
    r = bm.create_backup({"presence": True, "docs": ["x.txt"]})
    assert r["ok"] is True
    assert "path" in r
    assert r["size"] > 0
    assert len(r["hash"]) == 64


def test_list_backups():
    from modules import backup_mobile as bm
    bm.create_backup({"a": 1})
    r = bm.list_backups()
    assert r["ok"] is True
    assert r["count"] >= 1


def test_restore_backup():
    from modules import backup_mobile as bm
    b = bm.create_backup({"presence": True, "doc": "test"})
    name = Path(b["path"]).name
    r = bm.restore_backup(name)
    assert r["ok"] is True
    assert r["snapshot"]["presence"] is True


def test_backup_dir():
    from modules import backup_mobile as bm
    d = bm._backup_dir()
    assert d.exists()


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
