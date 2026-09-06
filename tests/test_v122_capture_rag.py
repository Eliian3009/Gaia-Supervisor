"""tests/test_v122_capture_rag.py — V122 RAG capture temps-réel (ingest_capture).

Volume 3 du plan long terme. Valide rag_docs.ingest_capture() : indexe UN
fichier capturé à la volée (append à l'index existant, pas de rebuild), la
query retrouve le contenu, la source du hit cite le fichier capture. Aucun
chemin en dur (tempfile). Erreur propre si fichier inexistant.

Usage :
    python tests/test_v122_capture_rag.py
    python -m pytest tests/test_v122_capture_rag.py
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
for p in (str(ROOT / "core"), str(ROOT / "modules")):
    if p not in sys.path:
        sys.path.insert(0, p)


class _FakeGC:
    """Stub complet gaia_common pour rag_docs (autonome, isolé des autres tests)."""
    GAIA_BASE = ROOT
    PATHS = {}

    @classmethod
    def cfg(cls, k, d=None):
        return d

    @classmethod
    def path(cls, name):
        d = ROOT / "state" / name
        d.mkdir(parents=True, exist_ok=True)
        return d

    @classmethod
    def ollama_host_port(cls):
        return "127.0.0.1", 11434

_GC_ORIG = sys.modules.get("gaia_common")
sys.modules["gaia_common"] = _FakeGC  # force écrasement (isolation pytest)
import modules.rag_docs as rd  # noqa: E402 — import APRÈS l'écrasement du stub


def _capture_file() -> Path:
    d = Path(tempfile.mkdtemp(prefix="hv_cap_"))
    p = d / "capture-20260810.txt"
    p.write_text("Capture temps reel: la camera du Mini-PC a detecte une personne a 14h32.",
                 encoding="utf-8")
    return p


def test_ingest_capture_appends():
    p = _capture_file()
    try:
        res = rd.ingest_capture(str(p))
        assert res.get("ok"), f"ingest: {res}"
        assert res["added"] >= 1
        assert res["source"] == "capture-20260810.txt"
    finally:
        import shutil
        shutil.rmtree(p.parent, ignore_errors=True)


def test_query_finds_capture():
    p = _capture_file()
    try:
        rd.ingest_capture(str(p))
        hits = rd.query("camera Mini-PC detecte personne", top_k=3)
        assert any("camera" in h["text"].lower() for h in hits)
        assert any("capture-20260810" in h["source"] for h in hits)
    finally:
        import shutil
        shutil.rmtree(p.parent, ignore_errors=True)


def test_ingest_missing_file_graceful():
    res = rd.ingest_capture("C:/nope/inexistant.txt")
    assert res.get("ok") is False
    assert "introuvable" in res["error"]


if __name__ == "__main__":
    test_ingest_capture_appends()
    test_query_finds_capture()
    test_ingest_missing_file_graceful()
    print("OK — test_v122_capture_rag standalone passed")

# Restaure le vrai gaia_common pour les tests suivants (isolation collect)
if _GC_ORIG is None:
    sys.modules.pop("gaia_common", None)
else:
    sys.modules["gaia_common"] = _GC_ORIG
