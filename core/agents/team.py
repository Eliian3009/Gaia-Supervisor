"""Assemblage ordonné de l'équipe — ordre UI mode simple."""
from __future__ import annotations

from core.agents import auto, creative, knowledge, life, ops, system, vision
from core.agents.types import SpecialistAgent

# Ordre combo : auto → Savoir → Création → Quotidien → Vision → Système → Ops
AGENTS: tuple[SpecialistAgent, ...] = (
    auto.AGENT,
    knowledge.AGENT,
    creative.AGENT,
    life.AGENT,
    vision.AGENT,
    system.AGENT,
    ops.AGENT,
)

BY_ID: dict[str, SpecialistAgent] = {a.id: a for a in AGENTS}


def ui_agents() -> tuple[SpecialistAgent, ...]:
    """Agents affichés dans le rail / combo (hors modules internes Ga-ia)."""
    return tuple(a for a in AGENTS if a.ui_visible)

# Modules domaine dans le même ordre (pour routage)
DOMAIN_MODULES = (auto, knowledge, creative, life, vision, system, ops)
