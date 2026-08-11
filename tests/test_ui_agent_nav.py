"""Tests navigation UI alignée agents."""
from __future__ import annotations


def test_agent_nav_groups_cover_apps():
    from apps.registry import APP_COUNT
    from core.agents.nav import agent_nav_groups

    ids: set[str] = set()
    for _agent, specs in agent_nav_groups():
        for spec in specs:
            ids.add(spec.app_id)
    # hors cube + modules Savoir internes (files, knowledge) gérés par Ga-ia
    assert "files" not in ids
    assert "knowledge" not in ids
    assert len(ids) == APP_COUNT - 3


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

