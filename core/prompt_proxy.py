"""
prompt_proxy.py - Delegue les BROUILLONS (redaction/formatage/resume) au Mini-PC
(Radeon 780M, qwen2.5:3b local) pour economiser les tokens du cote assistant (Hermes/Nous).

Flux:
  1. assistant -> prompt_proxy.draft(system, user)
  2. proxy appelle Mini-PC Ollama (config via gaia_common.cfg) avec registre de contexte injecte
  3. mini-PC repond -> texte compact renvoye a l'assistant (peu de tokens gaspilles)
  4. si mini-PC down -> leve PromptProxyError (fallback a gerer par l'appelant)

Le registre (registry/gaia_context.md, maintenu sur GitHub) est lu en local si present
(chemin via config, mis a jour par Sync-Registry-MiniPC.ps1). Sinon, contexte minimal inline.
"""
import json
import logging
import os
import time
from pathlib import Path
from typing import Optional

import httpx

from gaia_common import cfg

log = logging.getLogger(__name__)

# --- Config chargee une seule fois au import ---
# Le vrai gaia_common expose cfg(clé) (pas un module gaia_common.cfg.get_config).
# On fabrique le dict de config attendu par le reste du module.
def get_config():
    """Retourne le dict de config global attendu (avec la section 'minipc')."""
    return {"minipc": cfg("minipc") or {}}

_cfg = get_config()
_minipc_cfg = _cfg.get("minipc", {})

MINIPC_OLLAMA_URL: str = _minipc_cfg.get("ollama_url")  # ex: "http://10.0.0.2:11434"
MINIPC_MODEL: str = _minipc_cfg.get("model", "qwen2.5:3b")
_DEFAULT_REGISTRY = str(
    Path(os.environ.get("GAIA_BASE")
         or (Path(os.environ.get("SystemDrive", "C:")) / "Gaia")) / "registry" / "context.md"
)
REGISTRY_CACHE_PATH: Path = Path(_minipc_cfg.get("registry_path", _DEFAULT_REGISTRY))
REGISTRY_MAX_CHARS: int = _minipc_cfg.get("registry_max_chars", 3000)
DEFAULT_NUM_CTX: int = _minipc_cfg.get("num_ctx", 4096)
DEFAULT_TIMEOUT_CONNECT: float = _minipc_cfg.get("timeout_connect", 5.0)
DEFAULT_TIMEOUT_READ: float = _minipc_cfg.get("timeout_read", 90.0)
MAX_RETRIES: int = _minipc_cfg.get("max_retries", 2)
RETRY_BACKOFF_BASE: float = _minipc_cfg.get("retry_backoff_base", 0.5)

_DEFAULT_CTX = (
    "Tu es le redacteur local de Gaia-Supervisor (mini-PC, qwen2.5:3b). "
    "Tu produis des brouillons concis et bien formates pour l'assistant principal. "
    "Sois direct, structure en markdown si utile."
)


class PromptProxyError(RuntimeError):
    """Erreur specifique au proxy pour permettre un catch ciblé par l'appelant."""
    pass


def _load_registry() -> str:
    """Charge le registre de contexte depuis le cache local (fichier markdown)."""
    try:
        if REGISTRY_CACHE_PATH.exists():
            content = REGISTRY_CACHE_PATH.read_text(encoding="utf-8")
            if content.strip():
                return content[:REGISTRY_MAX_CHARS]
            log.warning("Registre trouve mais vide: %s", REGISTRY_CACHE_PATH)
    except OSError as e:
        log.warning("Lecture registre echouee (%s): %s", REGISTRY_CACHE_PATH, e)
    except Exception as e:  # noqa: BLE001
        log.exception("Erreur inattendue lecture registre: %s", e)
    return _DEFAULT_CTX


def _build_client(timeout: float) -> httpx.Client:
    """Cree un client HTTP avec timeouts differencies (connect/read)."""
    return httpx.Client(
        timeout=httpx.Timeout(connect=DEFAULT_TIMEOUT_CONNECT, read=timeout),
        limits=httpx.Limits(max_connections=1, max_keepalive_connections=1),
    )


def _post_with_retry(client: httpx.Client, url: str, payload: dict, timeout: float) -> dict:
    """POST avec retries exponentiels + jitter minimal. Leve PromptProxyError si echec final."""
    last_exc: Optional[Exception] = None
    for attempt in range(MAX_RETRIES + 1):
        try:
            resp = client.post(url, json=payload, timeout=timeout)
            resp.raise_for_status()
            data = resp.json()
            # Validation minimale de la reponse Ollama
            if not isinstance(data, dict) or "message" not in data or "content" not in data["message"]:
                raise PromptProxyError(f"Reponse Ollama invalide: {data}")
            return data
        except (httpx.TimeoutException, httpx.ConnectError, httpx.HTTPStatusError) as e:
            last_exc = e
            if attempt < MAX_RETRIES:
                backoff = RETRY_BACKOFF_BASE * (2 ** attempt)
                log.warning("Tentative %d/%d echouee pour %s: %s. Retry dans %.1fs",
                            attempt + 1, MAX_RETRIES + 1, url, e, backoff)
                time.sleep(backoff)
            else:
                log.error("Echec definitif apres %d tentatives pour %s: %s",
                          MAX_RETRIES + 1, url, e)
        except json.JSONDecodeError as e:
            last_exc = PromptProxyError(f"Reponse non-JSON: {e}")
            log.error("Decode JSON echoue pour %s: %s", url, e)
            break
        except Exception as e:  # noqa: BLE001
            last_exc = PromptProxyError(f"Erreur inattendue: {e}")
            log.exception("Erreur inattendue appel %s", url)
            break
    raise PromptProxyError(f"Mini-PC injoignable: {last_exc}") from last_exc


def draft(system: str, user: str, max_tokens: int = 800, timeout: int = 90) -> str:
    """
    Genere un brouillon via le Mini-PC.

    Args:
        system: Instructions systeme (style, format, contraintes).
        user: Prompt utilisateur / contenu a traiter.
        max_tokens: Budget max tokens pour la reponse (num_predict).
        timeout: Timeout lecture total en secondes (connect timeout fixe via config).

    Returns:
        Contenu texte du brouillon.

    Raises:
        PromptProxyError: Si le Mini-PC ne repond pas ou reponse invalide.
                          L'appelant DOIT catcher cette exception pour faire son fallback.
    """
    if not MINIPC_OLLAMA_URL:
        raise PromptProxyError("Config minipc.ollama_url manquante dans gaia_common.cfg")

    ctx = _load_registry()
    full_system = f"{ctx}\n\n---\n{system}" if system else ctx

    payload = {
        "model": MINIPC_MODEL,
        "messages": [
            {"role": "system", "content": full_system},
            {"role": "user", "content": user},
        ],
        "stream": False,
        "options": {"num_ctx": DEFAULT_NUM_CTX, "num_predict": max_tokens},
    }

    url = f"{MINIPC_OLLAMA_URL.rstrip('/')}/api/chat"
    with _build_client(timeout=float(timeout)) as client:
        data = _post_with_retry(client, url, payload, timeout=float(timeout))

    return data["message"]["content"]


def available() -> bool:
    """
    Verifie si le Mini-PC repond sur /api/tags (health check rapide).

    Returns:
        True si joignable et reponse valide, False sinon.
    """
    if not MINIPC_OLLAMA_URL:
        log.debug("Config minipc.ollama_url manquante")
        return False
    url = f"{MINIPC_OLLAMA_URL.rstrip('/')}/api/tags"
    try:
        with _build_client(timeout=3.0) as client:
            resp = client.get(url, timeout=3.0)
            resp.raise_for_status()
            data = resp.json()
            # Verification basique: liste de modeles presente
            return isinstance(data, dict) and "models" in data
    except Exception as e:  # noqa: BLE001
        log.debug("Health check Mini-PC echoue: %s", e)
        return False