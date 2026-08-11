"""Équipe d'agents Gaia-Opal — package structuré par domaine.

Structure :
  core/agents/
    auto.py       → Agent 0 Ga-ia
    knowledge.py  → Agent 1 Savoir
    creative.py   → Agent 2 Création
    life.py       → Agent 3 Quotidien
    vision.py     → Agent 4 Vision
    system.py     → Agent 5 Système
    ops.py        → Agent 6 Ops
    team.py       → assemblage ordonné AGENTS
    coverage.py   → APP_AGENT_MAP, agent_for_app
    routing.py    → detect_agent, app_hints, resolve_app_id
    bridge.py     → pont gaia_agents backend

Voir docs/EQUIPE-AGENTS.md
"""
from __future__ import annotations

from core.agents.bridge import BACKEND_TO_UI, UI_TO_BACKEND
from core.agents.nav import agent_nav_groups, agent_nav_titles, quick_pin_apps
from core.agents.coverage import (
    APP_AGENT_MAP,
    agent_for_app,
    apps_by_agent,
    apps_for_agent,
    uncovered_app_ids,
)
from core.agents.routing import (
    app_hints,
    detect_agent,
    get_agent,
    list_agents,
    resolve_app_id,
    system_prefix,
)
from core.agents.team import AGENTS, BY_ID, DOMAIN_MODULES, ui_agents
from core.agents.types import SHELL_APP_IDS, SpecialistAgent

__all__ = [
    "AGENTS",
    "APP_AGENT_MAP",
    "BACKEND_TO_UI",
    "BY_ID",
    "DOMAIN_MODULES",
    "SHELL_APP_IDS",
    "SpecialistAgent",
    "UI_TO_BACKEND",
    "agent_for_app",
    "agent_nav_groups",
    "agent_nav_titles",
    "quick_pin_apps",
    "apps_by_agent",
    "apps_for_agent",
    "app_hints",
    "detect_agent",
    "get_agent",
    "list_agents",
    "resolve_app_id",
    "system_prefix",
    "uncovered_app_ids",
    "ui_agents",
]
