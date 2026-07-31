"""
models_config.py - Source UNIQUE des modèles Gaia (NORME : aucune liste en dur dans l'UI).

Offline  : nemotron-nano:9b (Ollama local, 100% privé)
Online   : Hermes (Online principal, endpoint configurable) + deepseek v4 flash free (OpenRouter)
           + nemotron-3-ultra:cloud + nemotron v3 portail (nécessitent endpoint configuré)

Endpoints lus depuis gaia.json (JAMAIS codés en dur ici) :
- "hermes_base"     : base du portail Hermes (Online principal) — ex: http://<vps-hermes>:8000/api
- "deepseek_base"   : base OpenAI-compatible (ex: https://openrouter.ai/api/v1)
- "nemotron_v3_base": base nemotron v3 portail Hermes
Si absent, le modèle correspondant n'apparait pas en online (mais Hermes reste listé
en placeholder pour garder l'acces à l'ordi et permettre les modifications).
"""

from core.gaia_common import cfg


# Endpoint deepseek v4 flash free (OpenRouter par defaut, configurable via gaia.json)
DEEPSEEK_DEFAULT_BASE = "https://openrouter.ai/api/v1"
DEEPSEEK_MODEL = "deepseek/deepseek-v4-flash:free"

# Hermes = Online principal (portail, endpoint configurable ; placeholder sinon)
HERMES_MODEL = "hermes-online"


def hermes_base() -> str:
    """Base du portail Hermes (Online principal). Vide par defaut = placeholder."""
    return cfg("hermes_base", "")


def deepseek_base() -> str:
    """Base OpenAI-compatible pour deepseek (OpenRouter par defaut, overridable)."""
    return cfg("deepseek_base", DEEPSEEK_DEFAULT_BASE)


def is_online_endpoint_configured() -> bool:
    """Vrai si au moins un endpoint online reel est configure (hermes_base / deepseek_base / nemotron_v3_base)."""
    hb = cfg("hermes_base", "")
    ds = cfg("deepseek_base", "")
    nv3 = cfg("nemotron_v3_base", "")
    return bool(
        (hb and str(hb).startswith("http"))
        or (ds and str(ds).startswith("http"))
        or (nv3 and str(nv3).startswith("http"))
    )


def list_models(online: bool) -> list[dict]:
    """Retourne la liste des modèles pour l'état donné (offline/online).

    Chaque entrée : {"id", "label", "scope", "online_only"}
    - scope "local"  = Ollama sur ce noeud (toujours dispo offline)
    - scope "cloud"  = endpoint online (portail Hermes / OpenRouter / portail)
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
        # 1) Hermes = Online principal (toujours liste : placeholder si pas d'endpoint,
        #    pour garder l'acces a l'ordi et permettre les modifications).
        hb = hermes_base()
        models.append({
            "id": HERMES_MODEL,
            "label": "Hermes (Online principal)" + ("" if hb else " — à connecter"),
            "scope": "cloud",
            "online_only": True,
        })
        # 2) deepseek v4 flash free (OpenRouter) — online par defaut si reachable
        if cfg("deepseek_base", DEEPSEEK_DEFAULT_BASE):
            models.append({
                "id": DEEPSEEK_MODEL,
                "label": "DeepSeek V4 Flash (free, OpenRouter)",
                "scope": "cloud",
                "online_only": True,
            })
        # 3) nemotron-3-ultra:cloud (si reviewer_base configure)
        if cfg("reviewer_base", ""):
            models.append({
                "id": "nemotron-3-ultra:cloud",
                "label": "Nemotron 3 Ultra (cloud, correction code)",
                "scope": "cloud",
                "online_only": True,
            })
        # 4) nemotron v3 portail (si configure)
        if cfg("nemotron_v3_base", ""):
            models.append({
                "id": "nemotron-v3-portal",
                "label": "Nemotron v3 (portail Hermes)",
                "scope": "cloud",
                "online_only": True,
            })
    return models


def default_model(online: bool) -> str:
    """Modèle par défaut selon l'état (offline -> local nano, online -> Hermes principal)."""
    models = list(list_models(online))
    if not models:
        return cfg("chat_model", "nemotron-nano:9b")
    if online:
        # Hermes est toujours 1er en online
        return models[0]["id"]
    return models[0]["id"]
