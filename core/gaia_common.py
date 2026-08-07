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

# Version unifiee du programme (source unique). v0.1 = tout le programme
# unifie, verifie et relu (corrections P0 Nemotron Ultra appliquees).
# Lue depuis VERSION (racine) si present, sinon fallback.
import sys, json, os, time
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent

def _read_version() -> str:
    candidates: list[Path] = []
    try:
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            candidates.append(Path(meipass) / "VERSION")
    except Exception:
        pass
    candidates.append(HERE.parent / "VERSION")
    for vp in candidates:
        try:
            if vp.is_file():
                return vp.read_text(encoding="utf-8").strip()
        except Exception:
            continue
    return "0.1.0"

__version__ = _read_version()
GAIA_VERSION = __version__

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

# --- racine unique du projet (overridable env GAIA_BASE) ---
def _windows_gaia_fallback() -> Path:
    """Racine Gaia par défaut sous Windows (sans lecteur D: en dur)."""
    env_win = os.environ.get("GAIA_BASE_WINDOWS")
    if env_win:
        return Path(env_win).expanduser().resolve()
    drive = os.environ.get("SystemDrive", "C:")
    return (Path(drive) / "Gaia").resolve()


def _detect_gaia_base() -> Path:
    env = os.environ.get("GAIA_BASE")
    if env:
        return Path(env).expanduser().resolve()
    # core/ → repo root (portable)
    repo = HERE.parent
    if (repo / "os.py").exists() or (repo / "gaia_opal.py").exists():
        return repo.resolve()
    if sys.platform == "win32":
        win_default = _windows_gaia_fallback()
        if win_default.exists():
            return win_default
    return repo.resolve()


GAIA_BASE = _detect_gaia_base()
CONFIG_PATH = GAIA_BASE / "config" / "gaia.json"
OLLAMA_BASE_DEFAULT = "http://127.0.0.1:11434"
OLLAMA_CHAT = f"{OLLAMA_BASE_DEFAULT}/v1/chat/completions"
NEMOTRON = "nemotron-nano:9b"  # alias historique modules code/legacy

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
    "chat_model": "huihui_ai/huihui-4:8b",
    "voice_model": "qwen2.5:14b-instruct-q4_K_M",
    "vision_model": "gemma4:12b",
    "embedding_model": "nomic-embed-text:latest",
    "rag_top_k": 4,
    "log_level": "INFO",  # Volume 8 : niveau de log (DEBUG/INFO/WARNING/ERROR)
    "health_threshold": 50,
    "server_port": 8001,
    "server_host": "127.0.0.1",
    "mobile_allowed": True,
    "ollama_base": OLLAMA_BASE_DEFAULT,   # permet au mini-PC de pointer sur le noeud puissance
    "ollama_num_ctx": 2048,               # P1: contexte Ollama configurable (defaut 2048)
    "mesh_nodes": [],                      # liste de noeuds connus pour gaia_mesh
    "ntfy_base": "http://10.0.0.1:8080",    # serveur ntfy LOCAL (lien RJ45 direct, offline)
    "ntfy_topic": "gaia-mesh",             # topic de notifications (configurable)
    # Reactivite / ping optimal (lien RJ45 direct, offline)
    "ping_timeout": 2.0,                    # timeout ping/ollama en s (court = reactif)
    "discovery_interval": 15.0,            # intervalle healthcheck noeuds en s
    "ollama_timeout_connect": 2,           # timeout connexion Ollama (reactif)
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
    # Courriel SMTP/IMAP (v1.0 — OAuth Microsoft en v1.1)
    "smtp_host": "smtp.gmail.com",
    "smtp_port": 587,
    "imap_host": "imap.gmail.com",
    "imap_port": 993,
    # OAuth Microsoft Graph v1.1 (squelette — false par défaut)
    "oauth_ui_enabled": False,
    "litellm_enabled": False,
    "dspy_enabled": False,
    "qdrant_enabled": False,
    "qdrant_url": "http://127.0.0.1:6333",
    # HF Spaces cloud opt-in (complète apps partielles — voir docs/GAIA-OS-SPACES-STACK.md)
    "hf_spaces_enabled": False,
    "hf_token": "",
    "hf_spaces_allowlist": [
        "baidu/Unlimited-OCR",
        "microsoft/TRELLIS.2",
        "microsoft/Mage-VL",
        "microsoft/VibeVoice-ASR-BitNet",
        "owensong/Inflect-v2-Tiny-Local-TTS",
        "selfit-camera/Omni-Image-Editor",
    ],
    # Task canvas — mémoire court terme agent (Tencent-style, Python natif)
    "task_canvas_enabled": False,
    "task_canvas_offload_min_chars": 400,
    "task_canvas_mermaid_max_chars": 4000,
    # Jarvis portable — pont skills Projet-JARVIS (lib/config/skills.json)
    "jarvis_skills_enabled": True,
    "jarvis_skills_json": r"D:\Jarvis portable\lib\config\skills.json",
    "jarvis_skills_dir": r"D:\Jarvis portable\lib\skills",
    "skills_registry_path": "config/skills.json",
    # Interface Gaia-Opal : novice (Cube chat seul) | expert (21 modules groupés)
    "ui_mode": "novice",
    # Unreal Engine 5 (pont Hermes — voir docs/UNREAL-HERMES.md)
    "unreal_project_path": "",
    "unreal_engine_root": "",
    "unreal_editor_path": "",
    "unreal_remote_control_host": "127.0.0.1",
    "unreal_remote_control_port": 30010,
    "hermes_base": "",
}

CHAT_MODEL_DEFAULT = DEFAULTS["chat_model"]


def load_cfg():
    """Charge gaia.json fusionne avec DEFAULTS. UNE seule source de config.
    Toutes les cles de gaia.json sont prises en compte (pas seulement DEFAULTS),
    DEFAULTS sert de fallback pour les cles absentes du fichier."""
    d = dict(DEFAULTS)
    if CONFIG_PATH.exists():
        try:
            raw = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            # fusionne TOUTES les cles du fichier (source unique de config)
            d.update(raw)
        except Exception:
            pass
    # Ensure-Ollama.ps1 pose GAIA_OLLAMA_BASE=http://127.0.0.1:11434 sur ce PC
    env_base = (os.environ.get("GAIA_OLLAMA_BASE") or "").strip()
    if env_base:
        d["ollama_base"] = env_base.rstrip("/")
    return d


def cfg(key, default=None):
    # Priorité: runtime override > gaia.json > DEFAULTS
    return _runtime_override.get(key, load_cfg().get(key, default))


def ollama_host_port() -> tuple[str, int]:
    """Host + port Ollama depuis config (ollama_host host:port ou ollama_base URL).

    NORME 33dbaa8 : une seule source — évite http://host:port:port dans kernel/gaia.
    """
    raw = str(
        cfg("ollama_host")
        or cfg("ollama_base", OLLAMA_BASE_DEFAULT)
        or f"{cfg('node_pc_ip', '127.0.0.1')}:{cfg('ollama_port', 11434)}"
    )
    raw = raw.replace("http://", "").replace("https://", "").strip().rstrip("/")
    if ":" in raw:
        host, port_s = raw.rsplit(":", 1)
        try:
            return host, int(port_s)
        except ValueError:
            pass
    return raw or "127.0.0.1", int(cfg("ollama_port", 11434))


def set_cfg(key, value):
    """Ecrit une cle dans gaia.json (source unique de config, NORME).
    Fusionne avec l'existant ; cree le fichier/repertoire si besoin."""
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    d = {}
    if CONFIG_PATH.exists():
        try:
            d = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        except Exception:
            d = {}
    d[key] = value
    CONFIG_PATH.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
    # reflete aussi en runtime override pour prise en compte immediate
    _runtime_override[key] = value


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
# P1: gestion erreur reseau (timeout/connection refused/HTTP) + num_ctx configurable.
# Retour : str (contenu) en succes, ou "" (et log) en echec apres retries.
# On ne leve JAMAIS d'exception vers l'appelant (robustesse > perf).
def ollama_chat(messages, model=None, timeout=90, ollama_base=None,
                num_ctx=None, max_retries=2, temperature=0.7,
                format=None, num_predict=None):
    """Interroge Ollama (endpoint OpenAI-compatible) de facon resiliente.

    - num_ctx configurable (cfg 'ollama_num_ctx', defaut 2048) ; passe None pour
      laisser Ollama choisir son defaut.
    - format/num_predict : options OpenAI (structured output, longueur).
    - gestion d'erreur reseau : ConnectionError/Timeout/HTTP != 200 -> retry
      (max_retries, backoff 1s). Echec definitif -> "" (jamais d'exception).
    - compat arriere : signature identique pour les appelants existants.
    """
    import requests
    # Compat: accept plain string prompts from older callers.
    if isinstance(messages, str):
        messages = [{"role": "user", "content": messages}]
    elif not isinstance(messages, list):
        messages = [{"role": "user", "content": str(messages)}]
    base = ollama_base or cfg("ollama_base", OLLAMA_BASE_DEFAULT)
    url = f"{base}/v1/chat/completions"
    model = model or cfg("chat_model", CHAT_MODEL_DEFAULT)
    if num_ctx is None:
        num_ctx = cfg("ollama_num_ctx", 2048)
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "temperature": temperature,
        "options": {"num_ctx": int(num_ctx)},
    }
    if format:
        payload["format"] = format
    if num_predict is not None:
        payload["options"]["num_predict"] = int(num_predict)
    # OpenRouter (et endpoints OpenAI-compatible externes) exigent un header Bearer
    headers = {"Content-Type": "application/json"}
    or_key = cfg("openrouter_key", "")
    if or_key and ("openrouter.ai" in base or "openai.com" in base):
        headers["Authorization"] = f"Bearer {or_key}"
    last_err = ""
    for attempt in range(1, max_retries + 1):
        try:
            r = requests.post(url, json=payload, headers=headers, timeout=timeout)
            if r.status_code != 200:
                last_err = f"HTTP {r.status_code}"
                # 503/502 = Ollama pas pret -> retry utile ; sinon on arrete vite
                if r.status_code not in (502, 503, 504):
                    break
            else:
                data = r.json()
                return data.get("choices", [{}])[0].get("message", {}).get("content", "")
        except requests.exceptions.ConnectionError:
            last_err = "connexion refusee (Ollama down ?)"
        except requests.exceptions.Timeout:
            last_err = f"timeout (> {timeout}s)"
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"[:120]
        # backoff avant retry
        if attempt < max_retries:
            time.sleep(min(attempt, 3))
    # echec definitif : on log (tolerant) et on retourne "" (jamais d'exception)
    try:
        import learning_log as ll
        ll.record_feedback(f"[ollama_chat] échec après {max_retries} essais: {last_err}",
                           kind="error", source="gaia_common")
    except Exception:
        pass
    return ""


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


# --- helper de chemin : tout passe par GAIA_BASE (NORME : zéro chemin en dur) ---
def path(name: str) -> Path:
    """Retourne un chemin dérivé de GAIA_BASE (config/models/faces/voix/memory/
    docs/assets/logs/agenda/repos/...). Utilise gc.cfg('base_*') si présent,
    sinon PATHS[name]. NE JAMAIS coder D:\\Gaia en dur ailleurs."""
    if name in PATHS:
        return Path(cfg(f"base_{name}", PATHS[name]))
    return Path(GAIA_BASE) / name


# --- helper subprocess sûr (NORME : utf-8 partout, jamais UnicodeDecodeError) ---
def run_cmd(cmd, timeout=60, cwd=None, env=None, check=False):
    """Lance une commande subprocess avec la norme Gaia :
    - text=True, encoding='utf-8', errors='replace' (jamais UnicodeDecodeError)
    - timeout (défaut 60 s) ; TimeoutExpired -> returncode=-1, stderr explicite
    - check=False : ne lève pas sur returncode != 0 (retourne CompletedProcess)
    Retourne un objet avec .returncode/.stdout/.stderr (str, utf-8, tolerant).
    """
    import subprocess
    try:
        return subprocess.run(
            cmd, capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=timeout, cwd=cwd, env=env, check=check,
        )
    except subprocess.TimeoutExpired as e:
        # sous text=True, e.stdout/stderr sont str ; on normalise quand même
        out = e.stdout if isinstance(e.stdout, str) else (e.stdout or b"").decode("utf-8", "replace")
        err = e.stderr if isinstance(e.stderr, str) else (e.stderr or b"").decode("utf-8", "replace")
        return SimpleNamespace(
            returncode=-1,
            stdout=out or "",
            stderr=f"timeout après {timeout}s" + (f"\n{err}" if err else ""),
        )
