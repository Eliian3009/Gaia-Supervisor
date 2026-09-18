"""modules/projects_store.py — Projets Ga-iA (dossiers, créations, notes).

Persistance : {GAIA_BASE}/projects/<slug>/ + index.json
"""
from __future__ import annotations

import json
import re
import time
import uuid
from pathlib import Path
from typing import Any


def _gaia_base() -> Path:
    import os

    base = os.environ.get("GAIA_BASE")
    if base:
        return Path(base)
    try:
        cfg = Path(__file__).resolve().parents[1] / "config" / "gaia.json"
        if cfg.exists():
            raw = json.loads(cfg.read_text(encoding="utf-8"))
            if raw.get("base"):
                return Path(str(raw["base"]))
    except Exception:
        pass
    return Path(__file__).resolve().parents[1]


def projects_root() -> Path:
    root = _gaia_base() / "projects"
    root.mkdir(parents=True, exist_ok=True)
    return root


def _index_path() -> Path:
    return projects_root() / "index.json"


def _slugify(name: str) -> str:
    s = re.sub(r"[^\w\-]+", "-", (name or "").strip().lower(), flags=re.UNICODE)
    s = re.sub(r"-+", "-", s).strip("-") or "projet"
    return s[:48]


def _load_index() -> dict[str, Any]:
    p = _index_path()
    if not p.exists():
        return {"projects": [], "order": []}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {"projects": [], "order": []}


def _save_index(data: dict[str, Any]) -> None:
    _index_path().write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def list_projects() -> list[dict[str, Any]]:
    idx = _load_index()
    by_id = {p["id"]: p for p in idx.get("projects") or [] if isinstance(p, dict) and p.get("id")}
    order = idx.get("order") or list(by_id.keys())
    out = []
    for pid in order:
        if pid in by_id:
            out.append(by_id[pid])
    for pid, p in by_id.items():
        if pid not in order:
            out.append(p)
    return out


def get_project(project_id: str) -> dict[str, Any] | None:
    for p in list_projects():
        if p.get("id") == project_id or p.get("slug") == project_id:
            return p
    return None


def create_project(name: str) -> dict[str, Any]:
    name = (name or "").strip() or "Nouveau projet"
    slug = _slugify(name)
    base = projects_root()
    dest = base / slug
    n = 2
    while dest.exists():
        dest = base / f"{slug}-{n}"
        n += 1
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "folders").mkdir(exist_ok=True)
    (dest / "creations").mkdir(exist_ok=True)
    (dest / "notes").mkdir(exist_ok=True)
    (dest / "gaia").mkdir(exist_ok=True)
    (dest / "chat").mkdir(exist_ok=True)
    (dest / "docs").mkdir(exist_ok=True)
    (dest / "artifacts").mkdir(exist_ok=True)
    meta = {
        "id": str(uuid.uuid4()),
        "name": name,
        "slug": dest.name,
        "path": str(dest),
        "folders": [{"id": "root", "name": "Racine", "order": 0}],
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    (dest / "project.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    idx = _load_index()
    idx.setdefault("projects", []).append(
        {k: meta[k] for k in ("id", "name", "slug", "path", "created_at")}
    )
    idx.setdefault("order", []).append(meta["id"])
    _save_index(idx)
    return meta


def rename_project(project_id: str, name: str) -> dict[str, Any] | None:
    p = get_project(project_id)
    if not p:
        return None
    name = (name or "").strip() or p["name"]
    meta_path = Path(p["path"]) / "project.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else dict(p)
    meta["name"] = name
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    idx = _load_index()
    for item in idx.get("projects") or []:
        if item.get("id") == p["id"]:
            item["name"] = name
    _save_index(idx)
    return meta


def reorder_projects(ordered_ids: list[str]) -> None:
    idx = _load_index()
    known = {p["id"] for p in idx.get("projects") or []}
    order = [i for i in ordered_ids if i in known]
    for i in known:
        if i not in order:
            order.append(i)
    idx["order"] = order
    _save_index(idx)


def _meta(project_id: str) -> tuple[dict[str, Any], Path] | None:
    p = get_project(project_id)
    if not p:
        return None
    root = Path(p["path"])
    meta_path = root / "project.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else dict(p)
    return meta, root


def list_folders(project_id: str) -> list[dict[str, Any]]:
    got = _meta(project_id)
    if not got:
        return []
    meta, _ = got
    folders = list(meta.get("folders") or [])
    folders.sort(key=lambda f: int(f.get("order") or 0))
    return folders


def create_folder(project_id: str, name: str) -> dict[str, Any] | None:
    got = _meta(project_id)
    if not got:
        return None
    meta, root = got
    name = (name or "").strip() or "Nouveau dossier"
    folder = {
        "id": str(uuid.uuid4())[:8],
        "name": name,
        "order": len(meta.get("folders") or []),
    }
    meta.setdefault("folders", []).append(folder)
    (root / "folders" / folder["id"]).mkdir(parents=True, exist_ok=True)
    (root / "project.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return folder


def reorder_folders(project_id: str, ordered_folder_ids: list[str]) -> None:
    got = _meta(project_id)
    if not got:
        return
    meta, root = got
    by_id = {f["id"]: f for f in meta.get("folders") or []}
    new = []
    for i, fid in enumerate(ordered_folder_ids):
        if fid in by_id:
            f = by_id[fid]
            f["order"] = i
            new.append(f)
    for fid, f in by_id.items():
        if fid not in ordered_folder_ids:
            f["order"] = len(new)
            new.append(f)
    meta["folders"] = new
    (root / "project.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def add_creation(
    project_id: str,
    *,
    kind: str,
    title: str,
    path: str | None = None,
    folder_id: str = "root",
    note: str = "",
) -> dict[str, Any] | None:
    got = _meta(project_id)
    if not got:
        return None
    meta, root = got
    item = {
        "id": str(uuid.uuid4())[:8],
        "kind": kind,
        "title": title or kind,
        "path": path,
        "folder_id": folder_id or "root",
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "note": note or "",
    }
    creations_dir = root / "creations"
    creations_dir.mkdir(exist_ok=True)
    items_path = creations_dir / "items.json"
    items = []
    if items_path.exists():
        try:
            items = json.loads(items_path.read_text(encoding="utf-8"))
        except Exception:
            items = []
    items.append(item)
    items_path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    return item


def list_creations(project_id: str) -> list[dict[str, Any]]:
    got = _meta(project_id)
    if not got:
        return []
    _, root = got
    items_path = root / "creations" / "items.json"
    if not items_path.exists():
        return []
    try:
        return json.loads(items_path.read_text(encoding="utf-8"))
    except Exception:
        return []


def add_note(project_id: str, title: str, body: str, *, author: str = "gaia") -> Path | None:
    got = _meta(project_id)
    if not got:
        return None
    _, root = got
    notes = root / ("gaia" if author == "gaia" else "notes")
    notes.mkdir(exist_ok=True)
    safe = _slugify(title or "note")
    path = notes / f"{time.strftime('%Y%m%d-%H%M%S')}-{safe}.md"
    path.write_text(f"# {title}\n\n{body}\n", encoding="utf-8")
    return path


def list_notes(project_id: str) -> list[Path]:
    got = _meta(project_id)
    if not got:
        return []
    _, root = got
    out: list[Path] = []
    for sub in ("notes", "gaia"):
        d = root / sub
        if d.is_dir():
            out.extend(sorted(d.glob("*.md"), reverse=True))
    return out


def link_artifact(project_id: str, kind: str, ref: str, title: str = "") -> dict | None:
    """Attache un artefact (chat / creation / docs) au projet."""
    kind = (kind or "").strip().lower()
    if kind in {"docs", "document", "documents"}:
        kind = "docs"
    if kind not in {"chat", "creation", "docs"}:
        return None
    got = _meta(project_id)
    if not got:
        return None
    meta, meta_path = got
    # _meta may return (meta, project_dir) or (meta, project.json)
    meta_path = Path(meta_path)
    if meta_path.is_dir():
        json_path = meta_path / "project.json"
    else:
        json_path = meta_path
    arts = meta.setdefault("artifacts", {"chat": [], "creation": [], "docs": []})
    for k in ("chat", "creation", "docs"):
        arts.setdefault(k, [])
    entry = {
        "id": str(uuid.uuid4()),
        "ref": ref,
        "title": title or ref,
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    arts[kind].append(entry)
    json_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    data = _load_index()
    for p in data.get("projects", []):
        if p.get("id") == project_id:
            p["artifacts"] = arts
            break
    _save_index(data)
    return entry


def list_artifacts(project_id: str, kind: str | None = None) -> list:
    p = get_project(project_id)
    if not p:
        return []
    arts = p.get("artifacts") or {}
    if kind:
        return list(arts.get(kind) or [])
    out = []
    for k, items in arts.items():
        for it in items or []:
            out.append({**it, "kind": k})
    return out


def set_current_project(project_id: str) -> None:
    idx = _load_index()
    for p in idx.get("projects") or []:
        p["current"] = p.get("id") == project_id
    _save_index(idx)


def get_current_project() -> dict | None:
    for p in list_projects():
        if p.get("current"):
            return p
    items = list_projects()
    return items[0] if items else None
