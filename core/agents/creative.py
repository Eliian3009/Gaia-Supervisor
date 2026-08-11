"""Agent 2 — Création (conversation, images, 3D, voix, rêves)."""
from __future__ import annotations

from core.agents.types import SpecialistAgent

AGENT = SpecialistAgent(
    "creative",
    "Création",
    "🎨",
    "Conversation, images, 3D, voix, rêves.",
    keywords=(
        "image", "dessine", "génère", "genere", "illustr", "3d", "stl", "rêve", "reve",
        "dream", "création", "creation", "photo", "rendu", "voix", "parle", "parler",
        "tts", "synthèse", "synthese", "micro", "discute", "chat",
    ),
    app_ids=("creation_hub", "imagegen", "dreams", "voice", "studio3d"),
    system_hint=(
        "Tu es l'agent Création. Conversation, images, modèles 3D, voix et cycles oniriques."
    ),
)

APP_HINTS: tuple[tuple[tuple[str, ...], str], ...] = (
    (("création", "creation", "r18", "retouche", "retravailler"), "creation_hub"),
    (("image", "illustr", "photo", "génère", "genere"), "imagegen"),
    (("3d", "stl"), "studio3d"),
    (("rêve", "reve", "dream"), "dreams"),
    (("voix", "tts", "speak", "parle"), "voice"),
    (("chat", "discute"), "gaia_hub"),
)
