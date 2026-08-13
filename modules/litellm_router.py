# LiteLLM — routage multi-modèles (v2.0 squelette)

"""Route les requêtes chat vers Ollama / APIs via LiteLLM (v2.0 — non actif)."""
from __future__ import annotations

import gaia_common as gc


def enabled() -> bool:
    return bool(gc.cfg("litellm_enabled", False))


def status() -> dict:
    return gc.ok(
        enabled=enabled(),
        phase="v2.0-skeleton",
        default_model=gc.cfg("chat_model", "nemotron-nano:9b"),
    )


def complete(prompt: str, model: str | None = None) -> dict:
    if not enabled():
        return gc.err("LiteLLM désactivé — litellm_enabled dans gaia.json", code="litellm_disabled")
    return gc.err("LiteLLM v2.0 — implémentation à venir", code="not_implemented")
