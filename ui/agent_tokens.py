"""Tokens visuels par agent — couleurs, badges, QSS."""
from __future__ import annotations

from core.agents import AGENTS, agent_for_app
from core.agents.types import SpecialistAgent

# Couleurs d'accent par agent (sidebar rail, badges, pills)
AGENT_COLORS: dict[str, str] = {
    "auto": "#c87840",
    "knowledge": "#a78bfa",
    "creative": "#5eead4",
    "connection": "#38bdf8",
    "life": "#60a5fa",
    "settings": "#a3a3a3",
    "vision": "#f472b6",
    "system": "#94a3b8",
    "ops": "#fbbf24",
}


def color_for_agent(agent_id: str) -> str:
    try:
        from ui.themes import get_t

        t = get_t()
        # Dans les thèmes Wasteland / Copper Console, tout dérive de l'accent de thème
        if t.get("wasteland") or t.get("minimal") or t.get("leather"):
            return str(t.get("accent", "#d88a4c"))
        return str(t.get("accent", AGENT_COLORS.get(agent_id, AGENT_COLORS["auto"])))
    except Exception:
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


def _hex_alpha(hex_color: str, alpha: int) -> str:
    """Couleur #AARRGGBB pour QSS Qt (rgba() non fiable partout)."""
    h = hex_color.lstrip("#")
    if len(h) != 6:
        return hex_color
    a = max(0, min(255, alpha))
    return f"#{a:02x}{h}"


def agent_pill_qss(agent: SpecialistAgent, *, selected: bool = False) -> str:
    c = color_for_agent(agent.id)
    bg = _hex_alpha(c, 90 if selected else 30)
    border = c if selected else _hex_alpha(c, 140)
    return (
        f"QPushButton {{ background-color: {bg}; color: {c}; border: 1px solid {border}; "
        f"border-radius: 14px; padding: 4px 10px; font-size: 11px; }}"
        f"QPushButton:hover {{ border-color: {c}; }}"
    )
