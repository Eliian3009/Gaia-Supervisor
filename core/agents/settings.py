"""Agent — Paramètres (sync comptes et métadonnées)."""
from __future__ import annotations

from core.agents.types import SpecialistAgent

AGENT = SpecialistAgent(
    "settings",
    "Paramètres",
    "⚙",
    "Synchronisation comptes — courriel, agenda, contacts, calendrier.",
    keywords=(
        "paramètre", "parametre", "réglage", "reglage", "synchronis", "sync",
        "compte", "google", "microsoft", "office365", "oauth", "metadata",
        "métadonnée", "metadonnee",
    ),
    app_ids=("settings",),
    system_hint=(
        "Tu es l'agent Paramètres. Aide à connecter et synchroniser les comptes "
        "(Google, Microsoft, Office 365) pour courriel, agenda, contacts et calendrier."
    ),
)

APP_HINTS: tuple[tuple[tuple[str, ...], str], ...] = (
    (("sync", "synchronis", "compte", "oauth", "google", "microsoft"), "settings"),
)
