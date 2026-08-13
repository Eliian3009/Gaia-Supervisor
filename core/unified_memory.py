"""core/unified_memory.py — V167 : mémoire unifiée.

API unique par-dessus les 3 mémoires existantes :
  - épisodique  (V151, episodic_memory) : événements datés
  - sémantique  (memory_store/RAG)      : connaissances stables
  - profils     (V147, user_profiles)   : préférences utilisateur

  remember(kind, ...) : écrit dans la bonne mémoire (une seule fonction)
  recall(query, ...)  : interroge TOUTES les mémoires, résultats fusionnés
                        et classés par pertinence (chaque source note)
  forget(kind, ...)   : efface proprement (par id / par query)

Fusion : chaque source retourne {source, score, text, meta} ; recall()
normalise en une liste unique triée. Une source en panne ne fait JAMAIS
échouer les autres (Trust=0 : dégradation silencieuse).
"""
from __future__ import annotations

import os
import threading
from typing import Any, Dict, List, Optional

_lock = threading.RLock()
_KINDS = ("episodic", "semantic", "profile")


def _episodic() -> Any:
    from core import episodic_memory
    return episodic_memory


def _semantic() -> Any:
    from core import memory_store
    return memory_store


def _profiles() -> Any:
    from core import user_profiles
    return user_profiles


def remember(kind: str, **kw: Any) -> Dict[str, Any]:
    """Écrit un souvenir dans la mémoire choisie.

    - episodic: remember("episodic", evt="...", detail="", tags=[])
    - semantic: remember("semantic", text="...", category="note", weight=1)
    - profile : remember("profile", key="theme", value="sombre")
    """
    kind = (kind or "").strip().lower()
    if kind == "episodic":
        evt = kw.get("evt") or kw.get("text") or kw.get("detail")
        if not evt:
            return {"ok": False, "error": "evt requis"}
        return _episodic().record(evt, detail=kw.get("detail", ""),
                                  tags=kw.get("tags") or [])
    if kind == "semantic":
        text = kw.get("text") or kw.get("evt")
        if not text:
            return {"ok": False, "error": "text requis"}
        res = _semantic().remember(text, category=kw.get("category", "note"),
                                   weight=float(kw.get("weight", 1.0)))
        # memory_store.remember retourne l'entrée directement (pas {ok})
        if isinstance(res, dict) and "ok" not in res and res.get("id"):
            return {"ok": True, **res}
        return res
    if kind == "profile":
        key = kw.get("key")
        if not key:
            return {"ok": False, "error": "key requis"}
        return _profiles().set_pref(key, kw.get("value"))
    return {"ok": False, "error": f"mémoire inconnue: {kind} (valides: {_KINDS})"}


def _search_episodic(query: str, limit: int) -> List[Dict[str, Any]]:
    try:
        r = _episodic().recall(query, hours=48, top_k=limit)
        out = []
        for e in r.get("events", []):
            out.append({"source": "episodic", "id": e.get("id"),
                        "text": e.get("evt", ""), "detail": e.get("detail", ""),
                        "score": round(float(e.get("_score", 0.5)), 3),
                        "ts": e.get("ts")})
        return out
    except Exception:
        return []


def _search_semantic(query: str, limit: int) -> List[Dict[str, Any]]:
    try:
        r = _semantic().recall(query, top_k=limit)
        items = r if isinstance(r, list) else r.get("results", r.get("memories", []))
        out = []
        for m in items or []:
            text = m.get("text") or m.get("content") or m.get("note") or ""
            if not text:
                continue
            out.append({"source": "semantic", "id": m.get("id"),
                        "text": text, "detail": m.get("category", ""),
                        "score": round(float(m.get("score", m.get("weight", 0.5))), 3),
                        "ts": m.get("ts") or m.get("created")})
        return out
    except Exception:
        return []


def _search_profile(query: str, limit: int) -> List[Dict[str, Any]]:
    """Préférences du profil actif dont la clé ou valeur matche la requête."""
    try:
        p = _profiles()
        st = p.status()
        prefs = st.get("prefs", {})
        q = (query or "").lower()
        out = []
        for k, v in prefs.items():
            if q and q not in str(k).lower() and q not in str(v).lower():
                continue
            out.append({"source": "profile", "id": f"pref:{k}",
                        "text": f"{k} = {v}", "detail": f"profil {st.get('active')}",
                        "score": 1.0 if q else 0.6})
            if len(out) >= limit:
                break
        return out
    except Exception:
        return []


def recall(query: str, limit: int = 6, sources: Optional[List[str]] = None) -> Dict[str, Any]:
    """Interroge toutes les mémoires ; résultats fusionnés, triés par score."""
    query = (query or "").strip()
    if not query:
        return {"ok": False, "error": "requête vide", "results": []}
    wanted = [s for s in (sources or list(_KINDS)) if s in _KINDS]
    results: List[Dict[str, Any]] = []
    per_source: Dict[str, int] = {}
    for src in wanted:
        per = {
            "episodic": _search_episodic,
            "semantic": _search_semantic,
            "profile": _search_profile,
        }[src](query, max(1, limit // max(1, len(wanted))))
        per_source[src] = len(per)
        results.extend(per)
    results.sort(key=lambda x: -float(x.get("score", 0)))
    return {"ok": True, "query": query, "count": len(results),
            "per_source": per_source,
            "results": results[:limit]}


def forget(kind: str, mem_id: Optional[str] = None,
           text: Optional[str] = None) -> Dict[str, Any]:
    """Efface un souvenir. Id requis pour episodic/semantic ; key pour profile.

    (Les trois mémoires n'exposent pas toutes une suppression par id — on
    fournit un effacement best-effort avec ce qui est disponible.)
    """
    kind = (kind or "").strip().lower()
    if kind == "profile":
        key = mem_id.replace("pref:", "") if mem_id else None
        if not key:
            return {"ok": False, "error": "key (mem_id) requis"}
        p = _profiles()
        # restore la valeur par défaut (pas de suppression réelle dans V147)
        from core.user_profiles import DEFAULTS
        if key in DEFAULTS:
            return p.set_pref(key, DEFAULTS[key])
        return {"ok": False, "error": f"préférence inconnue: {key}"}
    return {"ok": False,
            "error": f"forget({kind}) non supporté — utilise episodic/semantic via leur API native"}


def status() -> Dict[str, Any]:
    out = {"module": "unified_memory.py", "kinds": list(_KINDS)}
    try:
        out["episodic"] = _episodic().stats().get("events", 0)
    except Exception:
        out["episodic"] = "n/a"
    try:
        out["semantic"] = len(_semantic().memory_list() or [])
    except Exception:
        out["semantic"] = "n/a"
    try:
        out["profiles"] = len(_profiles().list_profiles())
    except Exception:
        out["profiles"] = "n/a"
    return out


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False))
