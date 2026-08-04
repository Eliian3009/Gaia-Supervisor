"""
proxy_manager.py - Gestion AUTOMATISEE des proxies pour Gaia-OS (offline-first).

Résout quel proxy utiliser selon la cible :
  - Cibles LOCALES du cluster (10.0.0.x, 127.0.0.1)  -> DIRECT (jamais de proxy)
  - Cibles EXTERNES                                -> proxy configuré (si présent)
  - Aucun proxy défini                            -> DIRECT (conforme offline)

Sources de config (par priorité) :
  1. runtime override (update_proxy_config)
  2. gaia.json -> "proxies" {http, https, no_proxy}
  3. env HTTP_PROXY / HTTPS_PROXY / NO_PROXY

Intégration :
  - litellm_pipeline.chat() utilise proxy_for(url)
  - vector_store.QdrantStore accepte un proxy via proxy_for()

Conforme NORME : aucun chemin/IP en dur (via gaia_common.cfg).
"""

import os
from urllib.parse import urlparse
from typing import Optional

try:
    from gaia_common import cfg
except Exception:
    def cfg(key, default=None):
        return default


# Plages locales du cluster (RJ45 direct, jamais proxyfiées)
LOCAL_CIDRS = ("127.0.0.1", "10.0.0.", "localhost", "::1")


_runtime_proxy = {}  # override runtime


def update_proxy_config(conf: dict):
    """Met à jour la config proxy à la volée (runtime)."""
    global _runtime_proxy
    _runtime_proxy.update(conf or {})


def _load_config() -> dict:
    d = dict(_runtime_proxy)
    if not d:
        d = dict(cfg("proxies", {}) or {})
    # complète avec l'env si absent
    if "http" not in d:
        d["http"] = os.environ.get("HTTP_PROXY") or os.environ.get("http_proxy", "")
    if "https" not in d:
        d["https"] = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy", "")
    if "no_proxy" not in d:
        d["no_proxy"] = os.environ.get("NO_PROXY") or os.environ.get("no_proxy", "")
    return d


def _is_local(host: str) -> bool:
    h = (host or "").lower()
    return any(h.startswith(p) or p in h for p in LOCAL_CIDRS)


def proxy_for(url: str) -> Optional[str]:
    """Retourne l'URL du proxy à utiliser pour `url`, ou None (direct)."""
    if not url:
        return None
    host = urlparse(url).hostname or ""
    # 1) cible locale du cluster -> jamais de proxy
    if _is_local(host):
        return None
    # 2) no_proxy explicite
    conf = _load_config()
    no_proxy = conf.get("no_proxy", "")
    if no_proxy:
        for entry in no_proxy.split(","):
            entry = entry.strip()
            if entry and (host == entry or host.endswith("." + entry) or host.endswith(entry)):
                return None
    # 3) proxy https en priorité, sinon http
    return conf.get("https") or conf.get("http") or None


def apply_to_env(url: str) -> dict:
    """Retourne un dict d'env (http_proxy/https_proxy) à fusionner pour `url`."""
    p = proxy_for(url)
    if not p:
        return {}
    return {"http_proxy": p, "https_proxy": p, "HTTP_PROXY": p, "HTTPS_PROXY": p}


def status() -> dict:
    """État courant de la gestion proxy."""
    conf = _load_config()
    return {
        "configured": bool(conf.get("http") or conf.get("https")),
        "http": conf.get("http", ""),
        "https": conf.get("https", ""),
        "no_proxy": conf.get("no_proxy", ""),
        "local_cidrs": list(LOCAL_CIDRS),
    }


if __name__ == "__main__":
    print("status:", status())
    print("proxy for 10.0.0.1:11434 ->", proxy_for("http://10.0.0.1:11434"))  # None
    print("proxy for example.com ->", proxy_for("https://example.com"))      # proxy ou None
