"""Synchronisation comptes — métadonnées OAuth et services."""
from __future__ import annotations

from typing import Any

SERVICES = (
    {"id": "google", "label": "Google (Gmail + Calendrier)", "scopes": "gmail, calendar"},
    {"id": "microsoft", "label": "Microsoft (Outlook + Office 365)", "scopes": "mail, calendar, contacts"},
)


def status() -> dict[str, Any]:
    try:
        import oauth_qr as oq
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
    st = oq.status()
    providers = st.get("providers") or {}
    accounts = []
    for svc in SERVICES:
        pid = svc["id"]
        p = providers.get(pid, {})
        accounts.append(
            {
                **svc,
                "configured": bool(p.get("configured")),
                "connected": bool(p.get("connected")),
            }
        )
    return {"ok": True, "accounts": accounts, "ui_enabled": st.get("ui_enabled")}


def sync_metadata(service: str = "all") -> dict[str, Any]:
    """Déclenche une sync métadonnées (état comptes + pull calendrier si Google)."""
    out: dict[str, Any] = {"ok": True, "results": []}
    if service in ("all", "google"):
        try:
            from modules import google_calendar

            r = google_calendar.sync_pull()
            out["results"].append({"service": "google_calendar", **r})
        except Exception as exc:
            out["results"].append({"service": "google_calendar", "ok": False, "error": str(exc)})
    if service in ("all", "microsoft"):
        try:
            import oauth_graph as og

            out["results"].append({"service": "microsoft_graph", **og.status()})
        except Exception as exc:
            out["results"].append({"service": "microsoft_graph", "ok": False, "error": str(exc)})
    return out
