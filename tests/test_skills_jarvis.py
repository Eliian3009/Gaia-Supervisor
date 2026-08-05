"""Tests pont Jarvis portable → catalogue Gaia skills."""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))

import gaia_common as gc
from core.skills import (
    discover_jarvis_skills,
    discover_skills,
    jarvis_skills_enabled,
    registry_status,
)


def test_jarvis_disabled_by_default_without_registry(monkeypatch, tmp_path):
    monkeypatch.setattr(gc, "cfg", lambda k, d=None: {
        "jarvis_skills_enabled": False,
        "skills_registry_path": str(tmp_path / "missing.json"),
    }.get(k, d))
    assert jarvis_skills_enabled() is False
    assert discover_jarvis_skills() == []


def test_jarvis_toggle_map_import(monkeypatch):
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        skills_dir = base / "skills"
        skills_dir.mkdir()
        (skills_dir / "network").mkdir()
        (skills_dir / "network" / "SKILL.md").write_text(
            "---\nname: network\ndescription: Scan réseau Jarvis\n---\n\n# Network\n",
            encoding="utf-8",
        )
        (skills_dir / "git.py").write_text("# stub\n", encoding="utf-8")
        reg_json = base / "config" / "skills.json"
        reg_json.parent.mkdir(parents=True)
        reg_json.write_text(
            json.dumps({"skills": {"network": True, "git": True, "wiki": False}}),
            encoding="utf-8",
        )
        gaia_reg = base / "gaia_skills.json"
        gaia_reg.write_text(
            json.dumps({
                "jarvis_portable": {
                    "enabled": True,
                    "skills_json": str(reg_json),
                    "skills_dir": str(skills_dir),
                }
            }),
            encoding="utf-8",
        )
        monkeypatch.setattr(gc, "cfg", lambda k, d=None: {
            "jarvis_skills_enabled": True,
            "jarvis_skills_json": str(reg_json),
            "jarvis_skills_dir": str(skills_dir),
            "skills_registry_path": str(gaia_reg),
            "base_memory": str(base / "memory"),
        }.get(k, d))

        loaded = discover_jarvis_skills()
        names = {s.name for s in loaded}
        assert "network" in names
        assert "git" in names
        assert "wiki" not in names

        merged = discover_skills()
        assert any(s.name == "network" for s in merged)
        st = registry_status()
        assert st.get("ok") is True
        assert st.get("jarvis_registry_count") == 2
        assert st.get("jarvis_loaded_count") == 2


def test_jarvis_portable_skill_in_catalog():
    from core.skills import get_skill
    one = get_skill("jarvis-portable")
    assert one.get("ok") is True
    assert "Jarvis portable" in (one.get("body") or "")
