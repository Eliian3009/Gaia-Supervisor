"""Tests package core/agents — structure équipe et routage."""
from __future__ import annotations


def test_agents_package_order():
    from core.agents import AGENTS

    assert [a.id for a in AGENTS] == [
        "auto", "creative", "connection", "life", "settings",
        "knowledge", "vision", "system", "ops",
    ]


def test_domain_modules_have_hints():
    from core.agents.team import DOMAIN_MODULES

    for mod in DOMAIN_MODULES:
        if mod.__name__.endswith(".auto"):
            continue
        assert hasattr(mod, "APP_HINTS"), f"{mod.__name__} sans APP_HINTS"


def test_app_hints_target_valid_apps():
    from core.agents import APP_AGENT_MAP, app_hints

    hinted_apps = {app_id for _, app_id in app_hints()}
    assert hinted_apps <= set(APP_AGENT_MAP.keys())


def test_resolve_app_id_wifi():
    from core.agents import resolve_app_id

    assert resolve_app_id("scanne le wifi") == "connection_hub"


def test_resolve_app_id_knowledge():
    from core.agents import resolve_app_id

    assert resolve_app_id("indexe le savoir") == "knowledge"


def test_modules_by_agent():
    from core.agents import apps_by_agent
    from core.module_ergonomics import modules_by_agent

    grouped = modules_by_agent()
    assert "knowledge" in grouped
    assert any(m.app_id == "knowledge" for m in grouped["knowledge"])
    coverage = apps_by_agent()
    assert set(coverage["ops"]) >= {"terminal", "skills", "unreal"}


def test_specialist_agents_shim():
    from core import specialist_agents as legacy
    from core.agents import AGENTS

    assert legacy.AGENTS is AGENTS
