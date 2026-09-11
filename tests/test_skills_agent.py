"""Tests Agent Skills (SKILL.md) integration."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))


def test_discover_skill_md_catalog():
    from core.skills import discover_skills, list_skills, match_skills, get_skill

    skills = discover_skills()
    names = {s.name for s in skills}
    assert "wifi-force" in names
    assert "trust-zero" in names
    assert "rag-query" in names
    assert "cluster-status" in names
    assert "maj1-inject" in names

    listed = list_skills()
    assert listed["ok"] is True
    assert listed["count"] >= 5
    names_listed = {s["name"] for s in listed["skills"]}
    assert "README" not in names_listed

    matched = match_skills("force wifi connexion", limit=3)
    assert matched["ok"] is True
    assert matched["count"] >= 1
    assert matched["hits"][0]["name"] == "wifi-force"

    one = get_skill("trust-zero")
    assert one["ok"] is True
    assert "Trust=0" in (one.get("body") or "")


def test_frontmatter_name_matches_folder():
    from core.skills import discover_skills

    for s in discover_skills():
        if s.format == "skill.md":
            parent = Path(s.path).parent.name
            if s.name == parent:
                continue
            # Skills imbriqués : pentest-lab/nmap → name pentest-nmap (table du SKILL parent)
            grand = Path(s.path).parent.parent.name
            prefix = grand[: -len("-lab")] if grand.endswith("-lab") else grand
            assert s.name == f"{prefix}-{parent}", (
                f"name={s.name!r} folder={parent!r} parent={grand!r}"
            )


def test_tool_registry_exposes_skills_tools():
    from kernel.tool import reset_tool_registry, get_tool_registry

    reset_tool_registry()
    reg = get_tool_registry()
    assert reg.get("skills_list") is not None
    assert reg.get("skills_match") is not None
    res = reg.call("skills_list")
    assert res.get("ok") is True
    assert res.get("count", 0) >= 5
