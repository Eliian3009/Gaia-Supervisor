"""Tests navigation UI alignée agents."""
from __future__ import annotations


def test_agent_nav_groups_cover_apps():
    from core.agents import ui_agents
    from core.agents.nav import agent_nav_groups

    ids: set[str] = set()
    for _agent, specs in agent_nav_groups():
        for spec in specs:
            ids.add(spec.app_id)
    expected = {aid for a in ui_agents() for aid in a.app_ids}
    assert ids == expected
    assert "files" not in ids
    assert "knowledge" not in ids
    assert "chat" not in ids


def test_quick_pin_one_per_agent():
    from core.agents.nav import agent_nav_groups, quick_pin_apps

    assert len(quick_pin_apps()) == len(agent_nav_groups())


def test_life_agent_opens_agenda():
    from core.agents.coverage import apps_for_agent

    assert apps_for_agent("life")[0] == "agenda"


def test_knowledge_hidden_from_nav():
    from core.agents.nav import agent_nav_groups

    agent_ids = [a.id for a, _ in agent_nav_groups()]
    assert "knowledge" not in agent_ids

