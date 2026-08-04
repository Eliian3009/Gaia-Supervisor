# Qdrant — index vectoriel RAG (v2.0 squelette)

"""Index Qdrant local pour RAG (v2.0 — complète / remplace FAISS)."""
from __future__ import annotations

import gaia_common as gc


def enabled() -> bool:
    return bool(gc.cfg("qdrant_enabled", False))


def status() -> dict:
    return gc.ok(
        enabled=enabled(),
        phase="v2.0-skeleton",
        url=gc.cfg("qdrant_url", "http://127.0.0.1:6333"),
    )


def search(query: str, limit: int = 5) -> dict:
    if not enabled():
        return gc.err("Qdrant désactivé — qdrant_enabled dans gaia.json", code="qdrant_disabled")
    return gc.err("Recherche Qdrant — v2.0 à venir", code="not_implemented")
