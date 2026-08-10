"""Tests calendrier local + outils calendar_agent."""
from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(ROOT / "modules"))

import bootstrap  # noqa: F401


def test_calendar_store_crud(tmp_path, monkeypatch):
    from modules import calendar_store as cs

    monkeypatch.setattr(cs, "EVENTS_FILE", tmp_path / "events.json")
    monkeypatch.setattr(cs, "LEGACY_FILE", tmp_path / "agenda.json")
    monkeypatch.setattr(cs, "CALENDAR_DIR", tmp_path)

    ev = cs.add_event("Réunion", "2026-08-15", "10:00", "11:00", description="Test")
    assert ev["title"] == "Réunion"
    assert ev["date"] == "2026-08-15"

    listed = cs.list_events(year=2026, month=8, day=15)
    assert len(listed) == 1

    updated = cs.update_event(ev["id"], title="Réunion modifiée")
    assert updated["title"] == "Réunion modifiée"

    assert cs.delete_event(ev["id"]) is True
    assert cs.list_events(year=2026, month=8, day=15) == []


def test_month_grid_shape():
    from modules import calendar_store as cs

    grid = cs.month_grid(2026, 8)
    assert len(grid) == 6
    assert all(len(row) == 7 for row in grid)
    # 1er août 2026 = samedi → 5 cellules vides avant le 1
    assert grid[0][5] == date(2026, 8, 1)


def test_calendar_format_classic_table():
    from apps.agenda.calendar_format import build_month_table, table_to_ascii

    table = build_month_table(2026, 8, today=date(2026, 8, 10))
    assert table.row_count == 6
    assert table.col_count == 7
    assert table.title == "Août 2026"
    # Grille classique : inclut jours juillet/août/septembre
    flat = [c for week in table.weeks for c in week]
    assert len(flat) == 42
    assert any(c.date.month == 7 and not c.in_month for c in flat)
    assert any(c.in_month and c.day == 1 for c in flat)
    assert any(c.is_today for c in flat)
    ascii_txt = table_to_ascii(table)
    assert "Août 2026" in ascii_txt
    assert "Lun" in ascii_txt


def test_calendar_agent_tools(tmp_path, monkeypatch):
    from modules import calendar_agent as ca
    from modules import calendar_store as cs

    monkeypatch.setattr(cs, "EVENTS_FILE", tmp_path / "events.json")
    monkeypatch.setattr(cs, "LEGACY_FILE", tmp_path / "agenda.json")
    monkeypatch.setattr(cs, "CALENDAR_DIR", tmp_path)

    out = ca.calendar_add("Dentiste", event_date="2026-09-01")
    assert out["ok"] is True
    assert out["event"]["title"] == "Dentiste"

    lst = ca.calendar_list(year=2026, month=9)
    assert lst["count"] == 1

    grid = ca.calendar_month_grid(year=2026, month=9)
    assert grid["ok"] is True
    assert len(grid["grid"]) == 6


def test_oauth_google_has_calendar_scope():
    import oauth_qr as oq

    scope = oq.PROVIDERS["google"]["scope"]
    assert "calendar" in scope


def test_calendar_fallback_registry():
    from apps.base import _resolve_fallback

    assert _resolve_fallback("calendar_list") == ("calendar_agent", "calendar_list")
    assert _resolve_fallback("calendar_sync_pull") == ("calendar_agent", "calendar_sync_pull")
