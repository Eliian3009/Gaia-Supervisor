"""core/benchmark.py — V170 : benchmark continu.

Mesure et enregistre les métriques de performance clés du système dans le
temps, pour détecter les régressions (et prouver les améliorations) :

  - bench_routeur()    : latence + précision du routeur V130
  - bench_memoire()    : temps recall (V151/V167)
  - bench_observabilite() : temps snapshot (V145)
  - bench_autodiag()   : temps diagnostic (V168)
  - record(tag)        : exécute tout et enregistre dans state/benchmarks.json
  - history()          : évolution des métriques (séries temporelles)
  - regression(pct=20) : signale les métriques qui ont dégradé de > pct %

Persistance : <GAIA_BASE>/state/benchmarks.json (borné à 200 runs).
"""
from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

try:
    from core.state_store import write_json, read_json
except Exception:  # pragma: no cover
    write_json = read_json = None

_lock = threading.RLock()
_MAX_RUNS = 200


def _state_path() -> Path:
    env = os.environ.get("GAIA_BASE")
    if env:
        return Path(env) / "state" / "benchmarks.json"
    try:
        if gc is not None:
            p = gc.cfg("base", "")
            base = Path(str(p)) if p else Path.cwd()
        else:
            base = Path.cwd()
    except Exception:
        base = Path.cwd()
    return base / "state" / "benchmarks.json"


def _load() -> Dict[str, Any]:
    if read_json is not None:
        try:
            data = read_json(_state_path(), default=None)
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    if _state_path().is_file():
        try:
            data = json.loads(_state_path().read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except Exception:
            pass
    return {"runs": []}


def _save(data: Dict[str, Any]) -> None:
    if write_json is not None:
        try:
            write_json(_state_path(), data)
            return
        except Exception:
            pass
    _state_path().parent.mkdir(parents=True, exist_ok=True)
    _state_path().write_text(json.dumps(data, indent=2, ensure_ascii=False),
                             encoding="utf-8")


def _t(fn):
    t0 = time.perf_counter()
    try:
        result = fn()
        return round((time.perf_counter() - t0) * 1000, 2), result
    except Exception as exc:
        return round((time.perf_counter() - t0) * 1000, 2), {"ok": False, "error": str(exc)[:100]}


def bench_routeur() -> Dict[str, Any]:
    from core import intent_router as ir
    ms, ev = _t(ir.evaluate)
    return {"ms": ms, "acc": ev.get("accuracy_mean"),
            "routage_sans_llm": ev.get("routage_sans_llm"),
            "ok": ev.get("ok")}


def bench_memoire() -> Dict[str, Any]:
    from core import unified_memory as um
    um.remember("episodic", evt="benchmark", detail="run")
    ms, _ = _t(lambda: um.recall("benchmark", limit=3))
    return {"ms": ms, "ok": True}


def bench_observabilite() -> Dict[str, Any]:
    from core import observability as obs
    ms, s = _t(lambda: obs.snapshot(include_peer=False))
    return {"ms": ms, "global": s.get("global"), "ok": s.get("local", {}).get("ok")}


def bench_autodiag() -> Dict[str, Any]:
    from core import auto_diag as ad
    ms, r = _t(ad.run)
    return {"ms": ms, "score": r.get("score"), "ok": r.get("ok")}


_BENCHES = {
    "routeur": bench_routeur,
    "memoire": bench_memoire,
    "observabilite": bench_observabilite,
    "autodiag": bench_autodiag,
}


def record(tag: str = "") -> Dict[str, Any]:
    """Exécute tous les benchmarks et enregistre le run daté."""
    metrics = {}
    for name, fn in _BENCHES.items():
        try:
            metrics[name] = fn()
        except Exception as exc:
            metrics[name] = {"ok": False, "error": str(exc)[:100]}
    entry = {"ts": time.time(), "tag": tag, "metrics": metrics}
    with _lock:
        data = _load()
        runs = data.setdefault("runs", [])
        runs.append(entry)
        data["runs"] = runs[-_MAX_RUNS:]
        _save(data)
    return {"ok": True, "run": entry, "count": len(data["runs"])}


def history(metric: str = "routeur", key: str = "ms",
            limit: int = 20) -> List[Dict[str, Any]]:
    """Série temporelle d'une métrique (ex: routeur.ms)."""
    with _lock:
        data = _load()
        runs = data.get("runs", [])
    out = []
    for r in runs[-limit:]:
        m = r.get("metrics", {}).get(metric, {})
        if key in m:
            out.append({"ts": r.get("ts"), "value": m[key], "tag": r.get("tag", "")})
    return out


def regression(pct: float = 20.0, metric: str = "routeur", key: str = "ms") -> Dict[str, Any]:
    """Compare la médiane des 3 derniers runs vs les 3 précédents (> pct %)."""
    h = history(metric=metric, key=key, limit=6)
    if len(h) < 6:
        return {"ok": True, "regression": False, "message": "pas assez de runs (>=6 requis)"}
    import statistics
    recent = statistics.median([x["value"] for x in h[3:]])
    older = statistics.median([x["value"] for x in h[:3]])
    if older <= 0:
        return {"ok": True, "regression": False, "message": "référence nulle"}
    delta = (recent - older) / older * 100
    return {"ok": True, "regression": delta > pct,
            "delta_pct": round(delta, 1), "recent": round(recent, 2),
            "older": round(older, 2), "metric": f"{metric}.{key}"}


def status() -> Dict[str, Any]:
    with _lock:
        data = _load()
    return {"module": "benchmark.py", "runs": len(data.get("runs", [])),
            "benches": list(_BENCHES.keys()), "max_runs": _MAX_RUNS}


if __name__ == "__main__":
    print(json.dumps(status(), indent=2, ensure_ascii=False))
