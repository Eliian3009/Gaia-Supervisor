"""
gaia_common.py - Bibliotheque commune Gaia (NORME PARTAGEE).
Tous les modules Gaia importent ceci pour : config, reponses API, client
Ollama, HTTP, logging. Evite la duplication et garantit une architecture
coherente (voir CONVENTIONS.md).

Norme :
- UNE source de config  -> load_cfg() / cfg(key)
- UN contrat API         -> ok(**data) / err(msg)  (toujours {"ok": bool, ...})
- UN client Ollama       -> ollama_chat(messages, model)
- Helpers HTTP           -> post_json / get_json
- Logging tolerant       -> log_event(source, text)

Signe : co-architecte (assistant) + utilisateur. Projet Gaia-Supervisor.
"""
import sys, json, os
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

# --- racine unique du projet (overridable env GAIA_BASE) ---
def _detect_gaia_base() -> Path:
    env = os.environ.get("GAIA_BASE")
    if env:
        return Path(env).expanduser().resolve()
    # core/ → repo root (portable ; plus de D:\Gaia hardcodé par défaut)
    repo = HERE.parent
    if (repo / "os.py").exists() or (repo / "gaia_opal.py").exists():
        return repo.resolve()
    win_default = Path(r"D:\Gaia")
    if win_default.exists():
        return win_default.resolve()
    return repo.resolve()


GAIA_BASE = _detect_gaia_base()
CONFIG_PATH = GAIA_BASE / "config" / "gaia.json"
OLLAMA_BASE_DEFAULT = "http://127.0.0.1:11434"
OLLAMA_CHAT = f"{OLLAMA_BASE_DEFAULT}/v1/chat/completions"
NEMOTRON = "nemotron-nano:9b"

# chemins dérivés (TOUS relatifs à GAIA_BASE -> plus aucun D:\Gaia en dur ailleurs)
PATHS = {
    "base": str(GAIA_BASE),
    "config": str(GAIA_BASE / "config"),
    "models": str(GAIA_BASE / "models"),
    "faces": str(GAIA_BASE / "faces"),
    "voix": str(GAIA_BASE / "voix"),
    "memory": str(GAIA_BASE / "memory"),
    "docs": str(GAIA_BASE / "docs"),
    "assets": str(GAIA_BASE / "assets"),
    "logs": str(GAIA_BASE / "logs"),
    "agenda": str(GAIA_BASE / "agenda"),
    "repos": str(GAIA_BASE / "repos"),
}

# schema de config autorise (toute cle hors schema est ignoree)
DEFAULTS = {
    "chat_model": "nemotron-nano:9b",
    "voice_model": "qwen2.5:14b-instruct-q4_K_M",
    "vision_model": "gemma4:12b",
    "embedding_model": "nomic-embed-text:latest",
    "rag_top_k": 4,
    "health_threshold": 50,
    "server_port": 8001,
    "server_host": "127.0.0.1",
    "mobile_allowed": True,
    "ollama_base": OLLAMA_BASE_DEFAULT,   # permet au mini-PC de pointer sur le noeud puissance
    "mesh_nodes": [],                      # liste de noeuds connus pour gaia_mesh
    "ntfy_base": "https://ntfy.sh",        # serveur ntfy (auto-heberge possible)
    "ntfy_topic": "gaia-mesh",             # topic de notifications (configurable)
    # chemins dérivés de GAIA_BASE (irréprochable: une seule racine)
    "base_faces": PATHS["faces"],
    "base_models": PATHS["models"],
    "base_voix": PATHS["voix"],
    "base_memory": PATHS["memory"],
    "base_docs": PATHS["docs"],
    "base_assets": PATHS["assets"],
    "base_logs": PATHS["logs"],
    "base_agenda": PATHS["agenda"],
    "base_repos": PATHS["repos"],
}


def load_cfg():
    """Charge gaia.json fusionne avec DEFAULTS. UNE seule source de config."""
    d = dict(DEFAULTS)
    if CONFIG_PATH.exists():
        try:
            raw = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            d.update({k: v for k, v in raw.items() if k in DEFAULTS})
        except Exception:
            pass
    return d


def cfg(key, default=None):
    # Priorité: runtime override > gaia.json > DEFAULTS
    return _runtime_override.get(key, load_cfg().get(key, default))


# --- config runtime dynamique (pour multi-profils M13) ---
_runtime_override = {}

def update_runtime_config(overrides: dict):
    """Met à jour la config à la volée (ex: switch profil M13)."""
    global _runtime_override
    _runtime_override.update(overrides)

def get_runtime_override(key, default=None):
    """Récupère une override runtime."""
    return _runtime_override.get(key, default)


# --- contrat API unifie : toujours {"ok": bool, ...} ---
def ok(**data):
    return {"ok": True, **data}


def err(message, code=None):
    return {"ok": False, "error": str(message)[:160],
            **({"code": code} if code else {})}


# --- client Ollama unifie (format OpenAI /v1/chat/completions) ---
def ollama_chat(messages, model=None, timeout=90, ollama_base=None, format=None, temperature=None, num_predict=None):
    import requests
    base = ollama_base or cfg("ollama_base", OLLAMA_BASE_DEFAULT)
    url = f"{base}/v1/chat/completions"
    model = model or cfg("chat_model", NEMOTRON)
    payload = {"model": model, "messages": messages, "stream": False, "options": {"num_ctx": 2048}}
    if format:
        payload["format"] = format
    if temperature is not None:
        payload.setdefault("options", {})["temperature"] = temperature
    if num_predict is not None:
        payload.setdefault("options", {})["num_predict"] = num_predict
    r = requests.post(url, json=payload, timeout=timeout)
    return r.json().get("choices", [{}])[0].get("message", {}).get("content", "")


# --- HTTP helpers ---
def post_json(url, data, timeout=30):
    import requests
    return requests.post(url, json=data, timeout=timeout).json()


def get_json(url, timeout=10):
    import requests
    return requests.get(url, timeout=timeout).json()


# --- logging tolerant via learning_log ---
def log_event(source, text, kind=None):
    try:
        import learning_log as ll
        ll.record_feedback(f"[{source}] {text}", kind=kind, source=source)
    except Exception:
        pass


# --- helper JSON tolérant (pour réponses LLM format=json) ---
def parse_json(text: str) -> dict:
    """Parse JSON en tolérant les blocs markdown ```json ...``` et guillemets simples."""
    import json, re
    if not text:
        return {}
    # Extrait le premier bloc JSON valide
    m = re.search(r"\{.*\}", text, re.DOTALL)
    if m:
        text = m.group(0)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Remplace guillemets simples -> doubles (heuristique)
        try:
            return json.loads(text.replace("'", '"'))
        except Exception:
            return {}
