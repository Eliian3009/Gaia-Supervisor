"""
prompt_proxy.py - Delegue les BROUILLONS (redaction/formatage/resume) au Mini-PC
(Radeon 780M, qwen2.5:3b local) pour economiser les tokens du cote assistant (Hermes/Nous).

Flux:
  1. assistant -> prompt_proxy.draft(system, user)
  2. proxy appelle 10.0.0.2:11434 (qwen2.5:3b) avec le registre de contexte injecte
  3. mini-PC repond -> texte compact renvoye a l'assistant (peu de tokens gaspilles)
  4. si mini-PC down -> fallback sur ollama_chat local (P1 resilient)

Le registre (registry/gaia_context.md, maintenu sur GitHub) est lu en local si present
(D:\Gaia\registry\context.md, mis a jour par Sync-Registry-MiniPC.ps1). Sinon, contexte
minimal inline.
"""
import os
from pathlib import Path

MINIPC_OLLAMA = "http://10.0.0.2:11434"
MINIPC_MODEL  = "qwen2.5:3b"
REGISTRY_CACHE = Path(r"D:\Gaia\registry\context.md")

_DEFAULT_CTX = (
    "Tu es le redacteur local de Gaia-Supervisor (mini-PC, qwen2.5:3b). "
    "Tu produis des brouillons concis et bien formates pour l'assistant principal. "
    "Sois direct, structure en markdown si utile."
)


def _load_registry() -> str:
    try:
        if REGISTRY_CACHE.exists():
            return REGISTRY_CACHE.read_text(encoding="utf-8")[:3000]
    except Exception:
        pass
    return _DEFAULT_CTX


def draft(system: str, user: str, max_tokens: int = 800, timeout: int = 90) -> str:
    """Genere un brouillon via le Mini-PC. Retourne '' si echec (fallback a faire par l'appelant)."""
    import urllib.request, json
    ctx = _load_registry()
    full_system = f"{ctx}\n\n---\n{system}" if system else ctx
    payload = {
        "model": MINIPC_MODEL,
        "messages": [
            {"role": "system", "content": full_system},
            {"role": "user", "content": user},
        ],
        "stream": False,
        "options": {"num_ctx": 4096, "num_predict": max_tokens},
    }
    req = urllib.request.Request(
        f"{MINIPC_OLLAMA}/api/chat",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        r = urllib.request.urlopen(req, timeout=timeout)
        return json.loads(r.read())["message"]["content"]
    except Exception:
        return ""  # appelant decide le fallback


def available() -> bool:
    """Le Mini-PC repond-il ?"""
    import urllib.request
    try:
        urllib.request.urlopen(f"{MINIPC_OLLAMA}/api/tags", timeout=3)
        return True
    except Exception:
        return False
