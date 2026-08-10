"""tests/test_v121_multisource.py — V121 RAG multi-sources (index_sources).

Volume 3 du plan long terme. Valide rag_docs.index_sources() : fusionne plusieurs
répertoires, conserve la 'source' d'origine par chunk, et reste rétro-compatible
avec index_docs(). Aucun chemin en dur (répertoires temp via tempfile).

Usage :
    python tests/test_v121_multisource.py
    python -m pytest tests/test_v121_multisource.py
"""
from __future__ import annotations

import os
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


def _make_sources():
    d1 = tempfile.mkdtemp(prefix="hv_s1_")
    d2 = tempfile.mkdtemp(prefix="hv_s2_")
    Path(d1, "a.md").write_text("# Titre Un\nContenu source un sur le Mini-PC.", encoding="utf-8")
    Path(d2, "b.txt").write_text("Contenu source deux sur le PC Puissance Ollama.", encoding="utf-8")
    return d1, d2


def test_index_sources_fusion():
    d1, d2 = _make_sources()
    try:
        res = rd.index_sources([d1, d2])
        assert res["n_docs"] == 2
        assert res["n_chunks"] >= 2
        idx = rd._load_index()
        sources = {c["source"] for c in idx["chunks"]}
        assert any("a.md" in s for s in sources)
        assert any("b.txt" in s for s in sources)
    finally:
        import shutil
        shutil.rmtree(d1, ignore_errors=True)
        shutil.rmtree(d2, ignore_errors=True)


def test_index_docs_retrocompat():
    d1, _ = _make_sources()
    try:
        res = rd.index_docs(d1)
        assert res["n_docs"] == 1
    finally:
        import shutil
        shutil.rmtree(d1, ignore_errors=True)


if __name__ == "__main__":
    test_index_sources_fusion()
    test_index_docs_retrocompat()
    print("OK — test_v121_multisource standalone passed")

# Restaure le vrai gaia_common pour les tests suivants (isolation collect)
if _GC_ORIG is None:
    sys.modules.pop("gaia_common", None)
else:
    sys.modules["gaia_common"] = _GC_ORIG
