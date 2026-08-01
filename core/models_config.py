"""
models_config.py - Source UNIQUE des modeles Gaia (NORME : aucune liste en dur dans l'UI).

Offline : nemotron-nano:9b (defaut, Ollama local, 100% prive) + Qwen3 14B + Llama4 Scout 17B
Online : Hermes (Online principal, endpoint configurable) + Nemotron 3 Ultra free (OpenRouter)
         + deepseek v4 flash free (OpenRouter) + nemotron v3 portail (placeholder si endpoint)

Endpoints lus depuis gaia.json (JAMAIS codes en dur ici) :
- "hermes_base"      : base du portail Hermes (Online principal) — ex: http://<vps-hermes>:8000/api
- "deepseek_base"    : base OpenAI-compatible (ex: https://openrouter.ai/api/v1)
- "nemotron_v3_base" : base nemotron v3 portail Hermes
- "openrouter_key"   : cle API OpenRouter (gratuite) pour DeepSeek / Nemotron 3 Ultra free
Si absent, le modele correspondant n'apparait pas en online (mais Hermes reste liste
en placeholder pour garder l'acces a l'ordi et permettre les modifications).
"""

from core.gaia_common import cfg


# Endpoints par defaut (configurables via gaia.json)
DEEPSEEK_DEFAULT_BASE = "https://openrouter.ai/api/v1"
DEEPSEEK_MODEL = "deepseek/deepseek-v4-flash:free"
NEMOTRON_3_ULTRA_FREE = "nvidia/nemotron-3-ultra-550b-a55b:free"  # OpenRouter free

# Hermes = Online principal (portail, endpoint configurable ; placeholder sinon)
HERMES_MODEL = "hermes-online"

# Modeles offline Ollama (QF/quant adapts auto par Ollama selon VRAM 12GB)
OFFLINE_MODELS = [
    {"id": "nemotron-nano:9b", "label": "Nemotron Nano 9B (local, prive, defaut)"},
    {"id": "qwen3:14b",        "label": "Qwen3 14B (local, raisonnement+coding)"},
    {"id": "llama4:scout",     "label": "Llama 4 Scout 17B (local, contexte long)"},
]


def hermes_base() -> str:
    """Base du portail Hermes (Online principal). Vide par defaut = placeholder."""
    return cfg("hermes_base", "")


def deepseek_base() -> str:
    """Base OpenAI-compatible pour deepseek (OpenRouter par defaut, overridable)."""
    return cfg("deepseek_base", DEEPSEEK_DEFAULT_BASE)


def openrouter_key() -> str:
    """Cle API OpenRouter (gratuite). Vide = DeepSeek/Nemotron free non actifs."""
    return cfg("openrouter_key", "")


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
    """Retourne la liste des modeles pour l'etat donne (offline/online).

    Chaque entree : {"id", "label", "scope", "online_only"}
    - scope "local" = Ollama sur ce noeud (toujours dispo offline)
    - scope "cloud" = endpoint online (portail Hermes / OpenRouter / portail)

    Offline : nano (defaut) + Qwen3 14B + Llama4 Scout.
    Online  : Hermes (principal) en TETE, puis nano (local dispo aussi),
              puis Nemotron 3 Ultra free, deepseek, v3.
    """
    if not online:
        return [
            {"id": m["id"], "label": m["label"], "scope": "local", "online_only": False}
            for m in OFFLINE_MODELS
        ]

    hb = hermes_base()
    hermes = {
        "id": HERMES_MODEL,
        "label": "Hermes (Online principal)" + ("" if hb else " — a connecter"),
        "scope": "cloud",
        "online_only": True,
    }
    models = [hermes]
    # nano (local dispo aussi en online)
    models.append({
        "id": cfg("chat_model", "nemotron-nano:9b"),
        "label": "Nemotron Nano 9B (local, prive)",
        "scope": "local",
        "online_only": False,
    })
    # Nemotron 3 Ultra free (OpenRouter) — 2e online si cle configuree
    if openrouter_key():
        models.append({
            "id": NEMOTRON_3_ULTRA_FREE,
            "label": "Nemotron 3 Ultra (free, OpenRouter)",
            "scope": "cloud",
            "online_only": True,
        })
    # deepseek v4 flash free (OpenRouter)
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
    # nemotron v3 portail (si configure) — lu par nemotron v3
    if cfg("nemotron_v3_base", ""):
        models.append({
            "id": "nemotron-v3-portal",
            "label": "Nemotron v3 (portail Hermes)",
            "scope": "cloud",
            "online_only": True,
        })
    return models


def default_model(online: bool) -> str:
    """Modele par defaut selon l'etat (offline -> local nano, online -> Hermes principal)."""
    models = list(list_models(online))
    if not models:
        return cfg("chat_model", "nemotron-nano:9b")
    if online:
        # Hermes est toujours 1er en online
        return models[0]["id"]
    return models[0]["id"]
