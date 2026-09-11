"""Index Qdrant local pour RAG (V120 — backend v2.0).

Le RAG ACTIF reste modules/rag_docs.py (hybride embeddings Ollama + lexical
BM25-like, index JSON local). Ce module ajoute un backend **optionnel**
Qdrant : si 'qdrant_enabled' est True dans gaia.json, les chunks embeddings
sont aussi poussés dans Qdrant et la recherche sémantique passe par lui.

Garde-fous (Trust=0 / offline) :
  - enabled() via gc.cfg('qdrant_enabled', False) — désactivé par défaut
  - en GAIA_TEST_MODE / GAIA_SIM / pytest : enabled() est False (config
    machine ignorée — évite un ping vers 10.0.0.2). GAIA_QDRANT_LIVE=1
    pour les tests @network.
  - si Qdrant répond pas / collection manquante -> search() retombe sur le
    rag_docs local (zéro régression, jamais de crash)
  - URL via gc.cfg('qdrant_url', 'http://127.0.0.1:6333') — aucun en dur
  - import requests paresseux (tolère absence)
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request
import urllib.error
from typing import Dict, Any, List, Optional

import gaia_common as gc


_COLLECTION = "gaia_rag"


def _offline_mode() -> bool:
    """pytest / GAIA_TEST_MODE / GAIA_SIM : pas de Qdrant réel (config machine ignorée).

    Échappatoire : GAIA_QDRANT_LIVE=1 pour les tests @network (test_v120_qdrant).
    """
    if os.environ.get("GAIA_QDRANT_LIVE") == "1":
        return False
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return True
    if os.environ.get("GAIA_SIM") == "1":
        return True
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return True
    return "pytest" in sys.modules


def enabled() -> bool:
    if _offline_mode():
        return False
    return bool(gc.cfg("qdrant_enabled", False))


def _url() -> str:
    return str(gc.cfg("qdrant_url", "http://127.0.0.1:6333")).rstrip("/")


def _req():
    """requests paresseux (None si absent)."""
    try:
        import requests
        return requests
    except Exception:
        return None


def status() -> dict:
    base = {
        "enabled": enabled(),
        "phase": "v2.0-active" if enabled() else "v2.0-reserve",
        "url": _url(),
        "collection": _COLLECTION,
    }
    if not enabled():
        return gc.ok(**base)
    # ping réel
    try:
        with urllib.request.urlopen(f"{_url()}/healthz", timeout=3) as r:
            base["qdrant_up"] = (r.status == 200)
    except Exception:
        base["qdrant_up"] = False
    return gc.ok(**base)


def _ensure_collection():
    """Crée la collection si absente (idempotent). Retourne True si OK."""
    r = _req()
    if r is None:
        return False
    try:
        # existe déjà ?
        resp = r.get(f"{_url()}/collections/{_COLLECTION}", timeout=5)
        if resp.status_code == 200:
            return True
    except Exception:
        pass
    # créer
    try:
        r.put(
            f"{_url()}/collections/{_COLLECTION}",
            json={"vectors": {"size": 768, "distance": "Cosine"}},
            timeout=5,
        )
        return True
    except Exception:
        return False


def upsert(chunks: List[dict]) -> dict:
    """Pousse des chunks (avec embeddings) dans Qdrant.

    Chunk attendu : {id, text, embedding: [...], source, ...}
    Retourne {ok, upserted, error?}.
    """
    if not enabled():
        return gc.err("Qdrant désactivé", code="qdrant_disabled")
    if not _ensure_collection():
        return gc.err("collection Qdrant indisponible", code="qdrant_down")
    r = _req()
    if r is None:
        return gc.err("requests indisponible", code="no_requests")
    points = []
    for c in chunks:
        emb = c.get("embedding")
        if not emb:
            continue
        points.append({
            "id": c.get("id", abs(hash(c.get("text", "")))),
            "vector": emb,
            "payload": {
                "text": c.get("text", ""),
                "source": c.get("source", ""),
                "chunk_index": c.get("chunk_index", 0),
            },
        })
    if not points:
        return gc.ok(upserted=0)
    try:
        resp = r.put(
            f"{_url()}/collections/{_COLLECTION}/points",
            json={"points": points},
            timeout=10,
        )
        if resp.status_code in (200, 201):
            return gc.ok(upserted=len(points))
        return gc.err(f"upsert status {resp.status_code}", code="upsert_fail")
    except Exception as e:
        return gc.err(f"upsert: {e}", code="upsert_error")


def search(query: str, limit: int = 5, query_vector: Optional[List[float]] = None) -> dict:
    """Recherche sémantique dans Qdrant.

    query_vector fourni par l'appelant (rag_docs._embed_texts). Si absent,
    tente de le calculer via rag_docs si disponible. Retourne {ok, results}.
    """
    if not enabled():
        return gc.err("Qdrant désactivé", code="qdrant_disabled")
    r = _req()
    if r is None:
        return gc.err("requests indisponible", code="no_requests")
    # embedding de la requête
    if query_vector is None:
        try:
            from modules.rag_docs import _embed_texts
            ev = _embed_texts([query])
            query_vector = ev[0] if ev else None
        except Exception:
            query_vector = None
    if not query_vector:
        return gc.err("embedding requête impossible", code="no_embed")
    try:
        resp = r.post(
            f"{_url()}/collections/{_COLLECTION}/points/search",
            json={"vector": query_vector, "limit": limit,
                  "with_payload": True, "with_vector": False},
            timeout=10,
        )
        if resp.status_code != 200:
            return gc.err(f"search status {resp.status_code}", code="search_fail")
        raw = resp.json().get("result", [])
        results = [{
            "text": h.get("payload", {}).get("text", ""),
            "source": h.get("payload", {}).get("source", ""),
            "score": round(float(h.get("score", 0.0)), 4),
        } for h in raw]
        return gc.ok(results=results, backend="qdrant")
    except Exception as e:
        return gc.err(f"search: {e}", code="search_error")


if __name__ == "__main__":
    print(json.dumps(status(), indent=2))
