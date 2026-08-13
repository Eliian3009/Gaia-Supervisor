"""Routage texte → agent / app — détection et hints chat."""
from __future__ import annotations

from typing import Optional

from core.agents.coverage import APP_AGENT_MAP, agent_for_app
from core.agents.team import AGENTS, BY_ID, DOMAIN_MODULES
from core.agents.types import SpecialistAgent


def list_agents() -> list[dict[str, str]]:
    return [
        {"id": a.id, "label": a.label, "icon": a.icon, "description": a.description}
        for a in AGENTS
        if a.ui_visible
    ]


def get_agent(agent_id: str) -> SpecialistAgent:
    return BY_ID.get(agent_id) or BY_ID["auto"]


def detect_agent(text: str, forced: str | None = None) -> SpecialistAgent:
    """Détecte l'agent le plus pertinent (ou force un id)."""
    if forced and forced in BY_ID:
        return BY_ID[forced]
    low = (text or "").lower()
    best: Optional[SpecialistAgent] = None
    best_score = 0
    for agent in AGENTS:
        if agent.id == "auto":
            continue
        score = sum(1 for kw in agent.keywords if kw in low)
        if score > best_score:
            best_score = score
            best = agent
    return best or BY_ID["auto"]


def app_hints() -> list[tuple[tuple[str, ...], str]]:
    """Mots-clés chat → app_id, ordonnés par agent puis priorité locale."""
    out: list[tuple[tuple[str, ...], str]] = []
    for mod in DOMAIN_MODULES:
        hints = getattr(mod, "APP_HINTS", None)
        if hints:
            out.extend(hints)
    return out


def resolve_app_id(text: str, forced_agent: str | None = None) -> str | None:
    """Résout une app cible depuis le texte (hints puis agent détecté)."""
    low = (text or "").lower()
    for keys, app_id in app_hints():
        if any(k in low for k in keys):
            return app_id
    agent = detect_agent(text, forced_agent)
    if agent.id != "auto" and agent.app_ids:
        return agent.app_ids[0]
    return None


def system_prefix(agent: SpecialistAgent, extra: str = "") -> str:
    base = agent.system_hint or "Tu es Ga-ia, compagnon offline Gaia-Opal."
    parts = [
        base,
        "Cluster RJ45 : PC 10.0.0.1 + Mini-PC 10.0.0.2. 100 % offline. Trust=0 pour actions sensibles.",
        "Réponds en français, concis. Utilise les outils via <<TOOL:{\"name\":\"...\",\"args\":{...}}>> si nécessaire.",
    ]
    if extra:
        parts.append(extra)
    return " ".join(parts)


# Réexport couverture pour API unifiée
__all_coverage__ = (APP_AGENT_MAP, agent_for_app)
