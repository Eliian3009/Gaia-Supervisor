"""core/episodic_memory.py — V151 : mémoire épisodique.

Journal d'événements DATÉS (ce qui s'est passé, quand) avec rappel par
similarité lexicale — distinct de la mémoire sémantique (memory_store/RAG)
qui stocke des connaissances stables.

Fonctions :
  - record(evt, detail="", tags=[])      : ajoute un événement daté
  - recall(query, hours=48, top_k=5)     : rappel par similarité (token set
                                           + score temporel, 0 dépendance)
  - timeline(hours=24)                   : fil d'événements récents
  - consolidate(max_age_h=24, keep=200)  : compacte les vieux événements
                                           similaires (mémoire qui respire)
  - stats()                              : nb d'événements, âge, mémoire

Persistance : <GAIA_BASE>/state/episodic.json (atomique, ring buffer borné
à _MAX_EVENTS). Trust=0 : aucune donnée sensible (les événements sont des
actions/faits, jamais de credentials), borné en taille (jamais de fuite).

Exemple :
    record("detection", "personne dans le salon", tags=["camera"])
    recall("qui était dans le salon ?")  # -> événements caméra récents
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
_MAX_EVENTS = 2000
_DEFAULT_WINDOW_H = 48

# stopwords FR légers pour la similarité (garde-fou perf)
_STOP = {"le", "la", "les", "un", "une", "des", "de", "du", "et", "ou", "est",
         "qui", "que", "quoi", "dans", "sur", "avec", "pour", "au", "aux",
         "ce", "cet", "cette", "je", "tu", "il", "elle", "on", "nous", "vous",
         "se", "s", "t", "en", "y", "a", "à", "as", "aurait", "être", "avoir"}


def _state_path() -> Path:
    env = os.environ.get("GAIA_BASE")
    if env:
        return Path(env) / "state" / "episodic.json"
    try:
        if gc is not None:
            p = gc.cfg("base", "")
            base = Path(str(p)) if p else Path.cwd()
        else:
            base = Path.cwd()
    except Exception:
        base = Path.cwd()
    return base / "state" / "episodic.json"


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
    return {"events": [], "consolidations": 0}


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


def _tokens(text: str) -> set:
    import re
    words = re.findall(r"[a-zà-ÿ0-9]+", (text or "").lower())
    return {w for w in words if w not in _STOP and len(w) > 1}


def _similarity(a: str, b: str) -> float:
    ta, tb = _tokens(a), _tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / max(1.0, len(ta | tb))


def record(evt: str, detail: str = "", tags: Optional[List[str]] = None) -> Dict[str, Any]:
    """Ajoute un événement épisodique daté. Retourne {ok, id, ts}."""
    evt = (evt or "").strip()
    if not evt:
        return {"ok": False, "error": "événement vide"}
    with _lock:
        data = _load()
        events = data.setdefault("events", [])
        entry = {
            "id": f"e{int(time.time() * 1000)}",
            "ts": time.time(),
            "evt": evt[:300],
            "detail": (detail or "")[:500],
            "tags": [t for t in (tags or []) if isinstance(t, str)][:6],
        }
        events.append(entry)
        # ring buffer borné (mémoire qui ne fuit pas)
        if len(events) > _MAX_EVENTS:
            data["events"] = events[-_MAX_EVENTS:]
        _save(data)
        return {"ok": True, "id": entry["id"], "ts": entry["ts"]}


def recall(query: str, hours: float = _DEFAULT_WINDOW_H, top_k: int = 5) -> Dict[str, Any]:
    """Rappel épisodique : similarité lexicale x fraîcheur temporelle."""
    q = (query or "").strip()
    if not q:
        return {"ok": False, "error": "requête vide", "events": []}
    with _lock:
        data = _load()
        events = data.get("events", [])
    now = time.time()
    cutoff = now - hours * 3600
    scored = []
    for e in events:
        if e.get("ts", 0) < cutoff:
            continue
        sim = _similarity(q, e.get("evt", "") + " " + e.get("detail", ""))
        if sim <= 0:
            continue
        # score = similarité x décroissance temporelle (fraîcheur)
        age_h = max(0.0, (now - e.get("ts", now)) / 3600.0)
        freshness = max(0.3, 1.0 - age_h / max(1.0, hours))
        scored.append((sim * freshness, e))
    scored.sort(key=lambda x: -x[0])
    return {"ok": True, "query": q, "count": len(scored),
            "events": [dict(e) for _, e in scored[:top_k]]}


def timeline(hours: float = 24, limit: int = 50) -> List[Dict[str, Any]]:
    """Fil d'événements récents (plus récents d'abord)."""
    with _lock:
        data = _load()
        events = data.get("events", [])
    cutoff = time.time() - hours * 3600
    recent = [e for e in events if e.get("ts", 0) >= cutoff]
    return [dict(e) for e in sorted(recent, key=lambda x: -x.get("ts", 0))[:limit]]


def consolidate(max_age_h: float = 24, keep: int = 200) -> Dict[str, Any]:
    """Compacte les vieux événements très similaires (anti-dilution).

    Deux événements de PLUS de max_age_h partageant >= 70 % de tokens
    (même catégorie d'action) sont fusionnés en un seul avec compteur.
    """
    with _lock:
        data = _load()
        events = data.get("events", [])
        now = time.time()
        old = [e for e in events if now - e.get("ts", 0) > max_age_h * 3600]
        fresh = [e for e in events if now - e.get("ts", 0) <= max_age_h * 3600]
        merged: List[Dict[str, Any]] = []
        n_merged = 0
        for e in old:
            found = None
            for m in merged:
                if _similarity(m.get("evt", ""), e.get("evt", "")) >= 0.7:
                    found = m
                    break
            if found:
                found["count"] = found.get("count", 1) + 1
                n_merged += 1
            else:
                merged.append(dict(e))
        data["events"] = (fresh + merged)[-keep:]
        data["consolidations"] = data.get("consolidations", 0) + n_merged
        _save(data)
        return {"ok": True, "merged": n_merged, "remaining": len(data["events"]),
                "consolidations": data["consolidations"]}


def stats() -> Dict[str, Any]:
    with _lock:
        data = _load()
        events = data.get("events", [])
    now = time.time()
    oldest = min((e.get("ts", now) for e in events), default=now)
    return {"module": "episodic_memory.py",
            "events": len(events),
            "oldest_age_h": round((now - oldest) / 3600.0, 1) if events else 0.0,
            "consolidations": data.get("consolidations", 0),
            "window_h": _DEFAULT_WINDOW_H}


if __name__ == "__main__":
    import json
    print(json.dumps(stats(), indent=2, ensure_ascii=False))
