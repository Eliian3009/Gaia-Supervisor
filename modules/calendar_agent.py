"""Outils agenda calendrier (stockage local + sync Google Calendar)."""

from __future__ import annotations

from datetime import date
from typing import Any

from modules import calendar_store


def calendar_list(
    year: int | None = None,
    month: int | None = None,
    day: int | None = None,
) -> dict[str, Any]:
    events = calendar_store.list_events(year=year, month=month, day=day)
    return {"ok": True, "events": events, "count": len(events)}


def calendar_get(event_id: str) -> dict[str, Any]:
    ev = calendar_store.get_event(event_id)
    if not ev:
        return {"ok": False, "error": "événement introuvable"}
    return {"ok": True, "event": ev}


def calendar_add(
    title: str,
    event_date: str | None = None,
    start_time: str = "09:00",
    end_time: str = "10:00",
    description: str = "",
    location: str = "",
    push_google: bool = False,
) -> dict[str, Any]:
    if not (title or "").strip():
        return {"ok": False, "error": "titre requis"}
    d = event_date or date.today().isoformat()
    ev = calendar_store.add_event(
        title=title.strip(),
        event_date=d,
        start_time=start_time,
        end_time=end_time,
        description=description,
        location=location,
    )
    if push_google:
        try:
            from modules import google_calendar

            google_calendar.push_event(ev["id"])
            ev = calendar_store.get_event(ev["id"]) or ev
        except Exception as exc:
            return {"ok": True, "event": ev, "google_warning": str(exc)}
    return {"ok": True, "event": ev}


def calendar_update(event_id: str, **fields: Any) -> dict[str, Any]:
    ev = calendar_store.update_event(event_id, **fields)
    if not ev:
        return {"ok": False, "error": "événement introuvable"}
    return {"ok": True, "event": ev}


def calendar_delete(event_id: str, remove_google: bool = False) -> dict[str, Any]:
    if remove_google:
        try:
            from modules import google_calendar

            google_calendar.delete_google_event(event_id)
        except Exception:
            pass
    ok = calendar_store.delete_event(event_id)
    if not ok:
        return {"ok": False, "error": "événement introuvable"}
    return {"ok": True, "deleted": event_id}


def calendar_month_grid(year: int | None = None, month: int | None = None) -> dict[str, Any]:
    today = date.today()
    y = year or today.year
    m = month or today.month
    grid = calendar_store.month_grid(y, m)
    return {
        "ok": True,
        "year": y,
        "month": m,
        "grid": [[d.isoformat() if d else None for d in row] for row in grid],
    }


def calendar_sync_pull(year: int | None = None, month: int | None = None) -> dict[str, Any]:
    try:
        from modules import google_calendar

        return google_calendar.sync_pull(month=month, year=year)
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def calendar_sync_push() -> dict[str, Any]:
    try:
        from modules import google_calendar

        return google_calendar.sync_push_unsynced()
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def calendar_push_event(event_id: str) -> dict[str, Any]:
    try:
        from modules import google_calendar

        ev = google_calendar.push_event(event_id)
        return {"ok": True, "event": ev}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
