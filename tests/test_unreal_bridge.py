"""Tests pont Unreal × Hermes."""
from __future__ import annotations

import os

import pytest


@pytest.fixture(autouse=True)
def unreal_sim(monkeypatch):
    monkeypatch.setenv("GAIA_UNREAL_BACKEND", "sim")
    monkeypatch.delenv("GAIA_BASE", raising=False)


def test_unreal_status_sim():
    from modules.unreal_bridge import unreal_status

    res = unreal_status()
    assert res["ok"] is True
    assert res.get("backend") == "sim"


def test_unreal_project_info_sim():
    from modules.unreal_bridge import unreal_project_info

    res = unreal_project_info()
    assert res["ok"] is True
    assert "modules" in res


def test_unreal_list_source_sim():
    from modules.unreal_bridge import unreal_list_source

    res = unreal_list_source()
    assert res["ok"] is True
    assert res.get("count", 0) >= 1


def test_unreal_read_source_sim():
    from modules.unreal_bridge import unreal_read_source

    res = unreal_read_source("Source/GaiaDemo/GaiaDemoCharacter.h")
    assert res["ok"] is True
    assert "content" in res


def test_unreal_write_requires_confirm():
    from modules.unreal_bridge import unreal_write_source

    res = unreal_write_source("Source/X.h", "// test", confirm=False)
    assert res["ok"] is False
    assert res.get("code") == "trust_required"


def test_unreal_write_sim_with_confirm():
    from modules.unreal_bridge import unreal_write_source

    res = unreal_write_source("Source/X.h", "// test", confirm=True)
    assert res["ok"] is True
    assert res.get("mutated") is True


def test_unreal_remote_call_sim():
    from modules.unreal_bridge import unreal_remote_call

    res = unreal_remote_call("/Game/Maps/Level", "SomeFunc", {"x": 1})
    assert res["ok"] is True


def test_unreal_build_sim():
    from modules.unreal_bridge import unreal_build

    res = unreal_build()
    assert res["ok"] is True


def test_unreal_generate_cpp_empty_prompt():
    from modules.unreal_bridge import unreal_generate_cpp

    res = unreal_generate_cpp("")
    assert res["ok"] is False


def test_skill_exists():
    from pathlib import Path

    skill = Path(__file__).resolve().parents[1] / "skills" / "unreal-hermes" / "SKILL.md"
    assert skill.exists()
    assert "Hermes" in skill.read_text(encoding="utf-8")


def test_tools_registered():
    from kernel.tool import ToolRegistry

    reg = ToolRegistry()
    reg.scan_integrations()
    assert reg.get("unreal_status") is not None
    assert reg.get("hermes_unreal_workflow") is not None
