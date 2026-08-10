"""Agent 3 — Quotidien (agenda, mail, domotique)."""
from __future__ import annotations

from core.agents.types import SpecialistAgent

AGENT = SpecialistAgent(
    "life",
    "Quotidien",
    "📅",
    "Agenda, mail, domotique, maison.",
    keywords=(
        "agenda", "rappel", "mail", "email", "courriel", "domotique", "maison",
        "lumière", "lumiere", "thermostat", "rendez-vous", "rendez vous",
    ),
    app_ids=("agenda", "mail", "home"),
    system_hint="Tu es l'agent Quotidien. Agenda, courriel et domotique Trust=0.",
)

APP_HINTS: tuple[tuple[tuple[str, ...], str], ...] = (
    (("agenda", "rappel", "rendez-vous"), "agenda"),
    (("mail", "email", "courriel"), "mail"),
    (("maison", "domotique", "lumière", "lumiere", "thermostat"), "home"),
)
