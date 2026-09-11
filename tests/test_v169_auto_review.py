"""tests/test_v169_auto_review.py — V169 : code auto-revu.

Valide core/auto_review.py (SANS Ollama : reviewer mocké, zéro réseau) :
  1. review_files() revue une liste explicite et retourne {reviewed, skipped}.
  2. Un fichier introuvable / trop gros est signalé, pas crashé.
  3. summary() trie les findings P0/P1 par fichier+ligne.
  4. review_changed() retourne un rapport (ou 0 fichier, jamais d'erreur).
  5. La revue ne modifie JAMAIS les fichiers (lecture seule).
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _fake_reviewer(monkeypatch, tmp_path, findings=None):
    """Mocke modules/code_reviewer.review_file -> retourne findings."""
    import types
    fake = types.ModuleType("code_reviewer")
    def review_file(path, model=None, max_lines=2000, extra_prompt=None):
        f = Path(path)
        content = f.read_text(encoding="utf-8", errors="ignore")
        return {"ok": True, "file": f.name,
                "findings": findings or (
                    [{"severity": "P0", "line": 3, "rule": "injection_sql"}]
                    if "secret" in content else
                    [{"severity": "P1", "line": 1, "rule": "nommage"}])}
    fake.review_file = review_file
    monkeypatch.setitem(sys.modules, "modules.code_reviewer", fake)
    monkeypatch.setitem(sys.modules, "code_reviewer", fake)
    import modules as _modules
    monkeypatch.setattr(_modules, "code_reviewer", fake, raising=False)
    from core import auto_review as ar
    return ar


def test_review_files_liste(monkeypatch, tmp_path):
    a = tmp_path / "alpha.py"
    a.write_text("x = 1\n", encoding="utf-8")
    b = tmp_path / "beta.py"
    b.write_text("secret = 'valeur'\n", encoding="utf-8")
    ar = _fake_reviewer(monkeypatch, tmp_path)
    r = ar.review_files([a, b])
    assert r["ok"] is True
    assert r["count"] == 2
    assert all("file" in x for x in r["reviewed"])
    assert r["skipped"] == []


def test_fichier_introuvable_et_gros(monkeypatch, tmp_path):
    g = tmp_path / "gros.py"
    g.write_text("#" * 300_000, encoding="utf-8")  # > 200 Ko
    ar = _fake_reviewer(monkeypatch, tmp_path)
    r = ar.review_files([tmp_path / "absent.py", g])
    assert r["ok"] is True
    reasons = {s["reason"] for s in r["skipped"]}
    assert "introuvable" in reasons
    assert "trop gros" in reasons
    assert r["count"] == 0


def test_summary_p0_p1(monkeypatch, tmp_path):
    a = tmp_path / "a.py"
    a.write_text("secret = 'x'\n", encoding="utf-8")
    b = tmp_path / "b.py"
    b.write_text("y = 2\n", encoding="utf-8")
    ar = _fake_reviewer(monkeypatch, tmp_path)
    r = ar.review_files([a, b])
    s = ar.summary(r)
    assert s["count_p0"] == 1  # a.py contient « secret »
    assert s["count_p1"] == 1  # b.py -> P1 nommage
    assert s["p0"][0]["file"].endswith("a.py")


def test_review_changed_jamais_erreur(monkeypatch, tmp_path):
    ar = _fake_reviewer(monkeypatch, tmp_path)
    r = ar.review_changed(tag="v0.0.0-inexistant")
    assert r["ok"] is True  # soit des fichiers, soit count=0 — jamais d'erreur


def test_revue_lecture_seule(monkeypatch, tmp_path):
    a = tmp_path / "a.py"
    a.write_text("x = 1\n", encoding="utf-8")
    before = a.read_text(encoding="utf-8")
    ar = _fake_reviewer(monkeypatch, tmp_path)
    ar.review_files([a])
    assert a.read_text(encoding="utf-8") == before, "la revue ne doit jamais écrire"


if __name__ == "__main__":
    print("Note: tests unitaires via pytest (monkeypatch reviewer)")
