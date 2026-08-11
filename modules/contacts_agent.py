"""Outils contacts."""
from __future__ import annotations

from modules import contacts_store


def contacts_list() -> dict:
    contacts = contacts_store.list_contacts()
    return {"ok": True, "contacts": contacts, "count": len(contacts)}


def contacts_add(name: str, email: str = "", phone: str = "", org: str = "") -> dict:
    try:
        contact = contacts_store.add_contact(name, email, phone, org)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    return {"ok": True, "contact": contact}


def contacts_delete(contact_id: str) -> dict:
    ok = contacts_store.delete_contact(contact_id)
    return {"ok": ok, "deleted": contact_id if ok else None}
