"""
models_config.py - Source UNIQUE des modèles Gaia (NORME : aucune liste en dur dans l'UI).

Offline  : modèle local Ollama (détecté dynamiquement, fallback cfg chat_model)
Online   : Hermes (Online principal, endpoint configurable) + deepseek v4 flash free (OpenRouter)
           + nemotron-3-ultra:cloud + nemotron v3 portail (nécessitent endpoint configuré)

Volume 22 — Pool de modèles : profils défaut/code/vision/rapide. Chaque profil
pointe vers UNE clé de gaia.json (source unique, configurable sans redéploiement).
Les constantes ci-dessous restent les valeurs par défaut ; rien n'est codé en dur
dans l'UI : tout passe par list_models() / get_model().

Endpoints lus depuis gaia.json (JAMAIS codés en dur ici) :
- "hermes_base"     : base du portail Hermes (Online principal) — ex: http://<vps-hermes>:8000/api
- "deepseek_base"   : base OpenAI-compatible (ex: https://openrouter.ai/api/v1)
- "nemotron_v3_base": base nemotron v3 portail Hermes
Si absent, le modèle correspondant n'apparait pas en online (mais Hermes reste listé
en placeholder pour garder l'acces à l'ordi et permettre les modifications).
"""

from __future__ import annotations

from typing import TypedDict

from core.gaia_common import CHAT_MODEL_DEFAULT, NEMOTRON, cfg, ollama_host_port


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

# --- Volume 22 : profils de modèles ---
# Clés lues depuis gaia.json via gc.cfg (override runtime prioritaire). Les
# constantes ci-dessus restent les valeurs par défaut quand la clé est absente.
PROFILE_KEYS = {
    "defaut": "chat_model",
    "code": "code_model",
    "vision": "vision_model",
    "rapide": "fast_model",
}
PROFILE_LABELS = {
    "defaut": "Défaut (chat)",
    "code": "Code",
    "vision": "Vision (VLM)",
    "rapide": "Rapide (petit modèle)",
}
# Ids cloud connus — pour marquer scope="cloud" dans les profils
_CLOUD_IDS = {HERMES_MODEL, DEEPSEEK_MODEL, NEMOTRON_ULTRA_MODEL, NEMOTRON_V3_PORTAL_MODEL}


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


def get_model(profile: str = "defaut") -> str:
    """Nom du modèle pour un profil (défaut/code/vision/rapide).

    Source unique : gaia.json via gc.cfg (override runtime prioritaire, aucune
    valeur en dur). Profil inconnu -> défaut. Jamais vide : repli par profil
    (code -> nemotron-nano:9b, vision -> vision_model, rapide -> chat_model).
    """
    p = (profile or "defaut").strip().lower()
    if p not in PROFILE_KEYS:
        p = "defaut"
    value = cfg(PROFILE_KEYS[p], None)
    if value:
        return str(value)
    if p == "code":
        return NEMOTRON
    if p == "vision":
        return cfg("vision_model", "gemma4:12b") or "gemma4:12b"
    return cfg("chat_model", CHAT_MODEL_DEFAULT)


def _profile_model_info(profile: str) -> ModelInfo:
    """ModelInfo du modèle d'un profil (pour l'UI)."""
    p = (profile or "defaut").strip().lower()
    mid = get_model(p)
    is_cloud = mid in _CLOUD_IDS
    return {
        "id": mid,
        "label": f"{PROFILE_LABELS.get(p, p)} — {mid}",
        "scope": "cloud" if is_cloud else "local",
        "online_only": is_cloud,
    }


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


def list_models(online: bool | None = None, profile: str | None = None) -> list[ModelInfo]:
    """Liste des ModelInfo pour l'UI (dropdown / /api/models) — source : config + Ollama.

    Chaque entrée : {"id", "label", "scope", "online_only"}
    - scope "local"  = Ollama sur ce noeud (toujours dispo offline)
    - scope "cloud"  = endpoint online (portail Hermes / OpenRouter / portail)

    - profile="defaut"|"code"|"vision"|"rapide" : seuls les modèles de ce profil.
    - online=False : modèles locaux uniquement (rétrocompat dropdown / switcher).
    - online=True ou None (pool complet) : Hermes (principal) en TÊTE, puis les
      modèles locaux, puis les profils non déjà listés, puis deepseek / ultra / v3
      (seulement si leur endpoint est configuré dans gaia.json).
    """
    p = (profile or "").strip().lower() if profile else ""
    if p and p not in PROFILE_KEYS:
        p = ""
    if p:
        return [_profile_model_info(p)]

    local = _local_ollama_models()
    if online is False:
        return local

    hb = hermes_base()
    hermes: ModelInfo = {
        "id": HERMES_MODEL,
        "label": "Hermes (Online principal)" + ("" if hb else " — à connecter"),
        "scope": "cloud",
        "online_only": True,
    }
    models: list[ModelInfo] = [hermes] + local

    # Profils configurés (défaut/code/vision/rapide) — dédoublonnés par id
    seen = {m["id"] for m in models}
    for prof in PROFILE_KEYS:
        mid = get_model(prof)
        if mid and mid not in seen:
            seen.add(mid)
            models.append(_profile_model_info(prof))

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


def _ollama_model_names() -> set[str]:
    """Noms de modèles présents dans Ollama (/api/tags). Vide si Ollama indisponible."""
    import json as _json
    import urllib.request

    host, port = ollama_host_port()
    url = f"http://{host}:{port}/api/tags"
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=2) as r:
            data = _json.loads(r.read().decode("utf-8", "replace"))
        return {str(m.get("name", "")) for m in data.get("models", []) if m.get("name")}
    except Exception:
        return set()


def _local_model_available(model_id: str) -> bool:
    """Vrai si le modèle local est présent dans Ollama."""
    mid = (model_id or "").strip()
    if not mid:
        return False
    names = _ollama_model_names()
    if not names:
        return False
    if mid in names:
        return True
    base = mid.split(":")[0]
    return any(n == base or n.startswith(f"{base}:") for n in names)


def _cloud_model_available(model_id: str) -> bool:
    """Vrai si l'endpoint cloud du modèle est configuré."""
    if model_id == HERMES_MODEL:
        hb = hermes_base()
        return bool(hb and str(hb).startswith("http"))
    if model_id == DEEPSEEK_MODEL:
        ds = deepseek_base()
        return bool(ds and str(ds).startswith("http"))
    if model_id == NEMOTRON_ULTRA_MODEL:
        rb = reviewer_base()
        return bool(rb and str(rb).startswith("http"))
    if model_id == NEMOTRON_V3_PORTAL_MODEL:
        nv3 = nemotron_v3_base()
        return bool(nv3 and str(nv3).startswith("http"))
    return False


def model_is_available(model_id: str) -> bool:
    """Modèle prêt : local dans Ollama ou endpoint cloud configuré."""
    mid = (model_id or "").strip()
    if not mid:
        return False
    if mid in _CLOUD_IDS:
        return _cloud_model_available(mid)
    return _local_model_available(mid)


class ProfileStatus(TypedDict):
    profile: str
    label: str
    model_id: str
    active: bool


def list_profile_status() -> list[ProfileStatus]:
    """Statut des profils prédéfinis pour l'UI (pastille verte/rouge)."""
    out: list[ProfileStatus] = []
    for prof in PROFILE_KEYS:
        mid = get_model(prof)
        out.append({
            "profile": prof,
            "label": PROFILE_LABELS.get(prof, prof),
            "model_id": mid,
            "active": model_is_available(mid),
        })
    return out
