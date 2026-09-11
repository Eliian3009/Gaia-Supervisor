"""tests/test_v120_qdrant.py — V120 Qdrant backend principal RAG (v2.0).

Volume 3 du plan long terme. Valide qdrant_index.py : enabled() via gc.cfg,
upsert + search réels (container Qdrant UP sur 127.0.0.1:6333), et refus
propre si désactivé. Aucune IP en dur (via gc.cfg). requests paresseux.

Usage :
    python tests/test_v120_qdrant.py
    python -m pytest tests/test_v120_qdrant.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
for p in (str(ROOT / "core"), str(ROOT / "modules")):
    if p not in sys.path:
        sys.path.insert(0, p)


class _FakeGC:
    _store = {"qdrant_enabled": True, "qdrant_url": "http://127.0.0.1:6333"}
    @classmethod
    def cfg(cls, k, d=None):
        return cls._store.get(k, d)
    @classmethod
    def ok(cls, **kw):
        return {"ok": True, **kw}
    @classmethod
    def err(cls, msg, code=None):
        return {"ok": False, "error": msg, "code": code}
_GC_ORIG = sys.modules.get("gaia_common")
sys.modules["gaia_common"] = _FakeGC

import modules.qdrant_index as qi


@pytest.mark.network
def test_enabled_and_status(monkeypatch):
    monkeypatch.setenv("GAIA_QDRANT_LIVE", "1")
    assert qi.enabled() is True
    st = qi.status()
    assert st["enabled"] is True
    assert st["qdrant_up"] is True


@pytest.mark.network
def test_upsert_and_search(monkeypatch):
    monkeypatch.setenv("GAIA_QDRANT_LIVE", "1")
    emb = [0.1] * 768
    chunks = [
        {"id": 1, "text": "Gaia-Opal supervise les captures via le Mini-PC",
         "source": "doc1.md", "chunk_index": 0, "embedding": emb},
        {"id": 2, "text": "Ollama tourne sur le PC Puissance pour l'inference",
         "source": "doc2.md", "chunk_index": 0, "embedding": emb},
    ]
    up = qi.upsert(chunks)
    assert up.get("ok"), f"upsert: {up}"
    assert up.get("upserted") == 2
    res = qi.search("supervision captures Mini-PC", query_vector=emb, limit=2)
    assert res.get("ok"), f"search: {res}"
    assert res["backend"] == "qdrant"
    assert len(res["results"]) >= 1


def test_disabled_refuses():
    _FakeGC._store["qdrant_enabled"] = False
    assert qi.enabled() is False
    dis = qi.search("x")
    assert dis.get("ok") is False
    assert dis.get("code") == "qdrant_disabled"
    _FakeGC._store["qdrant_enabled"] = True  # restore for other tests


if __name__ == "__main__":
    test_disabled_refuses()
    print("OK — test_v120_qdrant disabled path (live: pytest -m network)")

# Restaure le vrai gaia_common pour les tests suivants (isolation collect)
if _GC_ORIG is None:
    sys.modules.pop("gaia_common", None)
else:
    sys.modules["gaia_common"] = _GC_ORIG
