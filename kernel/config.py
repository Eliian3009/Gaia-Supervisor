"""
kernel/config.py — Système de configuration du noyau.
Wrapper vers gaia_common.cfg avec overrides runtime.
"""

from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent

# Cache
_cfg_cache = {}


def reload():
    """Recharge la config depuis gaia_common."""
    _cfg_cache.clear()
    import importlib
    try:
        from core import gaia_common
        importlib.reload(gaia_common)
    except Exception:
        pass


def get(key: str, default: Any = None) -> Any:
    """Récupère une clé de config (avec cache)."""
    if key in _cfg_cache:
        return _cfg_cache[key]
    try:
        from core.gaia_common import cfg
        val = cfg(key, default)
        _cfg_cache[key] = val
        return val
    except Exception:
        return default


def set_override(key: str, value: Any):
    """Override runtime (en mémoire, pas disque)."""
    from core.gaia_common import update_runtime_config
    update_runtime_config({key: value})
    _cfg_cache[key] = value


def all() -> dict:
    """Retourne toute la config."""
    try:
        from core.gaia_common import load_cfg
        cfg = load_cfg()
        _cfg_cache.update(cfg)
        return cfg
    except Exception:
        return {}
