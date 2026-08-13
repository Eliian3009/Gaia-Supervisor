"""tests/test_v179_devdocs.py — V179 : docs développeurs.

Valide core/devdocs.py (analyse statique ast, zéro exécution) :
  1. generate() extrait les fonctions publiques d'un module réel.
  2. Les fonctions privées (_xxx) sont exclues.
  3. to_markdown() rend un Markdown lisible avec les signatures.
  4. write_docs() écrit docs/API-AUTO.md (bac à sable).
  5. Un module inexistant est signalé, jamais d'exception.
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
    base = Path(tempfile.mkdtemp(prefix="hv_docs_"))
    (base / "docs").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def test_generate_extrait_publiques():
    from core import devdocs as dd
    doc = dd.generate(["core/webhooks"], root=ROOT)
    assert doc["ok"] is True
    fns = {f["name"] for f in doc["modules"]["core/webhooks"]["functions"]}
    assert "register" in fns and "emit" in fns
    assert "_private" not in fns


def test_exclut_privees():
    from core import devdocs as dd
    doc = dd.generate(["core/trust_guard"], root=ROOT)
    fns = {f["name"] for f in doc["modules"]["core/trust_guard"]["functions"]}
    # aucune fonction commençant par _ dans les publiques
    assert not any(f.startswith("_") for f in fns)


def test_markdown_contient_signatures():
    from core import devdocs as dd
    doc = dd.generate(["core/multiuser"], root=ROOT)
    md = dd.to_markdown(doc)
    assert "# API Auto-Générée" in md
    assert "add_user" in md
    assert "`add_user" in md  # signature formatée en code inline


def test_write_docs():
    base = _sandbox()
    try:
        from core import devdocs as dd
        r = dd.write_docs(str(base / "docs" / "API-AUTO.md"),
                          module_names=["core/webhooks", "core/multiuser"], root=ROOT)
        assert r.get("ok") is True
        assert Path(r["path"]).is_file()
        assert "API Auto-Générée" in Path(r["path"]).read_text(encoding="utf-8")
    finally:
        _cleanup(base)


def test_module_inexistant_signale():
    from core import devdocs as dd
    doc = dd.generate(["core/module_inexistant_xyz"], root=ROOT)
    assert doc["modules"]["core/module_inexistant_xyz"].get("error")


if __name__ == "__main__":
    test_generate_extrait_publiques()
    test_exclut_privees()
    test_markdown_contient_signatures()
    test_write_docs()
    test_module_inexistant_signale()
    print("OK — test_v179_devdocs standalone passed")