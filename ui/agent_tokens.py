"""Tokens visuels par agent — couleurs, badges, QSS."""
from __future__ import annotations

from core.agents import AGENTS, agent_for_app
from core.agents.types import SpecialistAgent

# Couleurs d'accent par agent (sidebar rail, badges, pills)
AGENT_COLORS: dict[str, str] = {
    "auto": "#c87840",
    "knowledge": "#a78bfa",
    "creative": "#5eead4",
    "life": "#60a5fa",
    "vision": "#f472b6",
    "system": "#94a3b8",
    "ops": "#fbbf24",
}


def color_for_agent(agent_id: str) -> str:
    return AGENT_COLORS.get(agent_id, AGENT_COLORS["auto"])


def color_for_app(app_id: str) -> str:
    return color_for_agent(agent_for_app(app_id).id)


def agent_badge_style(agent_id: str, *, active: bool = False) -> str:
    c = color_for_agent(agent_id)
    bg = f"{c}44" if active else f"{c}22"
    border = c if active else f"{c}88"
    return (
        f"background: {bg}; color: {c}; border: 1px solid {border}; "
        "border-radius: 8px; padding: 2px 8px; font-size: 10px; font-weight: 600;"
    )


def agent_rail_style(agent_id: str) -> str:
    return f"background: {color_for_agent(agent_id)}; border-radius: 2px;"


def agent_pill_qss(agent: SpecialistAgent, *, selected: bool = False) -> str:
    c = color_for_agent(agent.id)
    if selected:
        return (
            f"QPushButton {{ background: {c}33; color: {c}; border: 1px solid {c}; "
            "border-radius: 14px; padding: 4px 10px; font-size: 11px; font-weight: 600; }}"
        )
    return (
        f"QPushButton {{ background: transparent; color: {c}cc; border: 1px solid {c}55; "
        "border-radius: 14px; padding: 4px 10px; font-size: 11px; }}"
        f"QPushButton:hover {{ background: {c}22; border-color: {c}; }}"
    )
