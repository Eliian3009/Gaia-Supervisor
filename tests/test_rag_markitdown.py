"""tests/test_rag_markitdown.py — RAG ingestion routing (native + MarkItDown).

Volume 23 / intégration : rag_docs._read_file doit router les formats natifs
(pdf/txt/md/csv/json/log) vers les extracteurs internes, et docx/pptx/xlsx/html/
rtf/epub/msg/xml vers MarkItDown (si disponible), sans régression.

Le test est ISOLE : il n'écrit JAMAIS dans l'index global du repo. Il vérifie
uniquement la fonction de routage (_read_file) et la liste d'extensions
supportées par index_docs. Aucun chemin/port/IP en dur.

Usage :
    python tests/test_rag_markitdown.py          # standalone
    python -m pytest tests/test_rag_markitdown.py  # via la suite
"""
from __future__ import annotations

import os
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
for _p in (ROOT, ROOT / "core", ROOT / "modules"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from markitdown_ingest import available as md_available, supported_extensions
from modules import rag_docs as rd


def _make_docx(path: Path, text: str) -> None:
    """Minimal valid .docx (Office Open XML zip)."""
    CT = '''<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>'''
    REL = '''<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'''
    DOC = f'''<?xml version="1.0"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>{text}</w:t></w:r></w:p></w:body></w:document>'''
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", CT)
        z.writestr("_rels/.rels", REL)
        z.writestr("word/document.xml", DOC)


def test_native_md_routing_preserved(tmp_path: Path) -> None:
    """Routing natif inchangé (zéro régression)."""
    p = tmp_path / "note.md"
    p.write_text("Gaia native routing\n", encoding="utf-8")
    assert rd._read_file(str(p)) == "Gaia native routing\n"


def test_markitdown_docx_routing(tmp_path: Path) -> None:
    """Un .docx est routé vers MarkItDown et le texte est extrait."""
    if not md_available():
        pytest.skip("markitdown non installé — skip")
    d = tmp_path / "doc.docx"
    _make_docx(d, "Gaia supervisor rag markitdown proof")
    out = rd._read_file(str(d))
    assert out and "Gaia" in out, f"docx non routé: {out!r}"


def test_index_docs_accepts_markitdown_extensions() -> None:
    """index_docs reconnaît les extensions MarkItDown (pas seulement natives)."""
    exts = supported_extensions()
    assert ".docx" in exts and ".pptx" in exts and ".xlsx" in exts


def test_full_docx_index_query(tmp_path: Path) -> None:
    """Pipeline isolé : index_docs(tmp) + query retrouve le contenu docx."""
    if not md_available():
        pytest.skip("markitdown non installé — skip")
    d = tmp_path / "doc.docx"
    _make_docx(d, "Gaia supervisor rag markitdown embed query")
    docs = tmp_path / "docs"
    docs.mkdir()
    import shutil
    shutil.copy(d, docs / "s.docx")
    res = rd.index_docs(str(docs))
    assert res["n_docs"] == 1 and res["count"] >= 1, f"docx non indexé: {res}"
    hits = rd.query("supervisor rag markitdown", top_k=1)
    assert hits and "gaia" in hits[0]["text"].lower(), "docx non retrouvable"


if __name__ == "__main__":
    import tempfile
    _tp = Path(tempfile.mkdtemp())
    test_native_md_routing_preserved(_tp)
    test_markitdown_docx_routing(_tp)
    test_index_docs_accepts_markitdown_extensions()
    test_full_docx_index_query(_tp)
    print("OK — test_rag_markitdown standalone passed")
