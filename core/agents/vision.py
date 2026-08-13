"""Agent 4 — Vision (caméras, présence, monde)."""
from __future__ import annotations

from core.agents.types import SpecialistAgent

AGENT = SpecialistAgent(
    "vision",
    "Vision",
    "👁",
    "Caméras, visages, présence, monde.",
    keywords=(
        "caméra", "camera", "visage", "face", "reconnais", "détecte", "detecte",
        "présence", "presence", "vision", "regarde", "monde", "world", "brief",
        "géopolit", "geopolit", "ruview", "sense",
    ),
    app_ids=("vision", "sense", "world"),
    system_hint=(
        "Tu es l'agent Vision. Caméras locales, reconnaissance faciale, "
        "présence RuView et briefs WorldMonitor."
    ),
    ui_visible=False,
)

APP_HINTS: tuple[tuple[tuple[str, ...], str], ...] = (
    (("vision", "caméra", "camera", "face", "visage"), "vision"),
    (("ruview", "presence", "csi", "sense", "présence"), "sense"),
    (("worldmonitor", "brief", "géopolit", "monde", "world"), "world"),
)
