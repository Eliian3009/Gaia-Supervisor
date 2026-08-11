"""tests/test_v173_skill_market.py — V173 : skills communautaires.

Valide core/skill_market.py (bac à sable GAIA_BASE temp, isolé) :
  1. publish_skill valide le nom et stocke le contenu markdown (dédup).
  2. search_skills retrouve par nom/description/catégorie.
  3. install_skill écrit <dest>/<name>/SKILL.md (jamais d'exécution).
  4. Nom invalide / contenu vide refusés (Trust=0).
  5. remove_skill retire du catalogue.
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
    base = Path(tempfile.mkdtemp(prefix="hv_sk_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def test_publish_dedup():
    base = _sandbox()
    try:
        from core import skill_market as sm
        r = sm.publish_skill("scan-reseau", "# Scan réseau\n\nUtilise ping sweep...",
                             description="Inventaire réseau", author="julien")
        assert r.get("ok") is True, r
        r2 = sm.publish_skill("scan-reseau", "# autre")
        assert r2.get("ok") is False  # dédup
        assert sm.status()["skills"] == 1
    finally:
        _cleanup(base)


def test_nom_invalide_et_contenu_vide():
    base = _sandbox()
    try:
        from core import skill_market as sm
        assert sm.publish_skill("Mauvais Nom!", "x").get("ok") is False
        assert sm.publish_skill("", "x").get("ok") is False
        assert sm.publish_skill("ok-nom", "   ").get("ok") is False
        assert sm.status()["skills"] == 0
    finally:
        _cleanup(base)


def test_search():
    base = _sandbox()
    try:
        from core import skill_market as sm
        sm.publish_skill("scan-reseau", "# Scan", description="inventaire IP")
        sm.publish_skill("backup-docs", "# Backup", description="sauvegarde")
        hits = sm.search_skills("inventaire")
        assert len(hits) == 1 and hits[0]["name"] == "scan-reseau"
        # le contenu n'est pas exposé dans les résultats de recherche
        assert "content" not in hits[0]
        # recherche par nom
        hits2 = sm.search_skills("backup")
        assert len(hits2) == 1
    finally:
        _cleanup(base)


def test_install_ecrit_skillmd():
    base = _sandbox()
    try:
        from core import skill_market as sm
        r = sm.publish_skill("mon-skill", "# Mon skill\n\n## Usage\n", description="d")
        assert r.get("ok") is True
        dest = base / "skills_dest"
        ir = sm.install_skill(r["id"], str(dest))
        assert ir.get("ok") is True, ir
        target = dest / "mon-skill" / "SKILL.md"
        assert target.is_file()
        assert "# Mon skill" in target.read_text(encoding="utf-8")
        # double installation refusée
        ir2 = sm.install_skill(r["id"], str(dest))
        assert ir2.get("ok") is False
    finally:
        _cleanup(base)


def test_remove():
    base = _sandbox()
    try:
        from core import skill_market as sm
        r = sm.publish_skill("a-supprimer", "contenu", description="x")
        rm = sm.remove_skill(r["id"])
        assert rm.get("ok") is True
        assert sm.status()["skills"] == 0
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_publish_dedup()
    test_nom_invalide_et_contenu_vide()
    test_search()
    test_install_ecrit_skillmd()
    test_remove()
    print("OK — test_v173_skill_market standalone passed")