"""
tests/test_v241_family_report.py — V241 : Rapport global par famille.

Valide modules/family_report.py (GAIA_TEST_MODE=1 → simulation) :
  1. generate_report() → ok + version 3.0.0-opal + total_features > 0.
  2. Chaque famille a des rows non vides.
  3. to_markdown() → contient tableaux Markdown + icônes.
  4. blocked == 0 (aucune fonctionnalité bloquante).
  5. Toutes les familles de dashboard_families sont couvertes.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ["GAIA_TEST_MODE"] = "1"
os.environ["PYTHONPATH"] = ""

ROOT = Path(r"C:/Users/sangoku/Documents/Gaia-Opal-Work")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, f"{ROOT}/core")


def test_generate_report():
    from modules import family_report as fr
    r = fr.generate_report()
    assert r["ok"] is True
    assert r["version"] == "3.0.0-opal"
    assert r["total_features"] > 0
    assert r["blocked"] == 0


def test_families_rows():
    from modules import family_report as fr
    r = fr.generate_report()
    for fid, fam in r["families"].items():
        assert fam["count"] > 0
        assert len(fam["rows"]) == fam["count"]


def test_markdown():
    from modules import family_report as fr
    md = fr.to_markdown()
    assert "# 📊 Rapport" in md
    assert "| Fonction | Vol | Statut | Conseil |" in md
    assert "✅ Livré" in md


def test_blocked_zero():
    from modules import family_report as fr
    r = fr.generate_report()
    assert r["blocked"] == 0


def test_all_families_covered():
    from modules import family_report as fr
    from modules.dashboard_families import FAMILIES
    r = fr.generate_report()
    for fid in FAMILIES:
        assert fid in r["families"]


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
