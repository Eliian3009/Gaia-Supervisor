"""Couverture apps ↔ agents — source de vérité dérivée de l'équipe."""
from __future__ import annotations

from core.agents.team import AGENTS, BY_ID
from core.agents.types import SpecialistAgent, SHELL_APP_IDS


# Apps legacy / embarquées — même agent que le hub parent
_EXTRA_APP_AGENT: dict[str, str] = {
    "chat": "auto",          # chat intégré dans gaia_hub
    "plugins": "ops",        # plugins → agent ops (paramètres avancés)
    "system": "system",      # system → agent system (observabilité)
}


def build_app_agent_map() -> dict[str, str]:
    m: dict[str, str] = dict(_EXTRA_APP_AGENT)
    for agent in AGENTS:
        if agent.id == "auto":
            for app_id in agent.app_ids:
                m.setdefault(app_id, agent.id)
            continue
        for app_id in agent.app_ids:
            m[app_id] = agent.id
    return m


APP_AGENT_MAP: dict[str, str] = build_app_agent_map()


def agent_for_app(app_id: str) -> SpecialistAgent:
    """Retourne l'agent couvrant une app (auto si shell ou inconnu)."""
    aid = APP_AGENT_MAP.get(app_id)
    if aid:
        return BY_ID[aid]
    return BY_ID["auto"]


def apps_for_agent(agent_id: str) -> tuple[str, ...]:
    agent = BY_ID.get(agent_id)
    if agent is None or agent.id == "auto":
        return tuple(sorted(APP_AGENT_MAP))
    return agent.app_ids


def apps_by_agent() -> dict[str, tuple[str, ...]]:
    return {a.id: a.app_ids for a in AGENTS if a.id != "auto"}


def uncovered_app_ids(registry_ids: list[str] | None = None) -> list[str]:
    """Apps du registre sans agent dédié (hors shell cube)."""
    if registry_ids is None:
        from apps.registry import _APPS  # noqa: PLC0415

        registry_ids = [a.app_id for a in _APPS]
    return [
        aid for aid in registry_ids
        if aid not in SHELL_APP_IDS and aid not in APP_AGENT_MAP
    ]
