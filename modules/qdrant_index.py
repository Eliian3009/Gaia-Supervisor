"""Index Qdrant local pour RAG — RÉSERVÉ v2.0 (non actif).

Le RAG ACTIF de Gaia est modules/rag_docs.py : recherche hybride
(embeddings locaux Ollama + fallback lexical BM25-like), citations sourcees
(champ 'source' par resultat), index sous gc.path('memory')/rag_index.json —
zero chemin en dur.

Ce module garde le contrat d'API (enabled/status/search) pour la v2.0.
Tant que 'qdrant_enabled' est False dans gaia.json, search() refuse
proprement ; aucune donnee ne part vers un serveur externe (Trust=0).
"""
from __future__ import annotations

import gaia_common as gc


def enabled() -> bool:
    return bool(gc.cfg("qdrant_enabled", False))


def status() -> dict:
    return gc.ok(
        enabled=enabled(),
        phase="v2.0-reserve",
        url=gc.cfg("qdrant_url", "http://127.0.0.1:6333"),
    )


def search(query: str, limit: int = 5) -> dict:
    if not enabled():
        return gc.err("Qdrant désactivé — qdrant_enabled dans gaia.json", code="qdrant_disabled")
    return gc.err("Recherche Qdrant — v2.0 à venir", code="not_implemented")
