"""Contrat du pont MCP de catalogue : lecture seule, jamais d'exécution d'outil."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def test_mcp_catalog_exposes_skills_and_agents_without_execution():
    from modules import mcp_server

    skills = mcp_server.gaia_skills_list("tdd", limit=5)
    assert skills["ok"] is True
    assert skills["count"] >= 1
    assert skills["skills"][0]["name"] == "tdd"

    skill = mcp_server.gaia_skill_get("tdd")
    assert skill["ok"] is True
    assert "body" in skill and skill["body"]

    agents = mcp_server.gaia_agents_list()
    assert agents["ok"] is True
    assert agents["agents"]

    tools = mcp_server.gaia_tools_list(query="skills", limit=10)
    assert tools["ok"] is True
    assert tools["tools"]
    assert all("name" in item and "description" in item for item in tools["tools"])

    context = mcp_server.gaia_development_context()
    assert context["ok"] is True
    assert {item["name"] for item in context["skills"]} == {
        "implement", "tdd", "code_review", "code-review-graph", "rag-query"
    }
