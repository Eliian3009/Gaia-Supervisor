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
import sys, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

CONFIG_PATH = Path(r"D:\Gaia\config\gaia.json")
OLLAMA_BASE_DEFAULT = "http://127.0.0.1:11434"
OLLAMA_CHAT = f"{OLLAMA_BASE_DEFAULT}/v1/chat/completions"
NEMOTRON = "nemotron-nano:9b"

# schema de config autorise (toute cle hors schema est ignoree)
DEFAULTS = {
    "chat_model": "nemotron-nano:9b",
    "voice_model": "qwen2.5:14b-instruct-q4_K_M",
    "vision_model": "gemma4:12b",
    "embedding_model": "nomic-embed-text:latest",
    "rag_top_k": 4,
    "health_threshold": 50,
    "server_port": 8001,
    "mobile_allowed": True,
    "ollama_base": OLLAMA_BASE_DEFAULT,   # permet au mini-PC de pointer sur le noeud puissance
    "mesh_nodes": [],                      # liste de noeuds connus pour gaia_mesh
    "ntfy_base": "https://ntfy.sh",        # serveur ntfy (auto-heberge possible)
    "ntfy_topic": "gaia-mesh",             # topic de notifications (configurable)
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
    return load_cfg().get(key, default)


# --- contrat API unifie : toujours {"ok": bool, ...} ---
def ok(**data):
    return {"ok": True, **data}


def err(message, code=None):
    return {"ok": False, "error": str(message)[:160],
            **({"code": code} if code else {})}


# --- client Ollama unifie (format OpenAI /v1/chat/completions) ---
def ollama_chat(messages, model=None, timeout=90, ollama_base=None):
    import requests
    base = ollama_base or cfg("ollama_base", OLLAMA_BASE_DEFAULT)
    url = f"{base}/v1/chat/completions"
    model = model or cfg("chat_model", NEMOTRON)
    r = requests.post(url, json={"model": model, "messages": messages,
                       "stream": False, "options": {"num_ctx": 2048}}, timeout=timeout)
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
