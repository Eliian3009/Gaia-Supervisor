"""personal_tracker.py — Persistance locale Ollama pour reconnection automatique.

Gère :
  - Check de l'état Ollama (disponible/connecté)
  - Persistance du contexte de session dans un fichier JSON lisible par Ollama
  - Reprise automatique de la dernière session (snapshot restore)
  - Snapshot périodique du contexte actif

Fonctionne 100% offline (localhost:11434) — pas de dépendance cloud.
"""
from __future__ import annotations

import json
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Any

# Chemins
GAIA_SUPERVISOR = Path(__file__).resolve().parents[1]
PERSONAL_DIR = GAIA_SUPERVISOR / "memory" / "personal"
SESSION_FILE = PERSONAL_DIR / "session_state.json"
OLLAMA_BASE = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_API = f"{OLLAMA_BASE}/api"

# Fallback intelligent : si l'URL est invalide (0.0.0.0 ou autre), essayer localhost
def _build_ollama_base() -> str:
    """Construit l'URL Ollama avec fallback automatique."""
    env_host = os.environ.get("OLLAMA_HOST")
    if env_host and env_host.strip().lower() not in ("", "0.0.0.0:11434", "0.0.0.0"):
        try:
            import urllib.request
            urllib.request.urlopen(f"http://{env_host}/api/tags", timeout=3)
            return f"http://{env_host}"
        except Exception:
            pass
    # Fallback localhost
    try:
        import urllib.request
        urllib.request.urlopen("http://localhost:11434/api/tags", timeout=3)
        return "http://localhost:11434"
    except Exception:
        return env_host or "http://localhost:11434"


def ensure_personal_dir() -> Path:
    PERSONAL_DIR.mkdir(parents=True, exist_ok=True)
    return PERSONAL_DIR


def check_ollama() -> dict[str, Any]:
    """Vérifie que Ollama est accessible et retourne son état."""
    base = OLLAMA_BASE
    # Fallback intelligent : ignorer 0.0.0.0 (URL invalide)
    if base in ("0.0.0.0:11434", "0.0.0.0", "http://0.0.0.0:11434"):
        base = "http://localhost:11434"
    try:
        import urllib.request
        req = urllib.request.Request(f"{base}/api/tags")
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read())
            models = data.get("models", [])
            return {
                "status": "connected",
                "models_count": len(models),
                "models": [m["name"] for m in models[:10]],
                "host": OLLAMA_BASE,
                "last_check": datetime.now().isoformat(),
            }
    except Exception as e:
        return {
            "status": "disconnected",
            "error": str(e),
            "host": OLLAMA_BASE,
            "last_check": datetime.now().isoformat(),
        }


def save_session_state(state: dict[str, Any]) -> dict[str, Any]:
    """Sauvegarde l'état de la session dans session_state.json."""
    ensure_personal_dir()
    state["saved_at"] = datetime.now().isoformat()
    with open(SESSION_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)
    return state


def load_session_state() -> dict[str, Any]:
    """Charge l'état de la session sauvegardée (si existe)."""
    if not SESSION_FILE.exists():
        return {"status": "empty", "message": "Aucune session précédente"}
    try:
        with open(SESSION_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"status": "error", "message": "Fichier de session corrompu"}


def create_snapshot(context_preview: str = "", notes: str = "") -> dict[str, Any]:
    """Crée un snapshot de la session pour reprise automatique."""
    state = {
        "snapshot_type": "session_state",
        "created_at": datetime.now().isoformat(),
        "context_preview": context_preview[-4000:] if context_preview else "",
        "notes": notes,
        "olla_status": check_ollama(),
    }
    return save_session_state(state)


def restore_session() -> dict[str, Any]:
    """Tente de restaurer la dernière session sauvegardée."""
    state = load_session_state()
    if state.get("status") == "empty":
        return state
    # Vérifie que Ollama est toujours accessible
    ollama = check_ollama()
    if ollama["status"] == "disconnected":
        state["ollama_lost"] = True
        state["ollama_error"] = ollama["error"]
    else:
        state["ollama_restored"] = True
        state["ollama_status_at_restore"] = ollama
    return state  # ← retourne TOUJOURS state (même si Ollama déconnecté)


# Point d'entrée CLI
if __name__ == "__main__":
    import sys
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "check":
        status = check_ollama()
        print(json.dumps(status, indent=2, ensure_ascii=False))
    elif cmd == "save":
        preview = sys.argv[2] if len(sys.argv) > 2 else ""
        notes = sys.argv[3] if len(sys.argv) > 3 else ""
        state = create_snapshot(preview, notes)
        print(json.dumps(state, indent=2, ensure_ascii=False))
    elif cmd == "load":
        state = load_session_state()
        print(json.dumps(state, indent=2, ensure_ascii=False))
    elif cmd == "restore":
        state = restore_session()
        print(json.dumps(state, indent=2, ensure_ascii=False))
    else:
        print(f"Usage: python {__file__} [check|save|load|restore] [preview] [notes]")
