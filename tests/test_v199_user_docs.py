"""tests/test_v199_user_docs.py — V199 : documentation utilisateur.

Valide core/user_docs.py (génération + recherche, zéro réseau) :
  1. build_guide() écrit un fichier markdown avec les sections.
  2. topics() liste les sujets.
  3. search() trouve un terme présent (ex: '2FA').
  4. search() retourne 0 hit pour terme absent.
  5. le guide généré contient au moins 5 sections.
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
    return Path(tempfile.mkdtemp(prefix="hv_ud_"))


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)


def test_build_guide():
    base = _sandbox()
    try:
        from core import user_docs as ud
        r = ud.build_guide(str(base / "USER-GUIDE.md"))
        assert r["ok"] is True
        assert (base / "USER-GUIDE.md").exists()
    finally:
        _cleanup(base)


def test_topics():
    from core import user_docs as ud
    assert len(ud.topics()) >= 5


def test_search_trouve():
    from core import user_docs as ud
    r = ud.search("2FA")
    assert r["count"] >= 1
    assert r["hits"][0]["topic"] == "securite"


def test_search_absent():
    from core import user_docs as ud
    r = ud.search("xyzqwerty123")
    assert r["count"] == 0


def test_sections_nb():
    base = _sandbox()
    try:
        from core import user_docs as ud
        ud.build_guide(str(base / "UG.md"))
        text = (base / "UG.md").read_text(encoding="utf-8")
        assert text.count("## ") >= 5
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_build_guide()
    test_topics()
    test_search_trouve()
    test_search_absent()
    test_sections_nb()
    print("OK — test_v199_user_docs standalone passed")
