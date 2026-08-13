"""Synchronisation Google Calendar via OAuth existant."""

from __future__ import annotations

import logging
from datetime import date, datetime, timedelta
from typing import Any
from urllib.parse import urlencode

import requests

from modules import calendar_store
from modules.oauth_qr import get_access_token, refresh_access_token

logger = logging.getLogger(__name__)

CALENDAR_SCOPE = "https://www.googleapis.com/auth/calendar"
API_BASE = "https://www.googleapis.com/calendar/v3"


class GoogleCalendarError(Exception):
    pass


def _headers() -> dict[str, str]:
    token = get_access_token("google")
    if not token:
        refreshed = refresh_access_token("google")
        token = refreshed.get("access_token") if refreshed else None
    if not token:
        raise GoogleCalendarError(
            "Compte Google non connecté. Ouvrez Mail → Connexion Google."
        )
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


def _request(method: str, path: str, **kwargs: Any) -> Any:
    url = f"{API_BASE}{path}"
    try:
        resp = requests.request(method, url, headers=_headers(), timeout=30, **kwargs)
    except requests.RequestException as exc:
        raise GoogleCalendarError(f"Réseau : {exc}") from exc
    if resp.status_code == 401:
        refreshed = refresh_access_token("google")
        if refreshed:
            kwargs.setdefault("headers", {})
            kwargs["headers"] = _headers()
            resp = requests.request(method, url, headers=_headers(), timeout=30, **kwargs)
    if resp.status_code >= 400:
        try:
            detail = resp.json()
        except Exception:
            detail = resp.text
        raise GoogleCalendarError(f"API Calendar {resp.status_code}: {detail}")
    if resp.status_code == 204 or not resp.content:
        return None
    return resp.json()


def list_calendars() -> list[dict[str, Any]]:
    data = _request("GET", "/users/me/calendarList")
    return data.get("items", []) if data else []


def pull_events(
    *,
    time_min: date | None = None,
    time_max: date | None = None,
    calendar_id: str = "primary",
) -> list[dict[str, Any]]:
    """Télécharge les événements Google et les fusionne localement."""
    if time_min is None:
        time_min = date.today().replace(day=1) - timedelta(days=7)
    if time_max is None:
        time_max = time_min + timedelta(days=62)

    params = urlencode(
        {
            "timeMin": datetime.combine(time_min, datetime.min.time()).isoformat() + "Z",
            "timeMax": datetime.combine(time_max, datetime.max.time()).isoformat() + "Z",
            "singleEvents": "true",
            "orderBy": "startTime",
            "maxResults": 250,
        }
    )
    data = _request("GET", f"/calendars/{calendar_id}/events?{params}")
    items = data.get("items", []) if data else []
    merged = []
    for item in items:
        if item.get("status") == "cancelled":
            continue
        merged.append(calendar_store.upsert_from_google(item))
    return merged


def _local_to_google_body(ev: dict[str, Any]) -> dict[str, Any]:
    body: dict[str, Any] = {
        "summary": ev["title"],
        "description": ev.get("description") or "",
        "location": ev.get("location") or "",
    }
    d = ev["date"]
    st = ev.get("start_time", "09:00")
    et = ev.get("end_time", "10:00")
    if st == "00:00" and et == "23:59":
        body["start"] = {"date": d}
        end_d = (datetime.strptime(d, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
        body["end"] = {"date": end_d}
    else:
        body["start"] = {"dateTime": f"{d}T{st}:00", "timeZone": "Europe/Paris"}
        body["end"] = {"dateTime": f"{d}T{et}:00", "timeZone": "Europe/Paris"}
    return body


def push_event(event_id: str, calendar_id: str = "primary") -> dict[str, Any]:
    """Crée ou met à jour un événement local sur Google Calendar."""
    ev = calendar_store.get_event(event_id)
    if not ev:
        raise GoogleCalendarError(f"Événement introuvable : {event_id}")

    body = _local_to_google_body(ev)
    if ev.get("google_id"):
        data = _request(
            "PUT",
            f"/calendars/{calendar_id}/events/{ev['google_id']}",
            json=body,
        )
    else:
        data = _request("POST", f"/calendars/{calendar_id}/events", json=body)

    gid = data.get("id") if data else None
    if gid:
        calendar_store.update_event(event_id, google_id=gid, source="google")
        ev = calendar_store.get_event(event_id) or ev
    return ev


def delete_google_event(event_id: str, calendar_id: str = "primary") -> bool:
    ev = calendar_store.get_event(event_id)
    if not ev or not ev.get("google_id"):
        return False
    try:
        _request("DELETE", f"/calendars/{calendar_id}/events/{ev['google_id']}")
    except GoogleCalendarError as exc:
        if "404" not in str(exc):
            raise
    return True


def sync_pull(month: int | None = None, year: int | None = None) -> dict[str, Any]:
    today = date.today()
    y = year or today.year
    m = month or today.month
    first = date(y, m, 1)
    if m == 12:
        last = date(y + 1, 1, 1) - timedelta(days=1)
    else:
        last = date(y, m + 1, 1) - timedelta(days=1)
    events = pull_events(time_min=first - timedelta(days=7), time_max=last + timedelta(days=7))
    return {"ok": True, "count": len(events), "events": events}


def sync_push_unsynced(calendar_id: str = "primary") -> dict[str, Any]:
    pushed = []
    for ev in calendar_store.list_events():
        if ev.get("source") == "local" or not ev.get("google_id"):
            try:
                push_event(ev["id"], calendar_id=calendar_id)
                pushed.append(ev["id"])
            except GoogleCalendarError as exc:
                logger.warning("push %s: %s", ev["id"], exc)
    return {"ok": True, "pushed": len(pushed), "ids": pushed}
