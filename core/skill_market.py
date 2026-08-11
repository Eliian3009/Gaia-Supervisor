"""core/skill_market.py — V173 : skills communautaires.

Catalogue de SKILLS (procédures réutilisables, au format markdown
compatible avec les skills Hermes) partageables entre instances et
installables en 1 clic.

  - publish_skill(name, content, meta) : publie un skill au catalogue
  - search_skills(query)               : recherche par nom/description
  - install_skill(skill_id, dest)      : installe (écrit le fichier SKILL.md)
  - remove_skill(skill_id)             : retire du catalogue

Persistance : <GAIA_BASE>/state/skill_market.json. Trust=0 : un skill est
du TEXTE (markdown) — l'installation écrit un fichier, JAMAIS d'exécution ;
la validation de contenu reste à la charge du consommateur (ex. agent).
"""
from __future__ import annotations

import os
import re
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

try:
    from core.state_store import write_json, read_json
except Exception:  # pragma: no cover
    write_json = read_json = None

_lock = threading.RLock()
_MAX_SKILLS = 200
_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{2,63}$")


def _state_path() -> Path:
    env = os.environ.get("GAIA_BASE")
    if env:
        return Path(env) / "state" / "skill_market.json"
    try:
        if gc is not None:
            p = gc.cfg("base", "")
            base = Path(str(p)) if p else Path.cwd()
        else:
            base = Path.cwd()
    except Exception:
        base = Path.cwd()
    return base / "state" / "skill_market.json"


def _load() -> Dict[str, Any]:
    if read_json is not None:
        try:
            data = read_json(_state_path(), default=None)
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    if _state_path().is_file():
        import json
        try:
            data = json.loads(_state_path().read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except Exception:
            pass
    return {"skills": []}


def _save(data: Dict[str, Any]) -> None:
    if write_json is not None:
        try:
            write_json(_state_path(), data)
            return
        except Exception:
            pass
    _state_path().parent.mkdir(parents=True, exist_ok=True)
    import json
    _state_path().write_text(json.dumps(data, indent=2, ensure_ascii=False),
                             encoding="utf-8")


def publish_skill(name: str, content: str, description: str = "",
                  version: str = "1.0.0", author: str = "",
                  category: str = "general") -> Dict[str, Any]:
    """Publie un skill (contenu markdown). Trust=0 : stocké comme texte."""
    name = (name or "").strip().lower()
    if not _NAME_RE.match(name):
        return {"ok": False, "error": f"nom invalide: {name!r} (a-z0-9_-)"}
    if not (content or "").strip():
        return {"ok": False, "error": "contenu vide"}
    with _lock:
        data = _load()
        skills = data.setdefault("skills", [])
        if len(skills) >= _MAX_SKILLS:
            return {"ok": False, "error": f"catalogue plein ({_MAX_SKILLS})"}
        for s in skills:
            if s["name"] == name:
                return {"ok": False, "error": f"déjà publié: {name}"}
        sid = f"skill:{name}:{int(time.time())}"
        skills.append({
            "id": sid, "name": name, "content": content,
            "description": description[:200], "version": version,
            "author": author[:80], "category": category[:40],
            "published": time.time(),
        })
        _save(data)
        return {"ok": True, "id": sid, "count": len(skills)}


def search_skills(query: str = "", category: str = "") -> List[Dict[str, Any]]:
    q = (query or "").strip().lower()
    out = []
    for s in list_skills(category):
        hay = f"{s['name']} {s['description']} {s['content'][:400]}".lower()
        if q and q not in hay:
            continue
        out.append({k: v for k, v in s.items() if k != "content"})
    return out


def list_skills(category: str = "") -> List[Dict[str, Any]]:
    with _lock:
        data = _load()
        skills = data.get("skills", [])
    if category:
        skills = [s for s in skills if s["category"] == category]
    return [dict(s) for s in skills]


def get_skill(skill_id: str) -> Optional[Dict[str, Any]]:
    with _lock:
        data = _load()
        for s in data.get("skills", []):
            if s["id"] == skill_id:
                return dict(s)
    return None


def install_skill(skill_id: str, dest: str) -> Dict[str, Any]:
    """Installe un skill : écrit <dest>/<name>/SKILL.md (jamais d'exécution)."""
    skill = get_skill(skill_id)
    if skill is None:
        return {"ok": False, "error": f"skill inconnu: {skill_id}"}
    dest_dir = Path(dest)
    if not dest_dir.is_dir():
        dest_dir.mkdir(parents=True, exist_ok=True)
    target = dest_dir / skill["name"] / "SKILL.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        return {"ok": False, "error": f"skill déjà installé: {target}"}
    target.write_text(skill["content"], encoding="utf-8")
    return {"ok": True, "path": str(target), "name": skill["name"]}


def remove_skill(skill_id: str) -> Dict[str, Any]:
    with _lock:
        data = _load()
        before = len(data.get("skills", []))
        data["skills"] = [s for s in data.get("skills", []) if s["id"] != skill_id]
        if len(data["skills"]) == before:
            return {"ok": False, "error": f"skill inconnu: {skill_id}"}
        _save(data)
        return {"ok": True, "removed": skill_id}


def status() -> Dict[str, Any]:
    with _lock:
        data = _load()
    cats = {}
    for s in data.get("skills", []):
        cats[s["category"]] = cats.get(s["category"], 0) + 1
    return {"module": "skill_market.py", "skills": len(data.get("skills", [])),
            "par_categorie": cats}


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False))
