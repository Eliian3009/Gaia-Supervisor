"""Agent 0 — Ga-ia (routage automatique)."""
from __future__ import annotations

from core.agents.types import SpecialistAgent

AGENT = SpecialistAgent(
    "auto",
    "Ga-ia",
    "✨",
    "Route automatiquement vers le bon expert.",
    system_hint="Tu es Ga-ia, compagnon central. Délègue mentalement au bon domaine.",
)
