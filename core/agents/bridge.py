"""Pont routeur backend (gaia_agents) ↔ équipe UI."""
from __future__ import annotations

# gaia_agents (P5) → specialist_agents (UI)
BACKEND_TO_UI: dict[str, str] = {
    "cyber": "system",
    "vision": "vision",
    "domotic": "life",
    "agenda": "life",
    "voice": "creative",
}

# UI → backend (inverse partiel — un agent UI peut mapper plusieurs backends)
UI_TO_BACKEND: dict[str, tuple[str, ...]] = {
    "system": ("cyber",),
    "vision": ("vision",),
    "life": ("domotic", "agenda"),
    "creative": ("voice",),
    "knowledge": (),
    "ops": (),
    "auto": (),
}
