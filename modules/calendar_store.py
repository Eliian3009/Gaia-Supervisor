"""Stockage local des événements calendrier (dates, heures, sync Google)."""

from __future__ import annotations

import json
import uuid
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

import gaia_common as gc

GAIA_BASE = gc.GAIA_BASE

CALENDAR_DIR = GAIA_BASE / "agenda"
EVENTS_FILE = CALENDAR_DIR / "events.json"
LEGACY_FILE = CALENDAR_DIR / "agenda.json"


def _ensure_dir() -> None:
    CALENDAR_DIR.mkdir(parents=True, exist_ok=True)


def _load_raw() -> dict[str, Any]:
    _ensure_dir()
    if EVENTS_FILE.exists():
        try:
            return json.loads(EVENTS_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return {"events": [], "version": 1}


def _save_raw(data: dict[str, Any]) -> None:
    _ensure_dir()
    EVENTS_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def _migrate_legacy() -> None:
    """Importe agenda.json (sans dates) vers events.json."""
    if not LEGACY_FILE.exists() or EVENTS_FILE.exists():
        return
    try:
        legacy = json.loads(LEGACY_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return
    today = date.today().isoformat()
    events = []
    for item in legacy.get("events", []):
        if not isinstance(item, dict):
            continue
        events.append(
            {
                "id": item.get("id") or str(uuid.uuid4())[:8],
                "title": item.get("title", "Sans titre"),
                "date": today,
                "start_time": "09:00",
                "end_time": "10:00",
                "description": item.get("description", ""),
                "location": "",
                "google_id": None,
                "source": "legacy",
                "created_at": item.get("created_at", datetime.now().isoformat()),
            }
        )
    _save_raw({"events": events, "version": 1})


def _normalize_event(raw: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": str(raw.get("id") or uuid.uuid4().hex[:8]),
        "title": str(raw.get("title") or "Sans titre").strip() or "Sans titre",
        "date": str(raw.get("date") or date.today().isoformat())[:10],
        "start_time": str(raw.get("start_time") or "09:00")[:5],
        "end_time": str(raw.get("end_time") or "10:00")[:5],
        "description": str(raw.get("description") or ""),
        "location": str(raw.get("location") or ""),
        "google_id": raw.get("google_id"),
        "source": raw.get("source") or "local",
        "created_at": raw.get("created_at") or datetime.now().isoformat(),
        "updated_at": raw.get("updated_at"),
    }


def list_events(
    *,
    year: int | None = None,
    month: int | None = None,
    day: int | None = None,
) -> list[dict[str, Any]]:
    _migrate_legacy()
    events = [_normalize_event(e) for e in _load_raw().get("events", [])]
    if year is not None and month is not None:
        prefix = f"{year:04d}-{month:02d}"
        if day is not None:
            prefix = f"{prefix}-{day:02d}"
        events = [e for e in events if e["date"].startswith(prefix)]
    events.sort(key=lambda e: (e["date"], e["start_time"]))
    return events


def get_event(event_id: str) -> dict[str, Any] | None:
    for e in list_events():
        if e["id"] == event_id:
            return e
    return None


def add_event(
    title: str,
    event_date: str,
    start_time: str = "09:00",
    end_time: str = "10:00",
    description: str = "",
    location: str = "",
    google_id: str | None = None,
    source: str = "local",
) -> dict[str, Any]:
    _migrate_legacy()
    data = _load_raw()
    ev = _normalize_event(
        {
            "id": uuid.uuid4().hex[:8],
            "title": title,
            "date": event_date,
            "start_time": start_time,
            "end_time": end_time,
            "description": description,
            "location": location,
            "google_id": google_id,
            "source": source,
        }
    )
    data.setdefault("events", []).append(ev)
    _save_raw(data)
    return ev


def update_event(event_id: str, **fields: Any) -> dict[str, Any] | None:
    _migrate_legacy()
    data = _load_raw()
    for i, ev in enumerate(data.get("events", [])):
        if str(ev.get("id")) != event_id:
            continue
        merged = {**ev, **fields, "id": event_id}
        merged["updated_at"] = datetime.now().isoformat()
        data["events"][i] = _normalize_event(merged)
        _save_raw(data)
        return data["events"][i]
    return None


def delete_event(event_id: str) -> bool:
    _migrate_legacy()
    data = _load_raw()
    before = len(data.get("events", []))
    data["events"] = [e for e in data.get("events", []) if str(e.get("id")) != event_id]
    if len(data["events"]) == before:
        return False
    _save_raw(data)
    return True


def upsert_from_google(gcal_event: dict[str, Any]) -> dict[str, Any]:
    """Fusionne un événement Google Calendar dans le stockage local."""
    gid = gcal_event.get("id")
    if not gid:
        raise ValueError("google event missing id")

    start = gcal_event.get("start", {})
    end = gcal_event.get("end", {})
    if "dateTime" in start:
        dt_start = datetime.fromisoformat(start["dateTime"].replace("Z", "+00:00"))
        dt_end = datetime.fromisoformat(end.get("dateTime", start["dateTime"]).replace("Z", "+00:00"))
        event_date = dt_start.date().isoformat()
        start_time = dt_start.strftime("%H:%M")
        end_time = dt_end.strftime("%H:%M")
    else:
        event_date = start.get("date", date.today().isoformat())
        start_time = "00:00"
        end_time = "23:59"

    title = gcal_event.get("summary") or "(Sans titre)"
    description = gcal_event.get("description") or ""
    location = gcal_event.get("location") or ""

    data = _load_raw()
    for i, ev in enumerate(data.get("events", [])):
        if ev.get("google_id") == gid:
            updated = _normalize_event(
                {
                    **ev,
                    "title": title,
                    "date": event_date,
                    "start_time": start_time,
                    "end_time": end_time,
                    "description": description,
                    "location": location,
                    "source": "google",
                    "updated_at": datetime.now().isoformat(),
                }
            )
            data["events"][i] = updated
            _save_raw(data)
            return updated

    return add_event(
        title=title,
        event_date=event_date,
        start_time=start_time,
        end_time=end_time,
        description=description,
        location=location,
        google_id=gid,
        source="google",
    )


def month_grid(year: int, month: int) -> list[list[date | None]]:
    """Grille 6×7 pour affichage calendrier (lundi = première colonne)."""
    first = date(year, month, 1)
    # Lundi=0 … Dimanche=6
    start_offset = first.weekday()
    if month == 12:
        next_month = date(year + 1, 1, 1)
    else:
        next_month = date(year, month + 1, 1)
    days_in_month = (next_month - timedelta(days=1)).day

    cells: list[date | None] = [None] * start_offset
    for d in range(1, days_in_month + 1):
        cells.append(date(year, month, d))
    while len(cells) % 7 != 0:
        cells.append(None)
    while len(cells) < 42:
        cells.append(None)

    rows = []
    for r in range(0, len(cells), 7):
        rows.append(cells[r : r + 7])
    return rows[:6]


def events_for_date(d: date) -> list[dict[str, Any]]:
    return list_events(year=d.year, month=d.month, day=d.day)
