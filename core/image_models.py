"""
image_models.py - Source UNIQUE des modèles de génération d'images Gaia.
Utilisé par image_gen.py et gaia_dreams_image.py (pas de duplication).
"""

from __future__ import annotations

from typing import TypedDict


class ImageModelInfo(TypedDict):
    id: str
    label: str
    steps: int
    guidance: float
    desc: str


# 3 modèles dispo (tous sur CUDA cores quand dispo)
# Chaque: {id, label, steps, guidance, desc}
IMAGE_MODELS: list[ImageModelInfo] = [
    {
        "id": "stabilityai/sd-turbo",
        "label": "SD-Turbo (rapide, 1 step)",
        "steps": 1,
        "guidance": 0.0,
        "desc": "Ultra-rapide, style vibrant",
    },
    {
        "id": "runwayml/stable-diffusion-v1-5",
        "label": "SD 1.5 (qualité, 20 steps)",
        "steps": 20,
        "guidance": 7.5,
        "desc": "Bon équilibre vitesse/qualité",
    },
    {
        "id": "stabilityai/stable-diffusion-2-1",
        "label": "SD 2.1 (détail, 25 steps)",
        "steps": 25,
        "guidance": 7.5,
        "desc": "Rendu plus précis/détaillé",
    },
]

DEFAULT_IMAGE_MODEL_ID = IMAGE_MODELS[0]["id"]  # sd-turbo
TURBO_MODEL_ID = "stabilityai/sd-turbo"


def list_image_models() -> list[ImageModelInfo]:
    """Retourne la liste des modèles d'image disponibles."""
    return IMAGE_MODELS


def get_image_model_info(model_id: str) -> ImageModelInfo | None:
    """Retourne les infos d'un modèle par son ID ou son label."""
    for m in IMAGE_MODELS:
        if m["id"] == model_id or m["label"] == model_id:
            return m
    return None


def get_default_image_model() -> str:
    """Retourne l'ID du modèle par défaut (sd-turbo)."""
    return DEFAULT_IMAGE_MODEL_ID


def get_turbo_model_id() -> str:
    """Retourne l'ID du modèle turbo."""
    return TURBO_MODEL_ID