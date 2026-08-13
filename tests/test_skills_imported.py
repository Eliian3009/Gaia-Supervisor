"""Tests skills importés depuis Projet-JARVIS (MIT) — désormais natifs Gaia.

Les skills GAIA (kill_coding, network_sweep, cyber_audit, code_review,
runbook_rag, quality_audit, loop_engineering) sont des Skills Gaia natifs sous
skills/<id>/SKILL.md. Aucun pont externe ne subsiste.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))

from core.skills import discover_skills, registry_status

GAIA_SKILLS = {
    "kill_coding",
    "network_sweep",
    "cyber_audit",
    "code_review",
    "runbook_rag",
    "quality_audit",
    "loop_engineering",
}


def test_gaia_skills_present_as_native():
    merged = discover_skills()
    names = {s.name for s in merged}
    assert GAIA_SKILLS.issubset(names), f"skills GAIA manquants: {GAIA_SKILLS - names}"


def test_registry_status_has_no_gaia_fields():
    st = registry_status()
    assert st.get("ok") is True
    # Tout résidu du pont Gaia doit avoir disparu
    assert "gaia_enabled" not in st
    assert "gaia_registry_count" not in st
    assert "gaia_loaded_count" not in st
    assert "gaia_error" not in st
    assert st.get("merged_count", 0) >= len(GAIA_SKILLS)
