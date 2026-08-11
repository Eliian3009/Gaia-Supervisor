"""Navigation UI alignée sur l'équipe d'agents."""
from __future__ import annotations

from apps.registry import AppSpec, get_app
from core.agents.team import AGENTS, ui_agents
from core.agents.types import SpecialistAgent


def agent_nav_groups() -> list[tuple[SpecialistAgent, list[AppSpec]]]:
    """Groupes sidebar expert — un bloc par agent spécialiste (hors auto)."""
    out: list[tuple[SpecialistAgent, list[AppSpec]]] = []
    for agent in AGENTS:
        if agent.id == "auto" or not agent.ui_visible:
            continue
        specs = [s for aid in agent.app_ids if (s := get_app(aid)) is not None]
        if specs:
            out.append((agent, specs))
    return out


def agent_nav_titles() -> list[tuple[str, list[AppSpec]]]:
    """Format legacy (titre, specs) pour widgets sidebar."""
    return [(f"{a.icon} {a.label}", specs) for a, specs in agent_nav_groups()]


def quick_pin_apps() -> tuple[str, ...]:
    """Un raccourci par agent — première app de chaque domaine."""
    pins: list[str] = []
    for agent, specs in agent_nav_groups():
        if specs:
            pins.append(specs[0].app_id)
    return tuple(pins)
