"""
kernel/config.py — Système de configuration du noyau.
Wrapper vers gaia_common.cfg avec overrides runtime.
"""

from __future__ import annotations
import threading
from typing import Any

# Cache de la configuration de base (depuis gaia_common)
_cfg_cache: dict[str, Any] = {}
# Overrides runtime persistants (survivent au reload)
_runtime_overrides: dict[str, Any] = {}
# Verrou pour thread-safety
_cfg_lock = threading.RLock()
# Marqueur pour éviter de recharger la config de base inutilement
_base_config_loaded = False


def reload() -> None:
    """Recharge la config depuis gaia_common et réapplique les overrides runtime."""
    global _cfg_cache, _base_config_loaded
    with _cfg_lock:
        _cfg_cache.clear()
        _base_config_loaded = False
        # Forcer le rechargement du module gaia_common
        try:
            import importlib
            import core.gaia_common as gaia_common
            importlib.reload(gaia_common)
        except Exception:
            # Ne pas planter le noyau pour un problème de config, mais ne pas avaler silencieusement en prod
            # TODO: brancher sur un logger quand dispo
            pass
        # Réappliquer tous les overrides runtime
        if _runtime_overrides:
            try:
                from core.gaia_common import update_runtime_config
                update_runtime_config(_runtime_overrides.copy())
            except Exception:
                pass
            # Les overrides sont déjà dans _runtime_overrides, get() les verra en priorité


def get(key: str, default: Any = None) -> Any:
    """Récupère une clé de config (override > cache > gaia_common > default). Thread-safe."""
    # 1. Override runtime (priorité absolue)
    with _cfg_lock:
        if key in _runtime_overrides:
            return _runtime_overrides[key]
        if key in _cfg_cache:
            return _cfg_cache[key]

    # 2. Charger depuis gaia_common (hors verrou pour éviter deadlock sur I/O)
    try:
        from core.gaia_common import cfg
        val = cfg(key, default)
    except Exception:
        val = default

    # 3. Mettre en cache (config de base seulement)
    with _cfg_lock:
        # Ne pas cacher si c'est un override (déjà géré plus haut)
        if key not in _runtime_overrides:
            _cfg_cache[key] = val
    return val


def set_override(key: str, value: Any) -> None:
    """Override runtime (en mémoire, pas disque). Thread-safe. Propage l'erreur si échec gaia_common."""
    with _cfg_lock:
        _runtime_overrides[key] = value

    # Appliquer dans gaia_common (hors verrou)
    try:
        from core.gaia_common import update_runtime_config
        update_runtime_config({key: value})
    except Exception:
        # Rollback local pour cohérence
        with _cfg_lock:
            _runtime_overrides.pop(key, None)
        raise  # Remonter l'erreur : l'appelant doit savoir que l'override a échoué

    # Invalider le cache de base pour cette clé (l'override prend le pas)
    with _cfg_lock:
        _cfg_cache.pop(key, None)


def all() -> dict[str, Any]:
    """Retourne toute la config (copie, overrides appliqués par-dessus la base). Thread-safe."""
    global _base_config_loaded
    with _cfg_lock:
        # Charger la config de base une seule fois
        if not _base_config_loaded:
            try:
                from core.gaia_common import load_cfg
                base_cfg = load_cfg()
                _cfg_cache.update(base_cfg)
            except Exception:
                pass
            _base_config_loaded = True

        # Fusionner : base + overrides (overrides gagnent)
        result = _cfg_cache.copy()
        result.update(_runtime_overrides)
        return result