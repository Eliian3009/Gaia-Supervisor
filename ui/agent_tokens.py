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


def _rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    if len(h) != 6:
        return hex_color
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


def agent_pill_qss(agent: SpecialistAgent, *, selected: bool = False) -> str:
    c = color_for_agent(agent.id)
    bg = _rgba(c, 0.35 if selected else 0.12)
    border = c if selected else _rgba(c, 0.55)
    return (
        f"QPushButton {{ background: {bg}; color: {c}; border: 1px solid {border}; "
        "border-radius: 14px; padding: 4px 10px; font-size: 11px; }}"
        f"QPushButton:hover {{ border-color: {c}; }}"
    )
