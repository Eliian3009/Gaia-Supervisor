"""core/marketplace.py — V171 : marketplace publique.

Catalogue de presets (V142) et plugins (V144) PUBLIABLES et INSTALLABLES,
avec métadonnées (version, catégorie, description, auteur) et validation
Trust=0 : tout artefact du catalogue passe par le format signé V142 et
l'installer V159 — jamais de code exécuté à la consultation.

  - publish(preset_or_plugin, meta) : ajoute un artefact au catalogue local
  - search(query, category)         : recherche dans le catalogue
  - list_all(category)              : catalogue complet
  - install_item(item_id)           : installe via plugin_install/preset_market
  - remove(item_id)                 : retire du catalogue (pas du système)

Persistance : <GAIA_BASE>/state/marketplace.json. Le catalogue est local
(extension future : synchronisation inter-nœuds via V142).
"""
from __future__ import annotations

import os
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
_MAX_ITEMS = 200
_CATEGORIES = ("preset", "plugin")


def _state_path() -> Path:
    env = os.environ.get("GAIA_BASE")
    if env:
        return Path(env) / "state" / "marketplace.json"
    try:
        if gc is not None:
            p = gc.cfg("base", "")
            base = Path(str(p)) if p else Path.cwd()
        else:
            base = Path.cwd()
    except Exception:
        base = Path.cwd()
    return base / "state" / "marketplace.json"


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
    return {"items": []}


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


def publish(category: str, name: str, artifact: Dict[str, Any],
            description: str = "", version: str = "1.0.0",
            author: str = "") -> Dict[str, Any]:
    """Publie un artefact (preset ou plugin) au catalogue.

    `artifact` = contenu signé V142 (pour preset) ou manifest (pour plugin).
    Trust=0 : on stocke les MÉTADONNÉES + référence, jamais de code exécuté.
    """
    category = (category or "").strip().lower()
    name = (name or "").strip()
    if category not in _CATEGORIES:
        return {"ok": False, "error": f"catégorie inconnue: {category} (valides: {_CATEGORIES})"}
    if not name or not isinstance(artifact, dict):
        return {"ok": False, "error": "nom et artefact requis"}
    with _lock:
        data = _load()
        items = data.setdefault("items", [])
        if len(items) >= _MAX_ITEMS:
            return {"ok": False, "error": f"catalogue plein ({_MAX_ITEMS})"}
        # dédup par (category, name)
        for it in items:
            if it["category"] == category and it["name"] == name:
                return {"ok": False, "error": f"déjà publié: {category}/{name}"}
        item_id = f"{category}:{name}:{int(time.time())}"
        items.append({
            "id": item_id, "category": category, "name": name,
            "description": description[:200], "version": version,
            "author": author[:80], "published": time.time(),
            "artifact": artifact,
        })
        _save(data)
        return {"ok": True, "id": item_id, "count": len(items)}


def search(query: str, category: str = "") -> List[Dict[str, Any]]:
    q = (query or "").strip().lower()
    out = []
    for it in list_all(category):
        hay = f"{it['name']} {it['description']}".lower()
        if q and q not in hay:
            continue
        out.append(it)
    return out


def list_all(category: str = "") -> List[Dict[str, Any]]:
    with _lock:
        data = _load()
        items = data.get("items", [])
    if category:
        items = [i for i in items if i["category"] == category]
    return [dict(i) for i in items]


def _base_presets_dir() -> Path:
    """Dossier presets : <GAIA_BASE>/presets (comme V142)."""
    env = os.environ.get("GAIA_BASE")
    if env:
        d = Path(env) / "presets"
    else:
        try:
            if gc is not None:
                p = gc.cfg("base", "")
                d = Path(str(p)) / "presets" if p else Path.cwd() / "presets"
            else:
                d = Path.cwd() / "presets"
        except Exception:
            d = Path.cwd() / "presets"
    d.mkdir(parents=True, exist_ok=True)
    return d


def install_item(item_id: str) -> Dict[str, Any]:
    """Installe un artefact du catalogue : preset (V142) ou plugin (V159)."""
    with _lock:
        data = _load()
        item = next((i for i in data.get("items", []) if i["id"] == item_id), None)
    if item is None:
        return {"ok": False, "error": f"artefact inconnu: {item_id}"}
    artifact = item.get("artifact", {})
    if item["category"] == "preset":
        try:
            from core import preset_market as pm
            presets_dir = _base_presets_dir()
            return pm.import_preset(artifact, dest_dir=str(presets_dir))
        except Exception as exc:
            return {"ok": False, "error": f"install preset: {exc}"}
    # plugin : écrire le manifest + module dans plugins/ via plugin_install
    try:
        from core import plugin_install as pi
        import json, tempfile, shutil
        tmp = Path(tempfile.mkdtemp(prefix="mk_install_"))
        try:
            (tmp / "manifest.json").write_text(
                json.dumps(artifact.get("manifest", artifact)),
                encoding="utf-8")
            code = artifact.get("code", "")
            if code:
                (tmp / f"{item['name']}_plugin.py").write_text(code, encoding="utf-8")
            return pi.install_dir(str(tmp))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    except Exception as exc:
        return {"ok": False, "error": f"install plugin: {exc}"}


def remove(item_id: str) -> Dict[str, Any]:
    with _lock:
        data = _load()
        before = len(data.get("items", []))
        data["items"] = [i for i in data.get("items", []) if i["id"] != item_id]
        if len(data["items"]) == before:
            return {"ok": False, "error": f"artefact inconnu: {item_id}"}
        _save(data)
        return {"ok": True, "removed": item_id}


def status() -> Dict[str, Any]:
    with _lock:
        data = _load()
    by_cat = {}
    for it in data.get("items", []):
        by_cat[it["category"]] = by_cat.get(it["category"], 0) + 1
    return {"module": "marketplace.py", "items": len(data.get("items", [])),
            "par_categorie": by_cat, "categories": _CATEGORIES}


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False))
