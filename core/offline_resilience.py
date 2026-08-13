"""
offline_resilience.py — Résilience hors-ligne de Gaia-Opal (Volume 35).

But : dégrader gracieusement quand le réseau ou un LLM distant est indisponible,
sans bloquer l'UI ni planter. Offline-safe par conception.

Responsabilités :
  - is_online() : test léger (socket TCP vers un host:port configuré, timeout court).
  - mode() : 'online' | 'degraded' | 'offline' selon l'état réseau + présence Ollama.
  - guard(fn, fallback) : exécute fn, si exception/timeout -> renvoie fallback
    (jamais de crash). Utilisé pour envelopper tout appel réseau/LLM.
  - feature_flags() : dict de capacités dégradées (ex: vision, tts, llm) selon le mode.

Trust=0 / offline : aucune dépendance réseau au import ; le test réseau est
strictement optionnel (désactivable via GAIA_OFFLINE=1) et court-circuité.
"""
from __future__ import annotations

import os
import socket
import time
from typing import Dict, Any, Callable, Optional


def _forced_offline() -> bool:
    return os.environ.get("GAIA_OFFLINE", "").strip().lower() in ("1", "true", "yes")


def is_online(host: str = "", port: int = 0, timeout: float = 2.0) -> bool:
    """Test réseau léger (TCP connect). Host/port via gc.cfg si non fournis.

    Si GAIA_OFFLINE=1 -> False immédiat (zéro réseau). Graceful sur toute erreur.
    """
    if _forced_offline():
        return False
    h = host or str(_cfg_host())
    p = port or int(_cfg_port())
    if not h or not p:
        return False
    try:
        with socket.create_connection((h, p), timeout=timeout):
            return True
    except Exception:
        return False


_cfg_cache: Dict[str, Any] = {}


def _cfg(key: str, default=None):
    """Lecture gc.cfg lazy (évite import lourd au niveau module)."""
    if key in _cfg_cache:
        return _cfg_cache[key]
    try:
        import gaia_common as gc
        v = gc.cfg(key, default)
    except Exception:
        v = default
    _cfg_cache[key] = v
    return v


def _cfg_host() -> str:
    """Host Ollama NU (sans port) — passe par gc.ollama_host_port() (NORME).

    gc.cfg('ollama_host') peut contenir '127.0.0.1:11434' (format host:port hérité
    de OLLAMA_HOST) ; le passer tel quel à socket.create_connection → hostname
    invalide → is_online() faux même quand Ollama répond (bug V113 réel).
    """
    try:
        import gaia_common as gc
        host, _port = gc.ollama_host_port()
        return host
    except Exception:
        raw = _cfg("ollama_host", "127.0.0.1")
        return str(raw).replace("http://", "").replace("https://", "").rsplit(":", 1)[0]


def _cfg_port() -> int:
    return int(_cfg("ollama_port", 11434))


def ollama_available(timeout: float = 2.0) -> bool:
    """True si Ollama répond (utilise is_online sur host:port Ollama)."""
    return is_online(port=_cfg_port(), timeout=timeout)


def cluster_available(timeout: float = 2.0, registry_getter=None) -> bool:
    """V113 (Edge Farm) : True si au moins un nœud du cluster (registry V110)
    est en ligne ET possède Ollama. Interroge le NodeRegistry de façon lazy
    (tolère son absence). Permet de dégrader 'offline' -> 'degraded' même si
    le nœud compute tombe mais le head (Mini-PC) reste joignable.

    registry_getter : injectable (tests) — défaut = get_node_registry du kernel.
    """
    getter = registry_getter or _default_registry_getter()
    if getter is None:
        return False
    try:
        reg = getter()
        online = reg.online()
        return any(n.capabilities.ollama for n in online)
    except Exception:
        return False


def _default_registry_getter():
    """Get_node_registry du kernel (lazy, tolère l'absence/erreur d'import)."""
    try:
        from kernel.node import get_node_registry
        return get_node_registry
    except Exception:
        return None


def mode(registry_getter=None) -> str:
    """'offline' | 'degraded' | 'online' (V113 : sensibilité cluster).

    registry_getter : injectable (tests) — transmis à cluster_available.
    """
    if _forced_offline():
        return "offline"
    if is_online():
        return "online"
    if ollama_available():
        return "degraded"   # réseau externe ko mais LLM local ok
    if cluster_available(registry_getter=registry_getter):
        return "degraded"   # nœud compute ko mais un autre nœud Ollama en ligne
    return "offline"


def feature_flags() -> Dict[str, bool]:
    """Capacités disponibles selon le mode (pour dégrader l'UI)."""
    m = mode()
    online = m == "online"
    degraded = m in ("online", "degraded")
    return {
        "network": online,
        "llm_local": degraded,
        "vision": degraded,
        "tts": degraded,
        "cloud_search": online,
    }


def guard(fn: Callable, fallback: Any = None, label: str = "op") -> Any:
    """Exécute fn(); en cas d'exception/timeout -> fallback. Jamais de crash."""
    try:
        return fn()
    except Exception as e:
        return fallback if callable(fallback) is False else (fallback() if callable(fallback) else fallback)


def status() -> Dict[str, Any]:
    return {
        "module": "offline_resilience.py",
        "mode": mode(),
        "forced_offline": _forced_offline(),
        "features": feature_flags(),
    }


if __name__ == "__main__":
    os.environ["GAIA_OFFLINE"] = "1"
    print("mode:", mode())
    print("flags:", feature_flags())
    print("guard:", guard(lambda: 1 / 0, fallback="err"))
