"""
tests/test_v225_sync_agenda.py — V225 : Synchronisation agenda/contacts.

Valide modules/sync_agenda.py :
  1. status() retourne ok + module + platform.
  2. calendar_events() (simulé) → clé count + events + sync_at.
  3. contacts() → clé count + contacts (max 50).
  4. sync() → fusionne agenda + contacts + audit.
  5. _outlook_com_available() → bool (True si win32com dispo).
"""
from __future__ import annotations
import os, sys, json
from pathlib import Path
ROOT = Path(r"C:/Users/sangoku/Documents/Gaia-Opal-Work")
sys.path.insert(0, str(ROOT)); sys.path.insert(0, f"{ROOT}/core")

def test_status():
    from modules import sync_agenda as sa
    s = sa.status()
    assert s["ok"] is True
    assert s["module"] == "sync_agenda.py"
    assert isinstance(s["platform"], str)

def test_calendar_events():
    from modules import sync_agenda as sa
    r = sa.calendar_events(days=3)
    assert r["ok"] is True
    assert "count" in r
    assert "events" in r
    assert "sync_at" in r
    assert isinstance(r["events"], list)

def test_contacts():
    from modules import sync_agenda as sa
    r = sa.contacts()
    assert r["ok"] is True
    assert "count" in r
    assert "contacts" in r
    assert len(r["contacts"]) <= 50

def test_sync():
    from modules import sync_agenda as sa
    r = sa.sync()
    assert r["ok"] is True
    assert "calendar" in r
    assert "contacts" in r
    assert "sync_at" in r

def test_outlook_available():
    from modules import sync_agenda as sa
    r = sa._outlook_com_available()
    assert isinstance(r, bool)

if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
