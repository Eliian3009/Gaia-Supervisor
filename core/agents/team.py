"""Assemblage ordonné de l'équipe — 5 onglets UI."""
from __future__ import annotations

from core.agents import auto, connection, creative, knowledge, life, ops, settings, system, vision
from core.agents.types import SpecialistAgent

# UI : Ga-ia → Création → Connexion → Quotidien → Paramètres
AGENTS: tuple[SpecialistAgent, ...] = (
    auto.AGENT,
    creative.AGENT,
    connection.AGENT,
    life.AGENT,
    settings.AGENT,
    knowledge.AGENT,
    vision.AGENT,
    system.AGENT,
    ops.AGENT,
)

BY_ID: dict[str, SpecialistAgent] = {a.id: a for a in AGENTS}


def ui_agents() -> tuple[SpecialistAgent, ...]:
    """Agents affichés dans le rail / combo."""
    return tuple(a for a in AGENTS if a.ui_visible)


DOMAIN_MODULES = (auto, knowledge, creative, life, connection, settings, vision, system, ops)
