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
# Ports distincts — ne pas les fusionner :
#   UDP_MESH_PORT (15050) = bind multicast GaiaTransport (GAIA_TRANSPORT_PORT)
#   JSON_TRANSPORT_PORT (8701) = clés JSON transport_port / peer_port (audit/heartbeat)
JSON_TRANSPORT_PORT = 8701
UDP_MESH_PORT = 15050
LOCAL_MODEL_DEFAULT = "hf.co/JonathanColetti/Qwen3.8-27B-Uncensored-GGUF:Q4_K_M"
VOICE_MODEL_DEFAULT = "qwen3:8b"
NEMOTRON = "nemotron-nano:9b"  # alias historique modules code/legacy

# --- Fallback OpenRouter (Volume 25) ---
# Si Ollama local échoue (exception / timeout / réponse vide) ET qu'une clé
# OpenRouter est configurée (cfg 'openrouter_key' lu depuis GAIA_BASE/config/gaia.json),
# on bascule automatiquement vers un modèle cloud de secours.
# Désactivé par défaut si aucune clé -> comportement strictement local-only.
OPENROUTER_FALLBACK_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_FALLBACK_MODEL = "nemotron-3-nano-omni-30b-a3b-reasoning:free"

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
    "plugins": str(GAIA_BASE / "plugins"),  # V140 : plugins tiers (écosystème)
}

# schema de config autorise (toute cle hors schema est ignoree)
DEFAULTS = {
    "gaia_version": __version__,
    "chat_model": LOCAL_MODEL_DEFAULT,
    "code_model": "qwen2.5-coder:14b",
    "fast_model": "qwen3:8b",
    "voice_model": VOICE_MODEL_DEFAULT,
    "vision_model": "gemma4:12b",
    "embedding_model": "nomic-embed-text:latest",
    "rag_top_k": 4,
    "log_level": "INFO",  # Volume 8 : niveau de log (DEBUG/INFO/WARNING/ERROR)
    "health_threshold": 50,
    "server_port": 8001,
    "server_host": "127.0.0.1",
    "base": str(GAIA_BASE),
    # JSON audit / heartbeat HTTP — PAS le bind UDP (voir UDP_MESH_PORT).
    "peer_ip": "",
    "peer_port": JSON_TRANSPORT_PORT,
    "transport_port": JSON_TRANSPORT_PORT,
    "heartbeat_interval": 5.0,
    "mobile_allowed": True,
    # Profils de déploiement : les clients ne deviennent jamais des nœuds canoniques.
    "device_profile": "auto",
    "node_kind": "canonical",
    "register_as_node": True,
    "tablet_ip": "",
    # Heartbeat MQTT privé, explicitement désactivé par défaut (TRUST=0).
    "mqtt_enabled": False,
    "mqtt_host": "127.0.0.1",
    "mqtt_port": 1883,
    "mqtt_topic_prefix": "gaia/heartbeat",
    "mqtt_interval": 30.0,
    "ollama_base": OLLAMA_BASE_DEFAULT,   # permet au mini-PC de pointer sur le noeud puissance
    "ollama_num_ctx": 4096,               # contexte Ollama adapté au modèle local principal
    "ollama_timeout": 90,                 # V21: timeout appel Ollama (s), configurable
    "ollama_retries": 2,                  # V21: retries appel Ollama avant echec
    "mesh_nodes": [],                      # liste de noeuds connus pour gaia_mesh
    "ntfy_base": "http://10.0.0.1:2586",    # ntfy auto-hébergé (pas rust-core :8080)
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
    # V140 : plugins tiers (écosystème) — dossier dédié, jamais dans le core
    "plugins_dir": PATHS.get("plugins", str(GAIA_BASE / "plugins")),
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
    "skills_registry_path": "config/skills.json",
    # Interface Gaia-Opal : novice (GaiaMinimalShell) | expert (24 modules groupés)
    "ui_mode": "novice",
    # Look canonique Windows : cuivre/noir glassmorphism (Orange Rouille + rail-contextuel)
    "ui_theme": "Orange Rouille",
    "theme": "Orange Rouille",
    "ui_skin": "rail-contextuel",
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
    d["gaia_version"] = __version__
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
    d["gaia_version"] = __version__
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


# --- validation de config centralisée (Volume 9) ---
# Clés listées ici : si absentes du fichier ET sans entrée DEFAULTS -> warning.
# Si un défaut code existe, le boot reste silencieux (plus de spam Windows).
# Jamais fatal : DEFAULTS garantit le fonctionnement du boot.
REQUIRED_KEYS = [
    "server_host", "server_port", "chat_model", "ollama_base", "log_level",
    "peer_ip", "peer_port", "transport_port", "heartbeat_interval",
    "base", "base_models", "base_logs", "base_memory", "base_docs",
]

# Clés dont la valeur doit être un port entier valide (1..65535)
PORT_KEYS = [
    "server_port", "peer_port", "transport_port", "mqtt_port",
    "smtp_port", "imap_port", "ollama_port", "unreal_remote_control_port",
]

# Clés de chemins de base (dossier inexistant -> warning, jamais erreur)
BASE_PATH_KEYS = [k for k in DEFAULTS if k.startswith("base_")] + ["base"]

_LOG_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")


def validate_config(path=None, data=None):
    """Valide la config gaia.json (Volume 9). Tolérant : ne lève JAMAIS.

    - path=None et data=None : valide CONFIG_PATH (GAIA_BASE/config/gaia.json).
    - data=dict              : valide ce dict (fusionné avec DEFAULTS).
    - path=chemin            : valide le fichier à ce chemin.

    Retour : liste de problèmes {"level": "error"|"warning", "key", "message"}.
    - error   : valeur invalide (port non entier, type inattendu, JSON cassé).
    - warning : clé sans défaut code absente, valeur vide explicite, ou dossier base_* inexistant.
    """
    problems: list = []
    cfg_data = dict(DEFAULTS)
    provided_keys: set = set()

    if data is None:
        p = Path(path) if path else CONFIG_PATH
        if not p.exists():
            problems.append({"level": "warning", "key": "<fichier>",
                             "message": f"config absente ({p}) — défauts utilisés"})
        else:
            try:
                raw = json.loads(p.read_text(encoding="utf-8"))
                if not isinstance(raw, dict):
                    problems.append({"level": "error", "key": "<fichier>",
                                     "message": f"racine JSON non-objet dans {p.name}"})
                    raw = {}
                cfg_data.update(raw)
                provided_keys = set(raw)
            except Exception as e:
                problems.append({"level": "error", "key": "<fichier>",
                                 "message": f"JSON invalide dans {p}: {e}"})
    else:
        if not isinstance(data, dict):
            return [{"level": "error", "key": "<data>",
                     "message": "data doit être un dict"}]
        cfg_data.update(data)
        provided_keys = set(data)

    # 1) clés obligatoires absentes du fichier
    #    - omise + défaut code  -> silencieux (le défaut s'applique)
    #    - omise sans défaut    -> warning
    #    - présente mais vide   -> warning (surcharge explicite)
    if provided_keys:
        for key in REQUIRED_KEYS:
            missing = key not in provided_keys
            empty = cfg_data.get(key) in (None, "")
            if missing and key in DEFAULTS:
                continue
            if key in ("peer_ip", "tablet_ip") and empty and not missing:
                continue  # section 5 : warning mesh optionnel, pas « clé absente »
            if missing or empty:
                dflt = DEFAULTS.get(key, "valeur par défaut du code")
                problems.append({"level": "warning", "key": key,
                                 "message": f"clé obligatoire absente — défaut appliqué: {dflt!r}"})

    # 2) ports : entiers valides (1..65535) -> erreur sinon
    for key in PORT_KEYS:
        if key not in cfg_data:
            continue
        v = cfg_data[key]
        if not isinstance(v, int) or isinstance(v, bool) or not (1 <= v <= 65535):
            problems.append({"level": "error", "key": key,
                             "message": f"port invalide: {v!r} (entier 1..65535 attendu)"})

    # 3) heartbeat_interval : numérique > 0
    hb = cfg_data.get("heartbeat_interval")
    if hb is not None and not (isinstance(hb, (int, float))
                               and not isinstance(hb, bool) and hb > 0):
        problems.append({"level": "error", "key": "heartbeat_interval",
                         "message": f"heartbeat_interval invalide: {hb!r} (numérique > 0 attendu)"})

    # 4) chemins de base : texte non vide ; dossier inexistant -> warning
    for key in BASE_PATH_KEYS:
        v = cfg_data.get(key)
        if v is None or v == "":
            continue
        if not isinstance(v, str):
            problems.append({"level": "error", "key": key,
                             "message": f"chemin non-texte: {v!r}"})
            continue
        p = Path(v).expanduser()
        if not p.is_absolute():
            p = (GAIA_BASE / p).resolve()
        if not p.exists():
            problems.append({"level": "warning", "key": key,
                             "message": f"dossier inexistant ({p}) — créé au besoin"})

    # 5) hôtes/IP : texte non vide. peer_ip="" (DEFAULTS / standalone) = warning, pas ERROR.
    _optional_empty_hosts = ("peer_ip", "tablet_ip")
    for key in ("server_host", "peer_ip", "transport_host"):
        v = cfg_data.get(key)
        if v is None:
            continue
        if not isinstance(v, str) or not v.strip():
            if key in _optional_empty_hosts and isinstance(v, str):
                problems.append({
                    "level": "warning",
                    "key": key,
                    "message": f"hôte/IP vide ({key}) — mesh pair optionnel, pas une erreur de boot",
                })
            else:
                problems.append({"level": "error", "key": key,
                                 "message": f"hôte/IP non valide: {v!r}"})

    # 6) log_level connu (inconnu -> INFO par défaut dans le logger)
    ll = cfg_data.get("log_level")
    if ll and str(ll).upper() not in _LOG_LEVELS:
        problems.append({"level": "warning", "key": "log_level",
                         "message": f"niveau inconnu: {ll!r} (INFO par défaut)"})

    # 7) sections optionnelles (twinmotion/unreal) : si présentes, objets JSON
    for key in ("twinmotion", "unreal"):
        v = cfg_data.get(key)
        if v is not None and not isinstance(v, dict):
            problems.append({"level": "error", "key": key,
                             "message": f"section {key} doit être un objet JSON"})

    return problems


# --- contrat API unifie : toujours {"ok": bool, ...} ---
def ok(**data):
    return {"ok": True, **data}


def err(message, code=None, **data):
    return {"ok": False, "error": str(message)[:160],
            **({"code": code} if code else {}), **data}


# --- client Ollama unifie (format OpenAI /v1/chat/completions) ---
# P1: gestion erreur reseau (timeout/connection refused/HTTP) + num_ctx configurable.
# Retour : str (contenu) en succes, ou "" (et log) en echec apres retries.
# On ne leve JAMAIS d'exception vers l'appelant (robustesse > perf).
def ollama_chat(messages, model=None, timeout=None, ollama_base=None,
                num_ctx=None, max_retries=None, temperature=0.7,
                format=None, num_predict=None, stream=False, return_meta=False,
                fallback=True, fallback_model=None):
    """Interroge Ollama (endpoint OpenAI-compatible) de facon resiliente.

    - num_ctx configurable (cfg 'ollama_num_ctx', defaut 2048) ; passe None pour
      laisser Ollama choisir son defaut.
    - timeout/max_retries (V21) : defaut via gc.cfg ('ollama_timeout'/'ollama_retries').
    - stream (V21) : True = streaming SSE (contenu concatene, API inchangee).
    - return_meta (V21) : True -> tuple (contenu, meta) avec modele, tokens
      (prompt/completion/total), latence (ms), retries, error. False (defaut)
      -> str, compat arriere totale.
    - format/num_predict : options OpenAI (structured output, longueur).
    - gestion d'erreur reseau : ConnectionError/Timeout/HTTP != 200 -> retry
      (max_retries, backoff 1s). Echec definitif -> "" (jamais d'exception).
    - compat arriere : signature identique pour les appelants existants.
    - fallback (V25, defaut True) : si l'appel Ollama echoue (exception/timeout/
      reponse vide) ET qu'une cle OpenRouter est configuree (cfg 'openrouter_key'),
      bascule automatiquement vers un modele cloud de secours
      (defaut nemotron-3-nano-omni-30b-a3b-reasoning:free via OpenRouter).
      Si aucune cle -> reste local-only (aucun appel reseau externe).
      fallback=False desactive la bascule (comportement strictement local).
    """
    import requests
    if timeout is None:
        timeout = cfg("ollama_timeout", 90)
    if max_retries is None:
        max_retries = cfg("ollama_retries", 2)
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
        "stream": bool(stream),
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
    t0 = time.monotonic()
    attempts = 0
    meta = {"model": model, "prompt_tokens": 0, "completion_tokens": 0,
            "total_tokens": 0, "latency_ms": 0, "retries": 0, "error": ""}
    for attempt in range(1, max_retries + 1):
        attempts = attempt
        try:
            r = requests.post(url, json=payload, headers=headers, timeout=timeout,
                              stream=bool(stream))
            if r.status_code != 200:
                last_err = f"HTTP {r.status_code}"
                # 503/502 = Ollama pas pret -> retry utile ; sinon on arrete vite
                if r.status_code not in (502, 503, 504):
                    break
            else:
                if stream:
                    content = []
                    for line in r.iter_lines(decode_unicode=True):
                        if not line:
                            continue
                        line = line.strip()
                        if not line.startswith("data:"):
                            continue
                        data = line[5:].strip()
                        if data == "[DONE]":
                            break
                        try:
                            obj = json.loads(data)
                        except Exception:
                            continue
                        delta = (obj.get("choices") or [{}])[0].get("delta", {})
                        c = delta.get("content")
                        if c:
                            content.append(c)
                        usage = obj.get("usage") or {}
                        if usage.get("total_tokens"):
                            meta["prompt_tokens"] = usage.get("prompt_tokens", 0)
                            meta["completion_tokens"] = usage.get("completion_tokens", 0)
                            meta["total_tokens"] = usage.get("total_tokens", 0)
                    text = "".join(content)
                else:
                    data = r.json()
                    usage = data.get("usage") or {}
                    meta["prompt_tokens"] = usage.get("prompt_tokens", 0)
                    meta["completion_tokens"] = usage.get("completion_tokens", 0)
                    meta["total_tokens"] = usage.get("total_tokens", 0)
                    text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                meta["retries"] = attempts
                meta["latency_ms"] = int((time.monotonic() - t0) * 1000)
                return (text, meta) if return_meta else text
        except requests.exceptions.ConnectionError:
            last_err = "connexion refusee (Ollama down ?)"
        except requests.exceptions.Timeout:
            last_err = f"timeout (> {timeout}s)"
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"[:120]
        # backoff avant retry
        if attempt < max_retries:
            time.sleep(min(attempt, 3))
    # echec definitif Ollama : on log (tolerant)
    meta.update({"retries": attempts,
                 "latency_ms": int((time.monotonic() - t0) * 1000),
                 "error": last_err,
                 "backend": "ollama"})
    try:
        import learning_log as ll
        ll.record_feedback(f"[ollama_chat] échec après {max_retries} essais: {last_err}",
                           kind="error", source="gaia_common")
    except Exception:
        pass
    failed_result = ("", meta) if return_meta else ""
    # --- V25 : bascule automatique OpenRouter si Ollama KO et clé présente ---
    if fallback:
        or_key = cfg("openrouter_key", "")
        if or_key:
            fb_model = fallback_model or cfg("openrouter_fallback_model", OPENROUTER_FALLBACK_MODEL)
            log_event("ollama_chat",
                      f"Ollama KO ({last_err}) -> bascule fallback OpenRouter ({fb_model})",
                      kind="warning")
            return _openrouter_fallback(
                messages, model=fb_model, timeout=timeout, temperature=temperature,
                format=format, num_predict=num_predict, stream=stream,
                return_meta=return_meta, api_key=or_key)
        else:
            log_event("ollama_chat",
                      "fallback OpenRouter désactivé (openrouter_key absente) -> local-only",
                      kind="info")
    return failed_result


# --- Fallback OpenRouter (V25) : appel direct OpenRouter (OpenAI-compatible) ---
def _openrouter_fallback(messages, model, timeout=None, temperature=0.7,
                         format=None, num_predict=None, stream=False,
                         return_meta=False, api_key=""):
    """Appel direct OpenRouter (endpoint OpenAI-compatible) — fallback V25.

    Utilise OPENROUTER_FALLBACK_URL avec header Authorization: Bearer <api_key>.
    Ne lève JAMAIS d'exception : en échec retourne "" (ou ("", meta)).
    """
    import requests
    # normalisation tolérante des messages (appelants historiques)
    if isinstance(messages, str):
        messages = [{"role": "user", "content": messages}]
    elif not isinstance(messages, list):
        messages = [{"role": "user", "content": str(messages)}]
    url = OPENROUTER_FALLBACK_URL
    payload = {
        "model": model,
        "messages": messages,
        "stream": bool(stream),
        "temperature": temperature,
    }
    if format:
        payload["format"] = format
    if num_predict is not None:
        payload["max_tokens"] = int(num_predict)
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
        "HTTP-Referer": "https://gaia.local",
        "X-Title": "Gaia-Opal",
    }
    t0 = time.monotonic()
    meta = {"model": model, "prompt_tokens": 0, "completion_tokens": 0,
            "total_tokens": 0, "latency_ms": 0, "retries": 0, "error": "",
            "backend": "openrouter"}
    try:
        r = requests.post(url, json=payload, headers=headers,
                          timeout=timeout or 90, stream=bool(stream))
        if r.status_code != 200:
            meta["error"] = f"HTTP {r.status_code}"
            log_event("ollama_chat", f"fallback OpenRouter échec: HTTP {r.status_code}",
                      kind="error")
            return ("", meta) if return_meta else ""
        if stream:
            content = []
            for line in r.iter_lines(decode_unicode=True):
                if not line:
                    continue
                line = line.strip()
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                try:
                    obj = json.loads(data)
                except Exception:
                    continue
                delta = (obj.get("choices") or [{}])[0].get("delta", {})
                c = delta.get("content")
                if c:
                    content.append(c)
                usage = obj.get("usage") or {}
                if usage.get("total_tokens"):
                    meta["prompt_tokens"] = usage.get("prompt_tokens", 0)
                    meta["completion_tokens"] = usage.get("completion_tokens", 0)
                    meta["total_tokens"] = usage.get("total_tokens", 0)
            text = "".join(content)
        else:
            data = r.json()
            usage = data.get("usage") or {}
            meta["prompt_tokens"] = usage.get("prompt_tokens", 0)
            meta["completion_tokens"] = usage.get("completion_tokens", 0)
            meta["total_tokens"] = usage.get("total_tokens", 0)
            text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        meta["latency_ms"] = int((time.monotonic() - t0) * 1000)
        log_event("ollama_chat", f"fallback OpenRouter OK ({model})", kind="info")
        return (text, meta) if return_meta else text
    except Exception as e:
        meta["error"] = f"{type(e).__name__}: {e}"[:120]
        log_event("ollama_chat", f"fallback OpenRouter exception: {meta['error']}",
                  kind="error")
        return ("", meta) if return_meta else ""


def ollama_chat_with_fallback(messages, model=None, timeout=None, ollama_base=None,
                              num_ctx=None, max_retries=None, temperature=0.7,
                              format=None, num_predict=None, stream=False,
                              return_meta=False, fallback_model=None):
    """Wrapper explicite de ollama_chat avec fallback OpenRouter actif (V25).

    Identique à ollama_chat(fallback=True). Fourni pour la lisibilité et les
    appelants qui veulent nommer explicitement la bascule de secours cloud.
    """
    return ollama_chat(messages, model=model, timeout=timeout, ollama_base=ollama_base,
                       num_ctx=num_ctx, max_retries=max_retries, temperature=temperature,
                       format=format, num_predict=num_predict, stream=stream,
                       return_meta=return_meta, fallback=True,
                       fallback_model=fallback_model)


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
