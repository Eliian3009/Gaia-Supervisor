"""tests/test_v167_unified_memory.py — V167 : mémoire unifiée.

Valide core/unified_memory.py (bac à sable GAIA_BASE temp, isolé) :
  1. remember() écrit dans chacune des 3 mémoires (episodic/semantic/profile).
  2. recall() fusionne et trie les résultats multi-sources.
  3. Une source en panne ne casse pas les autres (dégradation silencieuse).
  4. source inconnue refusée ; requête vide refusée.
  5. status() reflète les 3 mémoires sans crash.
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _sandbox():
    base = Path(tempfile.mkdtemp(prefix="hv_um_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def test_remember_trois_memoires():
    base = _sandbox()
    try:
        from core import unified_memory as um
        r1 = um.remember("episodic", evt="détection caméra salon", detail="chat")
        assert r1.get("ok") is True, r1
        r2 = um.remember("semantic", text="Gaia préfère le ton léger",
                         category="pref")
        assert r2.get("ok") is True, r2
        r3 = um.remember("profile", key="theme", value="sombre")
        assert r3.get("ok") is True, r3
        # source inconnue refusée
        r4 = um.remember("inconnue", evt="x")
        assert r4.get("ok") is False
    finally:
        _cleanup(base)


def test_recall_fusionne_sources():
    base = _sandbox()
    try:
        from core import unified_memory as um
        um.remember("episodic", evt="détection caméra salon", detail="chat")
        um.remember("semantic", text="Gaia préfère le ton léger", category="pref")
        r = um.recall("caméra salon")
        assert r.get("ok") is True
        assert r["count"] >= 1
        # la source épisodique doit ressortir
        sources = {x["source"] for x in r["results"]}
        assert "episodic" in sources
        assert all("text" in x and "score" in x for x in r["results"])
    finally:
        _cleanup(base)


def test_source_en_panne_degrade(monkeypatch):
    base = _sandbox()
    try:
        from core import unified_memory as um
        # fait tomber la mémoire sémantique (import lève)
        def boom():
            raise RuntimeError("memory_store KO")
        monkeypatch.setattr(um, "_semantic", boom)
        um.remember("episodic", evt="test panne")
        r = um.recall("test panne")
        assert r.get("ok") is True, "une source en panne ne doit pas tout casser"
        assert r["per_source"]["semantic"] == 0
        assert any(x["source"] == "episodic" for x in r["results"])
    finally:
        _cleanup(base)


def test_requete_vide_refusee():
    base = _sandbox()
    try:
        from core import unified_memory as um
        r = um.recall("   ")
        assert r.get("ok") is False
        assert r["results"] == []
    finally:
        _cleanup(base)


def test_status_sans_crash():
    base = _sandbox()
    try:
        from core import unified_memory as um
        st = um.status()
        assert st["module"] == "unified_memory.py"
        assert set(st["kinds"]) == {"episodic", "semantic", "profile"}
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_remember_trois_memoires()
    test_recall_fusionne_sources()
    test_source_en_panne_degrade()
    test_requete_vide_refusee()
    test_status_sans_crash()
    print("OK — test_v167_unified_memory standalone passed")