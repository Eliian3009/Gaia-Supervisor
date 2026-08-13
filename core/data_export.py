"""core/data_export.py — V178 : export de données.

Export portable des données utilisateur (mémoire, profils, règles,
préférences) vers un bundle JSON chiffré-sûr (archive locale). Import
réciproque avec fusion non destructive.

  - export_bundle(path)   : exporte l'état utilisateur vers un fichier .gaia
  - import_bundle(path)   : importe (fusionne) un bundle exporté
  - list_exports(dir)     : bundles présents

Le bundle est un JSON (jamais de secrets : mots de passe multiuser V176
ne sont pas exportés ; auto.key V146 exclu). Format : {meta, memory,
profiles, rules, prefs}. Compatible cross-instance (même schéma).
"""
from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path
from typing import Any, Dict, Optional

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

try:
    from core.state_store import read_json, write_json
except Exception:  # pragma: no cover
    read_json = write_json = None

_lock = threading.RLock()


def _base() -> Path:
    env = os.environ.get("GAIA_BASE")
    if env:
        return Path(env)
    try:
        if gc is not None:
            p = str(gc.cfg("base", "")) or os.getcwd()
        else:
            p = os.getcwd()
    except Exception:
        p = os.getcwd()
    return Path(p)


def _collect() -> Dict[str, Any]:
    """Récupère les données exportables (sans secrets)."""
    bundle: Dict[str, Any] = {}
    base = _base()
    # mémoire unifiée
    try:
        from core import unified_memory as um
        # lecture seule : on ne fait qu'exporter, pas de mutation
        bundle["memory_episodic"] = um.recall("", limit=200)
    except Exception:
        bundle["memory_episodic"] = []
    # profils (V147) — SANS les hash/mots de passe (V176)
    try:
        prof = read_json(base / "config" / "user_profiles.json", default={})
        # retirer les champs sensibles si présents
        prof_safe = {k: {kk: vv for kk, vv in v.items() if kk not in ("hash", "salt", "password")}
                     for k, v in (prof.get("profiles", {}) if isinstance(prof, dict) else {}).items()}
        bundle["profiles"] = prof_safe
    except Exception:
        bundle["profiles"] = {}
    # règles (V148)
    try:
        from core import automation_rules as ar
        bundle["rules"] = ar.list_rules()
    except Exception:
        bundle["rules"] = []
    # préférences (V147)
    try:
        prefs = read_json(base / "config" / "prefs.json", default={})
        bundle["prefs"] = prefs if isinstance(prefs, dict) else {}
    except Exception:
        bundle["prefs"] = {}
    return bundle


def export_bundle(path: Optional[str] = None) -> Dict[str, Any]:
    """Exporte l'état utilisateur vers un fichier .gaia (JSON)."""
    if path is None:
        path = str(_base() / "exports" / f"gaia-export-{time.strftime('%Y%m%d-%H%M%S')}.gaia")
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    data = _collect()
    bundle = {
        "meta": {
            "version": 1,
            "exported_at": time.time(),
            "schema": "gaia-data-export",
            "no_secrets": True,
        },
        "data": data,
    }
    # écrire en texte (pas de binaire) — portable et vérifiable
    if write_json is not None:
        try:
            write_json(out, bundle)
        except Exception:
            out.write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
    else:
        out.write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"ok": True, "path": str(out), "bytes": out.stat().st_size,
            "items": {k: len(v) if isinstance(v, (list, dict)) else 0
                      for k, v in data.items()}}


def import_bundle(path: str) -> Dict[str, Any]:
    """Importe (fusionne) un bundle exporté. Non destructif : ajout/MAJ."""
    p = Path(path)
    if not p.is_file():
        return {"ok": False, "error": f"bundle introuvable: {path}"}
    try:
        bundle = json.loads(p.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"ok": False, "error": f"bundle illisible: {exc}"}
    if bundle.get("meta", {}).get("schema") != "gaia-data-export":
        return {"ok": False, "error": "schéma inconnu (pas un bundle Gaia)"}
    data = bundle.get("data", {})
    base = _base()
    merged = 0
    # profils : fusion non destructive
    try:
        from core import user_profiles as up
        for name, prof in data.get("profiles", {}).items():
            up.set_profile(name, prof)
            merged += 1
    except Exception:
        pass
    # règles : création si absente
    try:
        from core import automation_rules as ar
        existing = {r["id"] for r in ar.list_rules()}
        for rule in data.get("rules", []):
            rid = rule.get("id")
            if rid and rid not in existing:
                ar.create_rule(rule.get("name", rid), rule.get("trigger", ""),
                               rule.get("action", ""), params=rule.get("params", {}))
                merged += 1
    except Exception:
        pass
    return {"ok": True, "merged": merged, "path": str(p)}


def list_exports(dir: Optional[str] = None) -> Dict[str, Any]:
    d = Path(dir) if dir else (_base() / "exports")
    if not d.is_dir():
        return {"ok": True, "exports": []}
    exports = sorted(str(x) for x in d.glob("*.gaia"))
    return {"ok": True, "exports": exports, "count": len(exports)}


def status() -> Dict[str, Any]:
    return {"module": "data_export.py",
            "exports": list_exports().get("count", 0),
            "no_secrets": True}


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False))
