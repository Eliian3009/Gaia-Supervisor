"""
models_config.py - Source UNIQUE des modèles Gaia (NORME : aucune liste en dur dans l'UI).

Offline  : modèle local Ollama (détecté dynamiquement, fallback cfg chat_model)
Online   : Hermes (Online principal, endpoint configurable) + deepseek v4 flash free (OpenRouter)
           + nemotron-3-ultra:cloud + nemotron v3 portail (nécessitent endpoint configuré)

Endpoints lus depuis gaia.json (JAMAIS codés en dur ici) :
- "hermes_base"     : base du portail Hermes (Online principal) — ex: http://<vps-hermes>:8000/api
- "deepseek_base"   : base OpenAI-compatible (ex: https://openrouter.ai/api/v1)
- "nemotron_v3_base": base nemotron v3 portail Hermes
Si absent, le modèle correspondant n'apparait pas en online (mais Hermes reste listé
en placeholder pour garder l'acces à l'ordi et permettre les modifications).
"""

from __future__ import annotations

from typing import TypedDict

from core.gaia_common import CHAT_MODEL_DEFAULT, cfg, ollama_host_port


class ModelInfo(TypedDict):
    id: str
    label: str
    scope: str  # "local" | "cloud"
    online_only: bool


# Constantes d'identifiants de modèles (pas d'endpoints)
HERMES_MODEL = "hermes-online"
DEEPSEEK_MODEL = "deepseek/deepseek-v4-flash:free"
NEMOTRON_ULTRA_MODEL = "nemotron-3-ultra:cloud"
NEMOTRON_V3_PORTAL_MODEL = "nemotron-v3-portal"


def hermes_base() -> str:
    """Base du portail Hermes (Online principal). Vide par défaut = placeholder."""
    return cfg("hermes_base", "")


def deepseek_base() -> str:
    """Base OpenAI-compatible pour deepseek (OpenRouter). Vide par défaut = non configuré."""
    return cfg("deepseek_base", "")


def nemotron_v3_base() -> str:
    """Base nemotron v3 portail Hermes. Vide par défaut = non configuré."""
    return cfg("nemotron_v3_base", "")


def reviewer_base() -> str:
    """Base reviewer (nemotron-3-ultra:cloud). Vide par défaut = non configuré."""
    return cfg("reviewer_base", "")


def is_online_endpoint_configured() -> bool:
    """Vrai si au moins un endpoint online réel est configuré."""
    hb = hermes_base()
    ds = deepseek_base()
    nv3 = nemotron_v3_base()
    rb = reviewer_base()
    return any(
        bool(v and str(v).startswith("http"))
        for v in (hb, ds, nv3, rb)
    )


def _local_ollama_models() -> list[ModelInfo]:
    """Detecte dynamiquement les modeles Ollama presents localement (/api/tags).

    NORME: pas de liste en dur — tout modele pull localement apparait
    automatiquement dans le dropdown (source unique: Ollama lui-meme).
    Fallback: le chat_model configure si Ollama down.
    """
    import json as _json
    import urllib.request
    host, port = ollama_host_port()
    url = f"http://{host}:{port}/api/tags"
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=2) as r:
            data = _json.loads(r.read().decode("utf-8", "replace"))
        out: list[ModelInfo] = []
        for m in data.get("models", []):
            mid = m.get("name", "")
            if not mid:
                continue
            out.append({
                "id": mid,
                "label": f"{mid} (local, privé)",
                "scope": "local",
                "online_only": False,
            })
        if out:
            return out
    except Exception:
        pass
    # Fallback: chat_model configure
    mid = cfg("chat_model", CHAT_MODEL_DEFAULT)
    return [{
        "id": mid,
        "label": f"{mid} (local, privé)",
        "scope": "local",
        "online_only": False,
    }]


def list_models(online: bool) -> list[ModelInfo]:
    """Retourne la liste des modèles pour l'état donné (offline/online).

    Chaque entrée : {"id", "label", "scope", "online_only"}
    - scope "local"  = Ollama sur ce noeud (toujours dispo offline)
    - scope "cloud"  = endpoint online (portail Hermes / OpenRouter / portail)

    En online : Hermes (principal) en TÊTE, puis les modeles locaux,
    puis deepseek / ultra / v3.
    """
    local = _local_ollama_models()
    if not online:
        return local

    hb = hermes_base()
    hermes: ModelInfo = {
        "id": HERMES_MODEL,
        "label": "Hermes (Online principal)" + ("" if hb else " — à connecter"),
        "scope": "cloud",
        "online_only": True,
    }
    models: list[ModelInfo] = [hermes] + local

    # deepseek v4 flash free (OpenRouter) — seulement si endpoint explicitement configuré
    if deepseek_base():
        models.append({
            "id": DEEPSEEK_MODEL,
            "label": "DeepSeek V4 Flash (free, OpenRouter)",
            "scope": "cloud",
            "online_only": True,
        })

    # nemotron-3-ultra:cloud (si reviewer_base configuré)
    if reviewer_base():
        models.append({
            "id": NEMOTRON_ULTRA_MODEL,
            "label": "Nemotron 3 Ultra (cloud, correction code)",
            "scope": "cloud",
            "online_only": True,
        })

    # nemotron v3 portail (si nemotron_v3_base configuré)
    if nemotron_v3_base():
        models.append({
            "id": NEMOTRON_V3_PORTAL_MODEL,
            "label": "Nemotron v3 (portail Hermes)",
            "scope": "cloud",
            "online_only": True,
        })

    return models


def default_model(online: bool) -> str:
    """Modèle par défaut selon l'état (offline -> chat_model, online -> Hermes si listé)."""
    models = list_models(online)
    if not models:
        return cfg("chat_model", CHAT_MODEL_DEFAULT)
    if online:
        return models[0]["id"]
    return cfg("chat_model", CHAT_MODEL_DEFAULT) if cfg("chat_model") else models[0]["id"]