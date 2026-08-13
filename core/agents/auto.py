"""Agent 0 — Ga-ia (routage automatique)."""
from __future__ import annotations

from core.agents.types import SpecialistAgent

AGENT = SpecialistAgent(
    "auto",
    "Ga-ia",
    "✨",
    "Chat, modèle IA et routage automatique.",
    app_ids=("gaia_hub",),
    system_hint=(
        "Tu es Ga-ia, compagnon central. Tu gères en interne la mémoire et le savoir "
        "(indexation, recherche, faits) sans exposer un module Savoir séparé à l'utilisateur. "
        "Délègue mentalement au bon domaine pour le reste."
    ),
)
