"""Bloc-notes local (quotidien) — stockage JSON."""
from __future__ import annotations

import json
import uuid
from datetime import datetime
from pathlib import Path

import gaia_common as gc

NOTES_DIR = gc.GAIA_BASE / "notes"
NOTES_FILE = NOTES_DIR / "notes.json"


def _load() -> dict:
    if NOTES_FILE.exists():
        try:
            return json.loads(NOTES_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return {"notes": [], "version": 1}


def _save(data: dict) -> None:
    NOTES_DIR.mkdir(parents=True, exist_ok=True)
    NOTES_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def list_notes() -> list[dict]:
    return list(_load().get("notes", []))


def add_note(title: str, body: str = "", source: str = "local") -> dict:
    title = (title or "Sans titre").strip()[:200]
    note = {
        "id": uuid.uuid4().hex[:8],
        "title": title,
        "body": (body or "")[:20000],
        "source": source,
        "created_at": datetime.now().isoformat(),
        "updated_at": None,
    }
    data = _load()
    data.setdefault("notes", []).insert(0, note)
    _save(data)
    return note


def update_note(note_id: str, **fields) -> dict | None:
    data = _load()
    for i, n in enumerate(data.get("notes", [])):
        if str(n.get("id")) == note_id:
            merged = {**n, **fields, "id": note_id}
            merged["updated_at"] = datetime.now().isoformat()
            data["notes"][i] = merged
            _save(data)
            return merged
    return None


def delete_note(note_id: str) -> bool:
    data = _load()
    before = len(data.get("notes", []))
    data["notes"] = [n for n in data.get("notes", []) if str(n.get("id")) != note_id]
    if len(data["notes"]) == before:
        return False
    _save(data)
    return True
