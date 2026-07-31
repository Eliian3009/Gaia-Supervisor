"""
models_config.py - Source UNIQUE des modèles Gaia (NORME : aucune liste en dur dans l'UI).

Offline  : nemotron-nano:9b (Ollama local, 100% privé)
Online   : deepseek v4 flash free (OpenRouter, endpoint configurable) + nemotron-3-ultra:cloud
           + nemotron v3 portail (nécessite endpoint configuré)

Endpoints lus depuis gaia.json (JAMAIS codés en dur ici) :
- "deepseek_base"  : base OpenAI-compatible (ex: https://openrouter.ai/api/v1)
- "nemotron_v3_base" : base nemotron v3 portail Hermes
Si absent, le modèle correspondant n'apparait pas en online.
"""

from core.gaia_common import cfg


# Endpoint deepseek v4 flash free (OpenRouter par defaut, configurable via gaia.json)
DEEPSEEK_DEFAULT_BASE = "https://openrouter.ai/api/v1"
DEEPSEEK_MODEL = "deepseek/deepseek-v4-flash:free"


def deepseek_base() -> str:
    """Base OpenAI-compatible pour deepseek (OpenRouter par defaut, overridable)."""
    return cfg("deepseek_base", DEEPSEEK_DEFAULT_BASE)


def is_online_endpoint_configured() -> bool:
    """Vrai si au moins un endpoint online est configuré (deepseek_base ou nemotron_v3_base)."""
    ds = cfg("deepseek_base", "")
    nv3 = cfg("nemotron_v3_base", "")
    return bool((ds and str(ds).startswith("http")) or (nv3 and str(nv3).startswith("http")))


def list_models(online: bool) -> list[dict]:
    """Retourne la liste des modèles pour l'état donné (offline/online).

    Chaque entrée : {"id", "label", "scope", "online_only"}
    - scope "local"  = Ollama sur ce noeud (toujours dispo offline)
    - scope "cloud"  = endpoint online (OpenRouter / portail)
    """
    models = [
        {
            "id": cfg("chat_model", "nemotron-nano:9b"),
            "label": "Nemotron Nano 9B (local, privé)",
            "scope": "local",
            "online_only": False,
        },
    ]
    if online:
        # deepseek v4 flash free (OpenRouter) — online par defaut si reachable
        if cfg("deepseek_base", DEEPSEEK_DEFAULT_BASE):
            models.append({
                "id": DEEPSEEK_MODEL,
                "label": "DeepSeek V4 Flash (free, OpenRouter)",
                "scope": "cloud",
                "online_only": True,
            })
        # nemotron-3-ultra:cloud (si reviewer_base configure)
        if cfg("reviewer_base", ""):
            models.append({
                "id": "nemotron-3-ultra:cloud",
                "label": "Nemotron 3 Ultra (cloud, correction code)",
                "scope": "cloud",
                "online_only": True,
            })
        # nemotron v3 portail (si configure)
        if cfg("nemotron_v3_base", ""):
            models.append({
                "id": "nemotron-v3-portal",
                "label": "Nemotron v3 (portail Hermes)",
                "scope": "cloud",
                "online_only": True,
            })
    return models


def default_model(online: bool) -> str:
    """Modèle par défaut selon l'état (offline -> local nano)."""
    models = list(list_models(online))
    return models[0]["id"] if models else cfg("chat_model", "nemotron-nano:9b")
