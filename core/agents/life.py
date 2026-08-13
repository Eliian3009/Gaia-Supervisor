"""Agent 3 — Quotidien (agenda, mail, domotique)."""
from __future__ import annotations

from core.agents.types import SpecialistAgent

AGENT = SpecialistAgent(
    "life",
    "Quotidien",
    "📅",
    "Calendrier, courriel, bloc-notes et contacts.",
    keywords=(
        "agenda", "rappel", "mail", "email", "courriel", "domotique", "maison",
        "lumière", "lumiere", "thermostat", "rendez-vous", "rendez vous",
    ),
    app_ids=("agenda", "mail", "notes", "contacts"),
    system_hint="Tu es l'agent Quotidien. Calendrier, courriel, bloc-notes et contacts.",
)

APP_HINTS: tuple[tuple[tuple[str, ...], str], ...] = (
    (("contact", "contacts", "carnet"), "contacts"),
    (("note", "bloc", "bloc-note"), "notes"),
    (("agenda", "rappel", "rendez-vous", "calendrier"), "agenda"),
    (("mail", "email", "courriel"), "mail"),
)
