"""core/perf_profiler.py — V183 : performances.

Outils de profilage et d'optimisation pour identifier les goulots
d'étranglement et suivre les gains (complète V170 benchmark) :

  - profile(fn, n=10)     : mesure moyenne/min/max d'un callable
  - hotspot(fn, n=100)    : compte les appels internes (cProfile léger)
  - cache(fn)             : décorateur LRU mémoire (accélère les appels répétés)
  - memoize(fn)           : cache sur args (hors GPU, pour inférence légère)
  - report()              : historique des profils

Usage typique : profile(lambda: intent_router.evaluate()) pour suivre la
régression de latence (V170 complète cela en continu).
"""
from __future__ import annotations

import functools
import threading
import time
from typing import Any, Callable, Dict, List

try:
    import cProfile
    import pstats
except Exception:  # pragma: no cover
    cProfile = pstats = None

_lock = threading.RLock()
_HISTORY: List[Dict[str, Any]] = []


def profile(fn: Callable[[], Any], n: int = 10) -> Dict[str, Any]:
    """Mesure n exécutions : moyenne/min/max (ms)."""
    times = []
    for _ in range(max(1, n)):
        t0 = time.perf_counter()
        try:
            fn()
        except Exception as exc:
            return {"ok": False, "error": str(exc)[:120]}
        times.append((time.perf_counter() - t0) * 1000)
    avg = sum(times) / len(times)
    rec = {"ok": True, "calls": len(times), "avg_ms": round(avg, 3),
           "min_ms": round(min(times), 3), "max_ms": round(max(times), 3)}
    with _lock:
        _HISTORY.append({"fn": getattr(fn, "__name__", "?"), **rec})
        if len(_HISTORY) > 200:
            _HISTORY[:] = _HISTORY[-200:]
    return rec


def hotspot(fn: Callable[[], Any], n: int = 100) -> Dict[str, Any]:
    """Compte les appels internes via cProfile (top 10 fonctions)."""
    if cProfile is None:
        return {"ok": False, "error": "cProfile indisponible"}
    import io
    pr = cProfile.Profile()
    pr.enable()
    try:
        for _ in range(max(1, n)):
            fn()
    except Exception as exc:
        return {"ok": False, "error": str(exc)[:120]}
    pr.disable()
    s = io.StringIO()
    ps = pstats.Stats(pr, stream=s).sort_stats("cumulative")
    ps.print_stats(10)
    # extrait les 10 premières lignes de fonctions
    lines = [l for l in s.getvalue().splitlines() if "function calls" not in l
             and ("/" in l or "\\" in l or l.strip().startswith("0"))][:10]
    return {"ok": True, "top": lines}


def cache(maxsize: int = 128):
    """Décorateur LRU simple (sans functools.lru_cache pour compat)."""
    def decorator(fn: Callable) -> Callable:
        store: Dict[Any, Any] = {}
        order: List[Any] = []

        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            key = (args, tuple(sorted(kwargs.items())))
            if key in store:
                return store[key]
            val = fn(*args, **kwargs)
            store[key] = val
            order.append(key)
            if len(order) > maxsize:
                old = order.pop(0)
                store.pop(old, None)
            return val
        wrapper.cache_clear = lambda: (store.clear(), order.clear())
        return wrapper
    return decorator


def memoize(fn: Callable) -> Callable:
    """Alias de cache(128) pour les fonctions pures."""
    return cache(128)(fn)


def report() -> Dict[str, Any]:
    with _lock:
        return {"ok": True, "history": list(_HISTORY),
                "count": len(_HISTORY)}


if __name__ == "__main__":
    import json
    print(json.dumps(report(), indent=2, ensure_ascii=False, default=str))
