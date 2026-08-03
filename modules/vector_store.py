"""vector_store.py - Store vecteurs LOCAL pour Gaia RAG (Maj1).

Persiste des embeddings/chunks sous GAIA_BASE/memory/vectors.
100% offline : similarité cosinus locale, pas d'API cloud.
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path
from typing import Any

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    from core import gaia_common as gc

STORE_DIR = Path(gc.GAIA_BASE) / "memory" / "vectors"
INDEX_FILE = STORE_DIR / "index.json"


def info() -> dict:
    """Métadonnées du module vector_store (injection Maj1)."""
    return gc.ok(
        module="vector_store",
        offline=True,
        store=str(STORE_DIR),
        dep="stdlib",
        description="Store vecteurs local (cosinus) sous GAIA_BASE/memory/vectors",
    )


def status() -> dict:
    """État du store (nombre d'entrées)."""
    STORE_DIR.mkdir(parents=True, exist_ok=True)
    data = _load()
    return gc.ok(entries=len(data.get("items", [])), path=str(INDEX_FILE))


def _load() -> dict:
    if not INDEX_FILE.exists():
        return {"items": []}
    try:
        return json.loads(INDEX_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"items": []}


def _save(data: dict) -> None:
    STORE_DIR.mkdir(parents=True, exist_ok=True)
    INDEX_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _tokenize(text: str) -> list[str]:
    return [t for t in "".join(c.lower() if c.isalnum() else " " for c in text).split() if t]


def _bag_vector(text: str, vocab: list[str] | None = None) -> tuple[list[str], list[float]]:
    tokens = _tokenize(text)
    if vocab is None:
        vocab = sorted(set(tokens))
    counts = {t: 0.0 for t in vocab}
    for t in tokens:
        if t in counts:
            counts[t] += 1.0
    return vocab, [counts[t] for t in vocab]


def _cosine(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1e-9
    nb = math.sqrt(sum(y * y for y in b)) or 1e-9
    return dot / (na * nb)


def upsert(doc_id: str, text: str, meta: dict | None = None) -> dict:
    """Ajoute ou met à jour un document textuel dans le store local."""
    if not doc_id or not text:
        return gc.err("doc_id et text requis", code="invalid_args")
    data = _load()
    items = [i for i in data.get("items", []) if i.get("id") != doc_id]
    vocab, vec = _bag_vector(text)
    items.append({
        "id": doc_id,
        "text": text[:8000],
        "vocab": vocab,
        "vector": vec,
        "meta": meta or {},
        "updated": time.time(),
    })
    data["items"] = items
    _save(data)
    return gc.ok(id=doc_id, dim=len(vec), entries=len(items))


def query(text: str, top_k: int = 5) -> dict:
    """Recherche les chunks les plus proches (bag-of-words cosinus)."""
    data = _load()
    items = data.get("items", [])
    if not items:
        return gc.ok(hits=[], count=0)
    scored = []
    for item in items:
        vocab = item.get("vocab") or []
        _, qv = _bag_vector(text, vocab)
        score = _cosine(qv, item.get("vector") or [])
        scored.append({
            "id": item["id"],
            "score": round(score, 4),
            "text": item.get("text", "")[:240],
            "meta": item.get("meta", {}),
        })
    scored.sort(key=lambda x: x["score"], reverse=True)
    hits = scored[: max(1, int(top_k))]
    return gc.ok(hits=hits, count=len(hits))


def clear() -> dict:
    """Vide le store local."""
    _save({"items": []})
    return gc.ok(cleared=True)
