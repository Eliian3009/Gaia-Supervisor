"""
help_context.py — Aide contextuelle Gaia-Opal (Volume 85).

Fournit une aide sensible au contexte : selon l'écran/action en cours, on renvoie
un texte d'aide court + des liens (doc locale) correspondants. 100 % local,
offline, Trust=0 — AUCUN appel LLM/réseau.

Conçu pour être branché à l'UI (panel courant -> get_help(context)) et au moteur
de commandes naturelles (intent -> suggestion d'aide). Le registre est peuplé par
`register()` et persisté via gc.cfg('help_registry') (hors repo, pas de chemin dur).
"""
from __future__ import annotations

import re
from typing import Dict, Any, List, Optional

import gaia_common as gc


# ---------------------------------------------------------------------------
# Registre d'aide (en mémoire + persistance gc.cfg)
# ---------------------------------------------------------------------------
REGISTRY: Dict[str, Dict[str, Any]] = {}


def _load_registry() -> None:
    try:
        data = gc.cfg("help_registry", {}) or {}
        for k, v in data.items():
            REGISTRY.setdefault(k, v)
    except Exception:
        pass


def _save_registry() -> None:
    try:
        gc.set_cfg("help_registry", REGISTRY)
    except Exception:
        pass


def register(context: str, title: str, body: str, links: Optional[List[str]] = None) -> bool:
    """Enregistre une entrée d'aide pour `context` (ex: 'vision', 'backup').

    Contexte insensible à la casse. Retourne True si ajouté/mis à jour.
    """
    if not context or not title:
        return False
    key = context.strip().lower()
    REGISTRY[key] = {
        "context": key,
        "title": title,
        "body": body,
        "links": links or [],
    }
    _save_registry()
    return True


def get_help(context: str = "") -> Dict[str, Any]:
    """Retourne l'aide pour `context` (insensible casse).

    Si aucun contexte ou inconnu : renvoie l'aide générale (index des contexts).
    """
    key = (context or "").strip().lower()
    if key and key in REGISTRY:
        entry = dict(REGISTRY[key])
        entry["found"] = True
        return entry
    # fallback : index générique
    return {
        "found": bool(key and key in REGISTRY),
        "context": key,
        "title": "Aide Gaia-Opal",
        "body": "Aide contextuelle. Contextes disponibles : " + ", ".join(sorted(REGISTRY.keys())) or "(vide)",
        "links": [],
        "available": sorted(REGISTRY.keys()),
    }


def search_help(query: str) -> List[Dict[str, Any]]:
    """Recherche plein-texte (mots-clés) dans le registre. Offline, sans index lourd."""
    q = (query or "").strip().lower()
    if not q:
        return []
    out = []
    for entry in REGISTRY.values():
        hay = " ".join([entry.get("title", ""), entry.get("body", ""), entry.get("context", "")]).lower()
        if q in hay or any(tok in hay for tok in re.findall(r"\w+", q)):
            out.append(dict(entry))
    return out


def status() -> Dict[str, Any]:
    return {"entries": len(REGISTRY), "contexts": sorted(REGISTRY.keys()),
            "module": "help_context.py"}


# ---------------------------------------------------------------------------
# Aide par défaut (seed) — documentée localement, offline
# ---------------------------------------------------------------------------
def seed_defaults() -> int:
    """Peuple le registre avec les entrées d'aide de base (idempotent)."""
    defaults = {
        "vision": ("Vision & caméra",
                   "Analyse une image via le moteur local (gemma3-4b-vision en mode réel, "
                   "ou fallback PIL en mode sim GAIA_VISION_BACKEND=sim). La caméra se "
                   "pilote via modules/cam_ext.CameraDaemon.",
                   ["docs/roadmap/volet-07-vision.md"]),
        "backup": ("Sauvegardes chiffrées",
                   "Modules/backup_encryption.py chiffre at-rest (Fernet si présent, sinon "
                   "AES-CBC stdlib). La clé vient du coffre-fort (core/gaia_secrets.get_secret).",
                   ["modules/backup_encryption.py"]),
        "frigate": ("Supervision IP (Frigate NVR)",
                    "modules/frigate_bridge.py consomme l'API REST Frigate (/api/events, "
                    "/api/<cam>/latest.jpg). Configurez l'URL via gc.cfg('frigate_url').",
                    ["modules/frigate_bridge.py"]),
        "face": ("Reconnaissance faciale",
                 "face_uniface.py : UniFace (MIT, ONNX) si installé, sinon fallback yunet. "
                 "Mode sim via GAIA_VISION_BACKEND=sim.",
                 ["modules/face_uniface.py"]),
        "security": ("Confidentialité & audit",
                     "gaia_secrets.py (coffre-fort, SENSITIVE_OPS_REQUIRE_CONFIRMATION), "
                     "audit_trail.py (log immuable SHA-256), security_utils.safe_join.",
                     ["core/gaia_secrets.py", "modules/audit_trail.py"]),
        "cluster": ("Cluster RJ45 (2 nœuds)",
                    "Setup SMB via network_force_recovery.py ; mapping lecteur via "
                    "modules/mount_smb.py (scan/mount/unmount, host via gc.cfg).",
                    ["modules/mount_smb.py"]),
    }
    n = 0
    for ctx, (title, body, links) in defaults.items():
        if ctx not in REGISTRY:
            register(ctx, title, body, links)
            n += 1
    return n


if __name__ == "__main__":
    seed_defaults()
    print(get_help("vision"))
    print("search 'chiffr':", [e["context"] for e in search_help("chiffr")])
