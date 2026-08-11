"""Compatibilité — réexporte core.agents (équipe structurée par domaine)."""
from core.agents import *  # noqa: F403
from core.agents import (  # noqa: F401
    AGENTS,
    APP_AGENT_MAP,
    SpecialistAgent,
    agent_for_app,
    apps_for_agent,
    detect_agent,
    get_agent,
    list_agents,
    system_prefix,
    uncovered_app_ids,
)

__all__ = [
    "AGENTS",
    "APP_AGENT_MAP",
    "SpecialistAgent",
    "agent_for_app",
    "apps_for_agent",
    "detect_agent",
    "get_agent",
    "list_agents",
    "system_prefix",
    "uncovered_app_ids",
]
