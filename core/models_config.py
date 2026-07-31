"""
models_config.py - Source UNIQUE des modèles Gaia (NORME : aucune liste en dur dans l'UI).

Offline  : nemotron-nano:9b (Ollama local, 100% privé)
Online   : nemotron-3-ultra:cloud + nemotron v3 portail (nécessite endpoint configuré)

Le endpoint "nemotron v3 portail" est lu depuis gaia.json (clé "nemotron_v3_base")
-> JAMAIS codé en dur ici. Si absent, le modèle n'apparait pas en online.
"""

from core.gaia_common import cfg


def is_online_endpoint_configured() -> bool:
    """Vrai si un endpoint nemotron v3 (portail) est configuré dans gaia.json."""
    base = cfg("nemotron_v3_base", "")
    return bool(base and str(base).startswith("http"))


def list_models(online: bool) -> list[dict]:
    """Retourne la liste des modèles pour l'état donné (offline/online).

    Chaque entrée : {"id", "label", "scope", "online_only"}
    - scope "local"  = Ollama sur ce noeud (toujours dispo offline)
    - scope "cloud"  = Ollama cloud / portail (online only)
    """
    models = [
        {
            "id": cfg("chat_model", "nemotron-nano:9b"),
            "label": "Nemotron Nano 9B (local, privé)",
            "scope": "local",
            "online_only": False,
        },
    ]
    if online and is_online_endpoint_configured():
        models.append({
            "id": "nemotron-3-ultra:cloud",
            "label": "Nemotron 3 Ultra (cloud, correction code)",
            "scope": "cloud",
            "online_only": True,
        })
        models.append({
            "id": "nemotron-v3-portal",
            "label": "Nemotron v3 (portail Hermes)",
            "scope": "cloud",
            "online_only": True,
        })
    return models


def default_model(online: bool) -> str:
    """Modèle par défaut selon l'état (offline -> local nano)."""
    models = list_models(online)
    return models[0]["id"] if models else cfg("chat_model", "nemotron-nano:9b")
