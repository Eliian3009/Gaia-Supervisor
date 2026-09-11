"""Gaialyzer check_names — conventions réelles du dépôt (pas un rename massif).

Les 7 skills Gaia natifs (runbook_rag, …) sont en snake_case volontaire :
elles collent aux modules Python et évitent la collision `code_review`
vs `engineering/code-review`.

Les skills pentest imbriqués gardent le nom produit `pentest-<outil>`
alors que le dossier feuille est `<outil>` (table du SKILL parent).
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from kernel.audit import Gaialyzer


def test_repo_skill_names_have_zero_failures():
    g = Gaialyzer(str(ROOT))
    g.check_names()
    names = [(p, r) for tag, p, r in g.failures if tag == "names"]
    assert names == [], names


def test_nested_pentest_product_names_are_intentional():
    g = Gaialyzer(str(ROOT))
    g.check_names()
    nmap = ROOT / "skills" / "pentest-lab" / "nmap" / "SKILL.md"
    assert nmap.is_file()
    fm = g._read_frontmatter(nmap)
    assert fm.get("name") == "pentest-nmap"
