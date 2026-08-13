"""
multi_llm_orchestrator.py — V201 : Orchestration multi-modèles locale (Hermes/Gaia)

Objectif : orchertrer automatiquement les modèles disponibles sur le réseau Gaia
(PC Puissance + Mini-PC + fallback OpenRouter) selon la complexité de la tâche,
en maximisant :
  - Latence (local first)
  - Coût (LLM gratuit > payant)
  - Fiabilité (fallback en cascade)

Architecture :
  1. Tier GPU (RTX 4070Ti) → modèles lourds (qwen2.5:14b, gemma4:12b)
  2. Tier CPU (Mini-PC Ryzen9) → modèles légers (qwen2.5:3b, phi3)
  3. Tier Cloud (OpenRouter) → fallback si local échoue

Usage :
  - Ga-ia route les intents via intent_router (V130) → model_router (V165) → multi_llm_orchestrator
  - Trust=0 : aucune donnée utilisateur n'est envoyée au cloud sans consentement
  - Toutes les routes sont configurables via gaia.json (routing_profiles)
"""
from __future__ import annotations

import os
import sys
import time
import json
import threading
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

try:
    import gaia_common as gc
except Exception:
    gc = None

# Profils de modèles par défaut (mappe la complexité -> modèle optimal)
# Ordre : GPU puissant -> CPU léger -> cloud
_ROUTING_PROFILES = {
    "light": {  # tâches simples (météo, agenda, fichiers)
        "gpu": "qwen2.5:3b",
        "cpu": "qwen2.5:3b",
        "cloud": "meta-llama/llama-4-maverick:free",
    },
    "default": {  # conversation courante
        "gpu": "huihui_ai/huihui-4:8b",
        "cpu": "phi3",
        "cloud": "deepseek/deepseek-chat-v3-0324:free",
    },
    "code": {  # génération/review code
        "gpu": "qwen2.5-coder:14b",
        "cpu": "qwen2.5-coder:7b",
        "cloud": "deepseek/deepseek-coder:free",
    },
    "reasoning": {  # raisonnement/logique
        "gpu": "nemotron-nano:9b",
        "cpu": "qwen2.5:14b",
        "cloud": "deepseek/deepseek-chat-v3-0324:free",
    },
    "vision": {  # tâches multimodales
        "gpu": "gemma4:12b",
        "cpu": "gemma4:12b",
        "cloud": "meta-llama/llama-4-maverick:free",
    },
    "heavy": {  # tâches complexes
        "gpu": "qwen2.5:14b-instruct-q4_K_M",
        "cpu": "qwen2.5-coder:7b",
        "cloud": "deepseek/deepseek-chat-v3-0324:free",
    },
}

# Fallback OpenRouter (Trust=0 : activé uniquement si clé configurée)
_OPENROUTER_FALLBACK = "nemotron-3-nano-omni-30b-a3b-reasoning:free"

# Timeout réseau local vs cloud
_LOCAL_TIMEOUT = 5.0
_CLOUD_TIMEOUT = 30.0

_lock = threading.RLock()


def _cfg_profiles() -> Dict[str, Dict[str, str]]:
    """Profils de routing depuis la config (Trust=0 : clés validées uniquement)."""
    try:
        if gc is not None:
            custom = gc.cfg("routing_profiles", {})
            if isinstance(custom, dict):
                # Fusionne avec defaults sans écraser les tiers manquants
                merged = {}
                for tier, models in _ROUTING_PROFILES.items():
                    m = dict(models)
                    if tier in custom and isinstance(custom[tier], dict):
                        m.update({k: v for k, v in custom[tier].items()
                                  if k in ("gpu", "cpu", "cloud") and v})
                    merged[tier] = m
                return merged
    except Exception:
        pass
    return _ROUTING_PROFILES


def _ollama_available(host: str, port: int = 11434) -> bool:
    """Vérifie rapidement si Ollama répond sur une machine du réseau.

    Timeout court en mode test (GAIA_TEST_MODE=1) pour éviter les blocages.
    """
    timeout = _LOCAL_TIMEOUT / 10 if os.environ.get("GAIA_TEST_MODE", "0") == "1" else _LOCAL_TIMEOUT
    try:
        import requests
        r = requests.get(
            f"http://{host}:{port}/api/tags",
            timeout=timeout
        )
        return r.status_code == 200
    except Exception:
        return False


def _list_local_models(host: str, port: int = 11434) -> List[str]:
    """Liste les modèles disponibles sur un Ollama distant."""
    try:
        import requests
        r = requests.get(
            f"http://{host}:{port}/api/tags",
            timeout=_LOCAL_TIMEOUT
        )
        if r.status_code == 200:
            data = r.json()
            return [m["name"].split(":")[0] for m in data.get("models", [])]
    except Exception:
        pass
    return []


class MultiLLMOrchestrator:
    """Ordonnanceur multi-modèles Gaia (V201).

    Route une requête vers le modèle optimal selon :
      - complexité (light/default/code/reasoning/heavy)
      - machine disponible (GPU/CPU/cloud)
      - coût (locale gratis > cloud payant)
      - latence (local d'abord)

    Trust=0 : le cloud n'est utilisé QUE si une clé OpenRouter est présente
    dans la config et que le fallback est explicitement activé.
    """

    def __init__(self):
        self.profiles = _cfg_profiles()
        self._pc_ip = os.environ.get("GAIA_NODE_PC_IP", "10.0.0.1")
        self._minipc_ip = os.environ.get("GAIA_NODE_MINIPC_IP", "10.0.0.2")
        self._ollama_port = int(os.environ.get("GAIA_OLLAMA_PORT", "11434"))

        # Cache de disponibilité (rafraîchi périodiquement)
        self._status_cache: Dict[str, Any] = {}
        self._last_check = 0
        self._status_ttl = 15  # secondes

    def _test_mode(self) -> bool:
        """Active des timeouts courts pour les tests (sans altérer le runtime)."""
        return os.environ.get("GAIA_TEST_MODE", "0") == "1"

    def _update_status(self) -> Dict[str, Any]:
        """Vérifie la disponibilité des nœuds (cache TTL)."""
        now = time.time()
        if now - self._last_check < self._status_ttl and self._status_cache:
            return self._status_cache

        with _lock:
            if now - self._last_check < self._status_ttl and self._status_cache:
                return self._status_cache

            status = {
                "t0": now,
                "pc_puissance": {
                    "ollama": _ollama_available(self._pc_ip, self._ollama_port),
                    "models": _list_local_models(self._pc_ip, self._ollama_port) if _ollama_available(self._pc_ip, self._ollama_port) else [],
                    "gpu": True,
                },
                "mini_pc": {
                    "ollama": _ollama_available(self._minipc_ip, self._ollama_port),
                    "models": _list_local_models(self._minipc_ip, self._ollama_port) if _ollama_available(self._minipc_ip, self._ollama_port) else [],
                    "cpu_only": True,
                },
                "cloud": self._is_cloud_enabled(),
            }
            self._status_cache = status
            self._last_check = now
            return status

    def _is_cloud_enabled(self) -> bool:
        """Cloud activé uniquement si une clé OpenRouter est présente (Trust=0)."""
        try:
            if gc is not None:
                key = gc.cfg("openrouter_key", "")
                return bool(key)
        except Exception:
            pass
        return False

    def _select_tier(self, intent: str) -> str:
        """Détermine le tier de complexité depuis l'intent router (V130) ou défaut."""
        tier_hint = {
            "meteo": "light",
            "agenda": "light",
            "mail": "light",
            "domotique": "light",
            "camera": "light",
            "presence": "light",
            "fichiers": "light",
            "rappel": "light",
            "horaire": "light",
            "systeme": "default",
            "recherche": "default",
            "news": "default",
            "musique": "default",
            "code": "code",
            "plan": "reasoning",
            "3d": "heavy",
            "traduction": "heavy",
            "externe": "heavy",
            "inconnu": "heavy",
        }
        return tier_hint.get(intent, "default")

    def route(self, query: str, intent: str = "inconnu",
              force_tier: str = None, force_endpoint: str = None) -> Dict[str, Any]:
        """Route une query vers le modèle optimal.

        Args:
            query: texte de la requête
            intent: intent V130 (pour routing_profiles)
            force_tier: force un tier (light/default/code/...)
            force_endpoint: force un endpoint (gpu/cpu/cloud)

        Returns:
            dict {ok, model, endpoint, content, latency_ms, source}
        """
        t0 = time.monotonic()

        # Détermine le tier
        tier = force_tier or self._select_tier(intent)
        if tier not in self.profiles:
            tier = "default"

        profile = self.profiles.get(tier, self.profiles["default"])
        status = self._update_status()

        # Décision : GPU -> CPU -> Cloud
        endpoint = None
        model = None

        if force_endpoint:
            endpoint = force_endpoint
            model = profile.get(endpoint)
        else:
            # Priorité GPU (PC Puissance) si dispo
            if status["pc_puissance"]["ollama"]:
                # Vérifie que le modèle du profil est disponible
                available = status["pc_puissance"]["models"]
                gpu_model = profile["gpu"]
                # Extraction du nom de base (sans tag/version)
                gpu_base = gpu_model.split(":")[0]
                if gpu_base in available or gpu_model in available:
                    endpoint = "gpu"
                    model = gpu_model
                elif available:
                    # Fallback au premier modèle disponible sur GPU
                    endpoint = "gpu"
                    model = available[0]

            # Sinon, CPU (Mini-PC)
            if endpoint is None and status["mini_pc"]["ollama"]:
                available = status["mini_pc"]["models"]
                cpu_model = profile["cpu"]
                cpu_base = cpu_model.split(":")[0]
                if cpu_base in available or cpu_model in available:
                    endpoint = "cpu"
                    model = cpu_model
                elif available:
                    endpoint = "cpu"
                    model = available[0]

            # Sinon, Cloud si activé
            if endpoint is None and status["cloud"]:
                endpoint = "cloud"
                model = profile["cloud"]

        if endpoint is None:
            return {
                "ok": False,
                "endpoint": None,
                "model": None,
                "error": "Aucun modèle local ou cloud disponible (Trust=0 : fallback désactivé ou clé manquante)",
                "code": "no_model_available",
                "latency_ms": int((time.monotonic() - t0) * 1000),
                "tried": profile,
            }

        # Construction de l'appel
        host = self._pc_ip if endpoint == "gpu" else self._minipc_ip if endpoint == "cpu" else None
        timeout = _LOCAL_TIMEOUT if endpoint != "cloud" else _CLOUD_TIMEOUT

        # Appel du modèle
        result = self._invoke(
            model=model,
            endpoint=endpoint,
            query=query,
            timeout=timeout,
            host=host,
            ollama_port=self._ollama_port if host else None,
        )

        result["endpoint"] = endpoint
        result["model"] = model
        result["tier"] = tier
        result["latency_ms"] = int((time.monotonic() - t0) * 1000)
        result["intent"] = intent
        result["source"] = "local" if endpoint != "cloud" else "cloud"

        # Log Trust=0
        if gc and hasattr(gc, "log_event"):
            gc.log_event(
                "multi_llm_orchestrator",
                f"route intent={intent} tier={tier} endpoint={endpoint} "
                f"model={model} source={result['source']} "
                f"latency={result['latency_ms']}ms",
            )

        return result

    def _invoke(self, model: str, endpoint: str, query: str,
                timeout: float, host: str = None, ollama_port: int = None) -> Dict[str, Any]:
        """Invoque le modèle via le bon backend (Ollama local ou OpenRouter)."""
        if endpoint == "cloud":
            return self._invoke_cloud(model, query, timeout)
        else:
            return self._invoke_ollama(model, query, timeout, host, ollama_port)

    def _invoke_ollama(self, model: str, query: str, timeout: float,
                       host: str, port: int) -> Dict[str, Any]:
        """Appel Ollama local (PC Puissance ou Mini-PC)."""
        try:
            import gaia_common as _gc
            # Utilise gc.ollama_chat s'il existe (gestion retries + num_ctx)
            if _gc and hasattr(_gc, "ollama_chat"):
                base = f"http://{host}:{port}"
                content, meta = _gc.ollama_chat(
                    [{"role": "user", "content": query}],
                    model=model,
                    timeout=timeout,
                    ollama_base=base,
                    return_meta=True,
                    fallback=False,  # Forçage local — pas de fallback cloud ici
                    max_retries=2,
                )
                return {
                    "ok": bool(content),
                    "content": content or "",
                    "model": meta.get("model", model),
                    "prompt_tokens": meta.get("prompt_tokens", 0),
                    "completion_tokens": meta.get("completion_tokens", 0),
                    "error": meta.get("error", "") if not content else "",
                }
        except Exception as e:
            return {"ok": False, "error": str(e), "content": ""}

        return {"ok": False, "error": "ollama_chat indisponible", "content": ""}

    def _invoke_cloud(self, model: str, query: str, timeout: float) -> Dict[str, Any]:
        """Appel OpenRouter (fallback cloud, Trust=0 si clé configurée)."""
        try:
            import gaia_common as _gc
            key = _gc.cfg("openrouter_key", "") if _gc else ""
            if not key:
                return {"ok": False, "error": "Clé OpenRouter non configurée (Trust=0)", "content": ""}

            import requests
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {key}",
            }
            payload = {
                "model": model,
                "messages": [{"role": "user", "content": query}],
                "max_tokens": 2048,
            }
            base = _gc.cfg("deepseek_base", "https://openrouter.ai/api/v1") if _gc else "https://openrouter.ai/api/v1"
            r = requests.post(
                f"{base}/chat/completions",
                json=payload,
                headers=headers,
                timeout=timeout,
            )
            if r.status_code != 200:
                return {"ok": False, "error": f"HTTP {r.status_code}", "content": ""}

            data = r.json()
            content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            return {
                "ok": bool(content),
                "content": content or "",
                "model": model,
                "prompt_tokens": data.get("usage", {}).get("prompt_tokens", 0),
                "completion_tokens": data.get("usage", {}).get("completion_tokens", 0),
            }
        except Exception as e:
            return {"ok": False, "error": str(e), "content": ""}

        return {"ok": False, "error": "invocation cloud échouée", "content": ""}

    def status(self) -> Dict[str, Any]:
        """État du réseau de modèles."""
        status = self._update_status()
        return {
            "ok": True,
            "status": status,
            "profiles": list(self.profiles.keys()),
            "cloud_enabled": self._is_cloud_enabled(),
            "nodes": {
                "pc_puissance": self._pc_ip,
                "mini_pc": self._minipc_ip,
            },
        }


# Interface module Gaia (compatible avec gaia_agents / orca_orchestrator)
_orchestrator: Optional[MultiLLMOrchestrator] = None
_lock_inst = threading.Lock()


def _get() -> MultiLLMOrchestrator:
    global _orchestrator
    if _orchestrator is None:
        with _lock_inst:
            if _orchestrator is None:
                _orchestrator = MultiLLMOrchestrator()
    return _orchestrator


def route_query(query: str, intent: str = "inconnu",
                force_tier: str = None, force_endpoint: str = None) -> Dict[str, Any]:
    """Point d'entrée unique pour Gaia : route une query vers le bon modèle."""
    return _get().route(query, intent=intent, force_tier=force_tier,
                        force_endpoint=force_endpoint)


def orchestrator_status() -> Dict[str, Any]:
    """Retourne l'état du réseau de modèles."""
    return _get().status()


def list_profiles() -> List[str]:
    """Liste les profils de complexité configurables."""
    return list(_ROUTING_PROFILES.keys())


def available_models(node: str = None) -> Dict[str, List[str]]:
    """Liste les modèles disponibles sur chaque nœud (cache 15s)."""
    o = _get()
    status = o.status()["status"]
    result = {}
    for node_name in ["pc_puissance", "mini_pc"]:
        if node is None or node == node_name:
            result[node_name] = status[node_name]["models"]
    if node is None or node == "cloud":
        result["cloud"] = [v["cloud"] for v in o.profiles.values()] if status["cloud"] else []
    return result


if __name__ == "__main__":
    import json
    print(json.dumps(orchestrator_status(), indent=2, ensure_ascii=False))
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        print("\n--- Route test ---")
        result = route_query(query, intent="default")
        print(json.dumps(result, indent=2, ensure_ascii=False))
