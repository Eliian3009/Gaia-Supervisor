"""Agent 2 — Création (conversation, images, 3D, voix, rêves)."""
from __future__ import annotations

from core.agents.types import SpecialistAgent

AGENT = SpecialistAgent(
    "creative",
    "Création",
    "🎨",
    "Conversation, images, 3D, voix, rêves, monde Unreal.",
    keywords=(
        "image", "dessine", "génère", "genere", "illustr", "3d", "stl", "rêve", "reve",
        "dream", "création", "creation", "photo", "rendu", "voix", "parle", "parler",
        "tts", "synthèse", "synthese", "micro", "discute", "chat",
        "unreal", "hermes", "monde",
    ),
    app_ids=("creation_hub", "imagegen", "dreams", "voice", "studio3d", "unreal"),
    system_hint=(
        "Tu es l'agent Création. Conversation, images, modèles 3D, voix, "
        "cycles oniriques et monde Unreal (Studio V94)."
    ),
)

APP_HINTS: tuple[tuple[tuple[str, ...], str], ...] = (
    (("création", "creation", "r18", "retouche", "retravailler"), "creation_hub"),
    (("image", "illustr", "photo", "génère", "genere"), "imagegen"),
    (("3d", "stl"), "studio3d"),
    (("unreal", "monde"), "unreal"),
    (("rêve", "reve", "dream"), "dreams"),
    (("voix", "tts", "speak", "parle"), "voice"),
    (("chat", "discute"), "gaia_hub"),
)
