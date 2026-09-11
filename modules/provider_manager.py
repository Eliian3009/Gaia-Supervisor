"""modules/provider_manager.py — Gestionnaire de providers IA.

Inspiré de opencode-tool.html — Gère les clés API, l'import/export
de configurations, et l'actualisation des modèles depuis chaque provider.
"""
from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


def config_dir() -> Path:
    """Dossier config dérivé de GAIA_BASE (jamais de chemin personnel en dur)."""
    env = os.environ.get("GAIA_BASE")
    if env:
        return Path(env).expanduser().resolve() / "config"
    try:
        import gaia_common as gc

        return Path(gc.path("config"))
    except Exception:
        return Path(__file__).resolve().parent.parent / "config"


def env_file() -> Path:
    return config_dir() / ".env"


def opencode_file() -> Path:
    return config_dir() / "opencode.json"


def providers_file() -> Path:
    return config_dir() / "providers.json"


def _ensure_config_dir() -> Path:
    d = config_dir()
    d.mkdir(parents=True, exist_ok=True)
    return d


# Alias de compat (évalués à l'appel via les fonctions ci-dessus).
CONFIG_DIR = config_dir()
ENV_FILE = env_file()
OPENCOD_FILE = opencode_file()
PROVIDERS_FILE = providers_file()

# Liste des providers supportés avec leurs infos
SUPPORTED_PROVIDERS = {
    "ollama": {
        "name": "Ollama",
        "env_var": "",
        "key_url": "",
        "status": "free",
        "status_label": "🟢 Local",
        "limits": "Illimité (local)",
        "models": "Tous modèles (qwen3, llama3, gemma4, etc.)",
    },
    "lmstudio": {
        "name": "LM Studio",
        "env_var": "",
        "key_url": "",
        "status": "free",
        "status_label": "🟢 Local",
        "limits": "Illimité (local)",
        "models": "Tous modèles",
    },
    "groq": {
        "name": "Groq",
        "env_var": "GROQ_API_KEY",
        "key_url": "https://console.groq.com/keys",
        "status": "free",
        "status_label": "🟢 Gratuit",
        "limits": "14 400 req/jour",
        "models": "Llama 3, Mixtral, Gemma2",
    },
    "cerebras": {
        "name": "Cerebras",
        "env_var": "CEREBRAS_API_KEY",
        "key_url": "https://cloud.cerebras.ai/",
        "status": "free",
        "status_label": "🟢 Gratuit",
        "limits": "Illimité (gratuit)",
        "models": "Llama 3.1, 70B",
    },
    "github_models": {
        "name": "GitHub Models",
        "env_var": "GITHUB_TOKEN",
        "key_url": "https://github.com/settings/tokens",
        "status": "free",
        "status_label": "🟢 Gratuit",
        "limits": "5 000 req/h (avec token)",
        "models": "GPT-4o, Llama 3, Phi-3, Cohere",
    },
    "huggingface": {
        "name": "HuggingFace",
        "env_var": "HUGGINGFACE_TOKEN",
        "key_url": "https://huggingface.co/settings/tokens",
        "status": "free",
        "status_label": "🟢 Gratuit",
        "limits": "1 000 req/jour",
        "models": "Tous modèles HuggingFace",
    },
    "deepseek": {
        "name": "DeepSeek",
        "env_var": "DEEPSEEK_API_KEY",
        "key_url": "https://platform.deepseek.com/api_keys",
        "status": "trial",
        "status_label": "🟡 Essai ($1-2 gratuit)",
        "limits": "Crédit limité",
        "models": "DeepSeek-V3, DeepSeek-R1",
    },
    "mistral": {
        "name": "Mistral",
        "env_var": "MISTRAL_API_KEY",
        "key_url": "https://console.mistral.ai/api-keys/",
        "status": "trial",
        "status_label": "🟡 Essai (€5 gratuit)",
        "limits": "Crédit limité",
        "models": "Mistral 7B, Mixtral 8x7B",
    },
    "sambanova": {
        "name": "SambaNova",
        "env_var": "SAMBANOVA_API_KEY",
        "key_url": "https://cloud.sambanova.ai/",
        "status": "free",
        "status_label": "🟢 Gratuit",
        "limits": "Gratuit",
        "models": "Llama 3.1, 70B",
    },
    "nvidia_nim": {
        "name": "NVIDIA NIM",
        "env_var": "NVIDIA_NIM_API_KEY",
        "key_url": "https://integrate.nvidia.com/",
        "status": "free",
        "status_label": "🟢 Gratuit",
        "limits": "Gratuit",
        "models": "Llama 3, Nemotron",
    },
    "together": {
        "name": "Together",
        "env_var": "TOGETHER_API_KEY",
        "key_url": "https://api.together.xyz/settings/api-keys",
        "status": "trial",
        "status_label": "🟡 Essai ($1 gratuit)",
        "limits": "Crédit limité",
        "models": "Llama 3, Mixtral, Qwen",
    },
    "fireworks": {
        "name": "Fireworks",
        "env_var": "FIREWORKS_API_KEY",
        "key_url": "https://fireworks.ai/api-keys",
        "status": "trial",
        "status_label": "🟡 Essai ($1 gratuit)",
        "limits": "Crédit limité",
        "models": "Llama 3, Mixtral",
    },
    "perplexity": {
        "name": "Perplexity",
        "env_var": "PERPLEXITY_API_KEY",
        "key_url": "https://www.perplexity.ai/settings/api",
        "status": "paid",
        "status_label": "🔴 Payant",
        "limits": "Carte requise",
        "models": "Llama 3, Sonar",
    },
    "cohere": {
        "name": "Cohere",
        "env_var": "COHERE_API_KEY",
        "key_url": "https://dashboard.cohere.com/api-keys",
        "status": "trial",
        "status_label": "🟡 Essai",
        "limits": "Crédit limité",
        "models": "Command R, Command R+",
    },
    "ai21": {
        "name": "AI21",
        "env_var": "AI21_API_KEY",
        "key_url": "https://studio.ai21.com/api-keys",
        "status": "trial",
        "status_label": "🟡 Essai",
        "limits": "Crédit limité",
        "models": "Jamba, Jurassic-2",
    },
    "deepinfra": {
        "name": "DeepInfra",
        "env_var": "DEEPINFRA_API_KEY",
        "key_url": "https://deepinfra.com/dash/api_keys",
        "status": "trial",
        "status_label": "🟡 Essai",
        "limits": "Crédit limité",
        "models": "Llama 3, Mixtral",
    },
    "openrouter": {
        "name": "OpenRouter",
        "env_var": "OPENROUTER_API_KEY",
        "key_url": "https://openrouter.ai/keys",
        "status": "trial",
        "status_label": "🟡 Essai",
        "limits": "Crédit limité",
        "models": "Multi-provider",
    },
    "xai": {
        "name": "xAI",
        "env_var": "XAI_API_KEY",
        "key_url": "https://console.x.ai/",
        "status": "paid",
        "status_label": "🔴 Payant",
        "limits": "Carte requise",
        "models": "Grok",
    },
    "zhipu": {
        "name": "Zhipu AI",
        "env_var": "ZHIPU_API_KEY",
        "key_url": "https://open.bigmodel.cn/usercenter/apikeys",
        "status": "trial",
        "status_label": "🟡 Essai",
        "limits": "Crédit limité",
        "models": "GLM-4",
    },
}


def _fetch_ollama_tags(timeout: float = 1.5) -> dict:
    """GET /api/tags — urllib (pas de dépendance requests). Injectable pour les tests."""
    import json
    import urllib.request

    try:
        import gaia_common as gc

        host, port = gc.ollama_host_port()
    except Exception:
        host, port = "127.0.0.1", 11434
    url = f"http://{host}:{port}/api/tags"
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def ollama_live_status(timeout: float = 1.5) -> dict:
    """Statut live Ollama : online, modèles, host. Ne lève jamais."""
    try:
        import gaia_common as gc

        host, port = gc.ollama_host_port()
    except Exception:
        host, port = "127.0.0.1", 11434
    try:
        data = _fetch_ollama_tags(timeout=timeout)
        models = [
            m.get("name")
            for m in (data or {}).get("models", [])
            if isinstance(m, dict) and m.get("name")
        ]
        return {
            "ok": True,
            "online": True,
            "host": host,
            "port": port,
            "models": models,
            "count": len(models),
        }
    except Exception as e:
        return {
            "ok": True,
            "online": False,
            "host": host,
            "port": port,
            "models": [],
            "count": 0,
            "error": str(e)[:160],
        }


class ProviderManager:
    """Gestionnaire de providers IA."""
    
    def __init__(self):
        self._keys: dict[str, str] = {}  # provider → api_key
        self._load_keys()
    
    def _load_keys(self):
        """Charge les clés depuis l'environnement puis le fichier .env."""
        for pid, info in SUPPORTED_PROVIDERS.items():
            env_var = info.get("env_var") or ""
            if env_var and os.environ.get(env_var):
                self._keys[pid] = os.environ[env_var].strip()
        path = env_file()
        if path.exists():
            with open(path, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if "=" in line and not line.startswith("#"):
                        key, value = line.split("=", 1)
                        key = key.strip()
                        value = value.strip().strip('"').strip("'")
                        for pid, info in SUPPORTED_PROVIDERS.items():
                            if info["env_var"] == key and value:
                                self._keys[pid] = value
                                break
    
    def get_key(self, provider_id: str) -> Optional[str]:
        """Récupère la clé d'un provider."""
        return self._keys.get(provider_id)
    
    def set_key(self, provider_id: str, key: str):
        """Enregistre la clé d'un provider."""
        if provider_id not in SUPPORTED_PROVIDERS:
            return
        
        self._keys[provider_id] = key
        self._save_keys()
    
    def remove_key(self, provider_id: str):
        """Supprime la clé d'un provider."""
        if provider_id in self._keys:
            del self._keys[provider_id]
            self._save_keys()
    
    def _save_keys(self):
        """Sauvegarde les clés dans le fichier .env."""
        _ensure_config_dir()
        path = env_file()
        # Lire l'existant pour préserver les autres variables
        lines = []
        if path.exists():
            with open(path, encoding="utf-8") as f:
                lines = f.readlines()
        
        # Mettre à jour/ajouter les clés
        existing_vars = set()
        new_lines = []
        for line in lines:
            line_stripped = line.strip()
            if "=" in line_stripped and not line_stripped.startswith("#"):
                var_name = line_stripped.split("=", 1)[0].strip()
                # Est-ce une variable de provider ?
                provider_to_update = None
                for pid, info in SUPPORTED_PROVIDERS.items():
                    if info["env_var"] == var_name and pid in self._keys:
                        provider_to_update = pid
                        break
                
                if provider_to_update:
                    new_lines.append(f'{var_name}="{self._keys[provider_to_update]}"\n')
                    existing_vars.add(var_name)
                else:
                    new_lines.append(line)
            else:
                new_lines.append(line)
        
        # Ajouter les nouvelles clés manquantes
        for pid, key in self._keys.items():
            env_var = SUPPORTED_PROVIDERS[pid]["env_var"]
            if env_var and env_var not in existing_vars:
                new_lines.append(f'{env_var}="{key}"\n')
        
        with open(path, "w", encoding="utf-8") as f:
            f.writelines(new_lines)
    
    def get_all_keys(self) -> dict[str, str]:
        """Récupère toutes les clés."""
        return dict(self._keys)
    
    def get_provider_info(self, provider_id: str) -> Optional[dict]:
        """Récupère les infos d'un provider."""
        return SUPPORTED_PROVIDERS.get(provider_id)
    
    def get_all_providers(self) -> dict[str, dict]:
        """Récupère tous les providers."""
        return SUPPORTED_PROVIDERS
    
    def get_configured_providers(self) -> list[str]:
        """Liste les providers configurés (avec clé)."""
        return list(self._keys.keys())
    
    def get_free_providers(self) -> list[str]:
        """Liste les providers gratuits."""
        return [pid for pid, info in SUPPORTED_PROVIDERS.items() if info["status"] == "free"]
    
    def get_trial_providers(self) -> list[str]:
        """Liste les providers en essai."""
        return [pid for pid, info in SUPPORTED_PROVIDERS.items() if info["status"] == "trial"]
    
    def get_paid_providers(self) -> list[str]:
        """Liste les providers payants."""
        return [pid for pid, info in SUPPORTED_PROVIDERS.items() if info["status"] == "paid"]
    
    def export_config(self) -> dict:
        """Exporte la configuration complète."""
        return {
            "keys": {pid: "***" for pid in self._keys},  # Masquer les clés
            "providers": list(self._keys.keys()),
            "count": len(self._keys),
        }
    
    def import_env_file(self, filepath: str) -> int:
        """Importe un fichier .env existant."""
        count = 0
        with open(filepath, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if "=" in line and not line.startswith("#"):
                    key, value = line.split("=", 1)
                    key = key.strip()
                    value = value.strip().strip('"').strip("'")
                    for pid, info in SUPPORTED_PROVIDERS.items():
                        if info["env_var"] == key:
                            self._keys[pid] = value
                            count += 1
                            break
        
        if count > 0:
            self._save_keys()
        return count
    
    def generate_opencode_json(self) -> dict:
        """Génère la configuration opencode.json."""
        providers_config = {}
        
        for pid, info in SUPPORTED_PROVIDERS.items():
            if pid in ["ollama", "lmstudio"]:
                # Providers locaux
                providers_config[pid] = {
                    "baseURL": "http://localhost:11434" if pid == "ollama" else "http://localhost:1234",
                    "models": [],
                }
            elif pid in self._keys:
                # Provider avec clé
                providers_config[pid] = {
                    "apiKey": self._keys[pid],
                    "models": [],
                }
        
        return {
            "providers": providers_config,
            "defaultProvider": "ollama",
        }
    
    def download_opencode_json(self) -> Optional[str]:
        """Sauvegarde le opencode.json et retourne le chemin."""
        _ensure_config_dir()
        config = self.generate_opencode_json()
        path = opencode_file()
        with open(path, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        return str(path)
    
    def get_status(self) -> dict:
        """Statut du gestionnaire."""
        ollama = ollama_live_status()
        return {
            "total_providers": len(SUPPORTED_PROVIDERS),
            "configured": len(self._keys),
            "free": len(self.get_free_providers()),
            "trial": len(self.get_trial_providers()),
            "paid": len(self.get_paid_providers()),
            "ollama": ollama,
        }

    def import_opencode_file(self, filepath: str) -> int:
        """Importe les clés depuis un opencode.json."""
        count = 0
        with open(filepath, encoding="utf-8") as f:
            data = json.load(f)
        providers = data.get("providers") or {}
        if isinstance(providers, dict):
            for pid, cfg in providers.items():
                if pid not in SUPPORTED_PROVIDERS or not isinstance(cfg, dict):
                    continue
                key = cfg.get("apiKey") or cfg.get("api_key") or ""
                if key:
                    self._keys[pid] = str(key)
                    count += 1
        if count > 0:
            self._save_keys()
        return count


# Instance globale
provider_manager = ProviderManager()
