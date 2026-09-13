"""RAG Documents — branché dans le registre Opal + smoke index/recherche."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT / "core"))
    sys.path.insert(0, str(ROOT / "modules"))


def test_rag_registered_in_opal_nav():
    from apps.registry import EXPERT_NAV_GROUPS, get_app

    spec = get_app("rag")
    assert spec is not None
    assert spec.factory_path == "apps.rag.panel"
    assert spec.class_name == "RagPanel"
    savior = dict(EXPERT_NAV_GROUPS)["📁 Savoir & Documents"]
    assert "rag" in savior


def test_rag_home_shortcut_exists():
    text = (ROOT / "ui" / "gaia_minimal.py").read_text(encoding="utf-8")
    assert '"Mes documents"' in text
    assert 'open_app_requested.emit("rag")' in text


def test_rag_smoke_index_and_query(tmp_path, monkeypatch):
    monkeypatch.setenv("GAIA_BASE", str(tmp_path))
    (tmp_path / "docs").mkdir()
    (tmp_path / "memory").mkdir()
    sample = tmp_path / "docs" / "note-confiance.txt"
    sample.write_text(
        "Gaia-Opal indexe les documents locaux pour la recherche sémantique TRUST=0.\n",
        encoding="utf-8",
    )

    import importlib
    import gaia_common as gc

    importlib.reload(gc)
    import modules.rag_docs as rd

    importlib.reload(rd)

    ingested = rd.ingest_capture(str(sample))
    assert ingested.get("ok") is True
    assert ingested.get("added", 0) >= 1

    hits = rd.docs_query("recherche sémantique TRUST", top_k=3)
    assert hits
    blob = " ".join(h.get("text", "") for h in hits).lower()
    assert "trust" in blob or "sémantique" in blob or "documents" in blob
