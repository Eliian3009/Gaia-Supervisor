"""Outils bloc-notes."""
from __future__ import annotations

from modules import notes_store


def notes_list() -> dict:
    notes = notes_store.list_notes()
    return {"ok": True, "notes": notes, "count": len(notes)}


def notes_add(title: str, body: str = "") -> dict:
    note = notes_store.add_note(title, body)
    return {"ok": True, "note": note}


def notes_update(note_id: str, **fields) -> dict:
    note = notes_store.update_note(note_id, **fields)
    if not note:
        return {"ok": False, "error": "note introuvable"}
    return {"ok": True, "note": note}


def notes_delete(note_id: str) -> dict:
    ok = notes_store.delete_note(note_id)
    return {"ok": ok, "deleted": note_id if ok else None}
