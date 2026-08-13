"""Contacts locaux (quotidien) — stockage JSON."""
from __future__ import annotations

import json
import uuid
from datetime import datetime
from pathlib import Path

import gaia_common as gc

CONTACTS_DIR = gc.GAIA_BASE / "contacts"
CONTACTS_FILE = CONTACTS_DIR / "contacts.json"


def _load() -> dict:
    if CONTACTS_FILE.exists():
        try:
            return json.loads(CONTACTS_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return {"contacts": [], "version": 1}


def _save(data: dict) -> None:
    CONTACTS_DIR.mkdir(parents=True, exist_ok=True)
    CONTACTS_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def list_contacts() -> list[dict]:
    items = _load().get("contacts", [])
    return sorted(items, key=lambda c: (c.get("name") or "").lower())


def add_contact(name: str, email: str = "", phone: str = "", org: str = "") -> dict:
    name = (name or "").strip()[:120]
    if not name:
        raise ValueError("nom requis")
    contact = {
        "id": uuid.uuid4().hex[:8],
        "name": name,
        "email": (email or "").strip()[:200],
        "phone": (phone or "").strip()[:40],
        "org": (org or "").strip()[:120],
        "source": "local",
        "created_at": datetime.now().isoformat(),
    }
    data = _load()
    data.setdefault("contacts", []).append(contact)
    _save(data)
    return contact


def delete_contact(contact_id: str) -> bool:
    data = _load()
    before = len(data.get("contacts", []))
    data["contacts"] = [c for c in data.get("contacts", []) if str(c.get("id")) != contact_id]
    if len(data["contacts"]) == before:
        return False
    _save(data)
    return True
