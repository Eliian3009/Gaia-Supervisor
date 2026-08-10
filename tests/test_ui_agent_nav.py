"""Tests navigation UI alignée agents."""
from __future__ import annotations


def test_agent_nav_groups_cover_apps():
    from apps.registry import APP_COUNT
    from core.agents.nav import agent_nav_groups

    ids: set[str] = set()
    for _agent, specs in agent_nav_groups():
        for spec in specs:
            ids.add(spec.app_id)
    assert len(ids) == APP_COUNT - 1  # hors cube


def test_quick_pin_one_per_agent():
    from core.agents.nav import agent_nav_groups, quick_pin_apps

    assert len(quick_pin_apps()) == len(agent_nav_groups())


def test_agent_colors_defined():
    from core.agents import AGENTS
    from ui.agent_tokens import AGENT_COLORS

    for agent in AGENTS:
        assert agent.id in AGENT_COLORS
