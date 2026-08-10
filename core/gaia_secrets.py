"""
secrets.py - Coffre-fort de secrets Gaia (Volume 47 — Secrets & OAuth).

Objectif : AUCUNE cle ni identifiant en clair dans le repo ni dans les logs.

Regles (Trust=0) :
  * Le store est le fichier de config SECURISE, HORS du repo git :
      <GAIA_BASE>/config/gaia.json     (GAIA_BASE via gc.GAIA_BASE / gc.path)
    Aucun chemin en dur : le store est derive de gc.path('config').
    Ce fichier est exclu du repo par .gitignore (config/gaia.json, *.env,
    secrets.*, credentials.*) — la cle OpenRouter et les tokens y resident.
  * ENVOI / SUPPRESSION : NON implementees ici. Tout appelant qui envoie ou
    supprime DOIT demander une confirmation explicite a l'utilisateur avant
    d'agir (controle total utilisateur). La constante
    SENSITIVE_OPS_REQUIRE_CONFIRMATION documente cette politique.
  * redact() est le filtre de logs : jamais un secret en clair dans un log.

API :
    get_secret(name, default=None) -> valeur ou default
    store_secret(name, value)      -> ecrit dans le store securise
                                      (permissions restreintes, best effort)
    has_secret(name)               -> bool
    redact(text)                   -> texte avec secrets masques par '***'

Note Windows : os.chmod(0o600) ne restreint pas les ACL Windows ; on applique
en best-effort `icacls /inheritance:r /grant:r <user>:F` (jamais fatal).
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import gaia_common as gc

# --- store securise : derive de GAIA_BASE, jamais de chemin en dur ---
# <GAIA_BASE>/config/gaia.json = hors repo git, exclu par .gitignore
_STORE_FILE: Path = gc.path("config") / "gaia.json"

# Cache memoire (session) des valeurs connues -> alimente redact() meme si
# la cle n'a pas ete relue du disque au moment du log.
_KNOWN: dict = {}

# Politique Volume 47 : aucune action sensible (envoi/suppression) sans
# confirmation explicite de l'utilisateur. L'appelant doit verifier ce flag
# et demander le go avant d'agir (documente ici — non implemente dans ce
# module, conformement au controleur d'acces).
SENSITIVE_OPS_REQUIRE_CONFIRMATION = True

_MIN_REDACT_LEN = 4  # valeurs plus courtes : risque de collision, ignorees

# Noms de cles consideres comme sensibles dans le store
_SECRET_KEY_HINT = re.compile(
    r"(key|token|secret|passw|pwd|credential|client[_-]?id|auth|bearer)",
    re.IGNORECASE,
)

# Motifs generiques de secrets en clair dans les logs (defense en profondeur)
_GENERIC_PATTERNS = [
    # cles API style OpenAI/OpenRouter : sk-...
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"),
    # jetons Bearer
    re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{12,}", re.IGNORECASE),
    # en-tetes Authorization Basic / Digest
    re.compile(r"\b(?:Basic|Digest)\s+[A-Za-z0-9+/=]{8,}", re.IGNORECASE),
    # paires nom = valeur sensibles (api_key=..., token: ..., password: ...)
    re.compile(
        r"\b(?:api[_-]?key|access[_-]?token|refresh[_-]?token|token|secret|"
        r"password|pwd|app[_-]?password)\b\s*[:=]\s*[\"']?"
        r"[A-Za-z0-9._\-@+/=]{6,}[\"']?",
        re.IGNORECASE,
    ),
]


# ---------------------------------------------------------------------------
# stockage
# ---------------------------------------------------------------------------
def _read_store() -> dict:
    """Lit le store securise (gaia.json hors repo). Tolérant : {} si absent."""
    try:
        if _STORE_FILE.exists():
            data = json.loads(_STORE_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
    except Exception:
        pass
    return {}


def _write_store(data: dict) -> None:
    """Ecrit le store securise (fusion) puis restreint les permissions."""
    _STORE_FILE.parent.mkdir(parents=True, exist_ok=True)
    _STORE_FILE.write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    _restrict_permissions(_STORE_FILE)


def _restrict_permissions(p: Path) -> None:
    """Permissions restreintes (best effort, jamais fatal).

    os.chmod(0o600) est un no-op partiel sur Windows : on applique aussi
    icacls pour limiter l'ACL au seul utilisateur courant.
    """
    try:
        os.chmod(p, 0o600)
    except Exception:
        pass
    if sys.platform.startswith("win"):
        try:
            user = os.environ.get("USERNAME") or os.environ.get("USER")
            if not user:
                return
            subprocess.run(
                ["icacls", str(p), "/inheritance:r", "/grant:r", f"{user}:F"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=20,
                check=False,
            )
        except Exception:
            pass


# ---------------------------------------------------------------------------
# API publique
# ---------------------------------------------------------------------------
def get_secret(name: str, default=None):
    """Lit une cle depuis le store securise (gaia.json hors repo via gc.path).

    Ne lit JAMAIS depuis le repo ni depuis un .env en clair.
    """
    data = _read_store()
    if name in data:
        _KNOWN[name] = str(data[name])
        return data[name]
    return default


def store_secret(name: str, value) -> bool:
    """Ecrit une cle dans le store securise (hors repo, permissions restreintes).

    Controle total : ce module n'envoie ni ne supprime rien ; il ne fait que
    stocker. Les operations sensibles restent a la charge de l'appelant
    apres confirmation utilisateur (SENSITIVE_OPS_REQUIRE_CONFIRMATION).
    """
    if not isinstance(name, str) or not name.strip():
        raise ValueError("store_secret: name doit etre une chaine non vide")
    data = _read_store()
    data[name] = value
    _write_store(data)
    _KNOWN[name] = str(value)
    return True


def has_secret(name: str) -> bool:
    """True si la cle existe dans le store securise (sans reveler sa valeur)."""
    return name in _read_store()


def _known_values() -> list:
    """Valeurs sensibles connues : cache session + cles sensibles du store.

    Triees par longueur decroissante pour remplacer les plus specifiques
    d'abord ; valeurs trop courtes ignorees (collisions).
    """
    vals = list(_KNOWN.values())
    for k, v in _read_store().items():
        if isinstance(v, str) and _SECRET_KEY_HINT.search(k):
            vals.append(v)
    uniq = sorted(set(vals), key=len, reverse=True)
    return [v for v in uniq if len(v) >= _MIN_REDACT_LEN]


def redact(text) -> str:
    """Remplace les secrets connus par '***' (filtre de logs). Jamais fatal.

    Masque : (1) les valeurs de secrets connus (store + cache session),
    (2) les motifs generiques (sk-..., Bearer, Authorization, cle=...).
    """
    if not isinstance(text, str) or not text:
        return text
    try:
        out = text
        for v in _known_values():
            if v in out:
                out = out.replace(v, "***")
        for pat in _GENERIC_PATTERNS:
            out = pat.sub("***", out)
        return out
    except Exception:
        return text  # ne jamais casser un log a cause du filtre
