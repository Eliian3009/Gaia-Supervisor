"""eval_loop.py — V132 : évaluation continue des modèles locaux.

Boucle périodique qui relance le benchmark (eval_models.run_benchmark) sur les
modèles locaux Ollama, sans re-bencher si rien n'a changé (cache temporel).
L'historique est conservé (rapports JSON datés dans gc.path('bench')).

API :
  - run_once(models=None, questions=None) -> dict  (benchmark immédiat)
  - maybe_run(interval_h=24.0, force=False) -> dict (skip si trop récent)
  - history() -> list[dict] (rapports passés, plus récent en premier)

Offline-first, Trust=0 : aucun chemin en dur (gc.path), aucune écriture hors
gc.path('bench'). Les erreurs de benchmark sont capturées, jamais fatales.
"""
from __future__ import annotations

import json
import os
import time
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional

try:
    from core.eval_models import run_benchmark
except Exception:  # pragma: no cover
    run_benchmark = None

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None


def _bench_dir():
    if gc is not None and hasattr(gc, "path"):
        try:
            return gc.path("bench")
        except Exception:
            pass
    return None


def _latest_report() -> Optional[Dict[str, Any]]:
    d = _bench_dir()
    if not d or not os.path.isdir(d):
        return None
    reports = []
    for fn in os.listdir(d):
        if fn.startswith("bench_") and fn.endswith(".json"):
            try:
                with open(os.path.join(d, fn), "r", encoding="utf-8") as f:
                    reports.append(json.load(f))
            except Exception:
                continue
    if not reports:
        return None
    reports.sort(key=lambda r: r.get("genere_le", ""), reverse=True)
    return reports[0]


def run_once(models=None, questions=None) -> Dict[str, Any]:
    """Benchmark immédiat (rejoue run_benchmark). Retourne le rapport."""
    if run_benchmark is None:
        return {"ok": False, "error": "eval_models indisponible"}
    try:
        rapport = run_benchmark(models=models, questions=questions)
        return {"ok": True, "rapport": rapport}
    except Exception as e:
        return {"ok": False, "error": f"{type(e).__name__}: {e}"}


def maybe_run(interval_h: float = 24.0, force: bool = False) -> Dict[str, Any]:
    """Lance le benchmark si le dernier rapport est plus vieux que interval_h.

    force=True ignore le cache. Retourne {ok, ran, skipped_reason?, rapport?}.
    """
    last = _latest_report()
    if last is not None and not force:
        try:
            ts = datetime.fromisoformat(last.get("genere_le", ""))
            age_h = (datetime.now(timezone.utc) - ts.astimezone(timezone.utc)).total_seconds() / 3600.0
        except Exception:
            age_h = interval_h + 1.0
        if age_h < interval_h:
            return {"ok": True, "ran": False, "skipped_reason": f"dernier bench il y a {age_h:.1f}h (< {interval_h}h)", "last": last}
    r = run_once()
    if not r.get("ok"):
        return r
    return {"ok": True, "ran": True, "rapport": r["rapport"]}


def history(limit: int = 5) -> List[Dict[str, Any]]:
    """Rapports passés, plus récent en premier (limit par défaut 5)."""
    d = _bench_dir()
    if not d or not os.path.isdir(d):
        return []
    reports = []
    for fn in os.listdir(d):
        if fn.startswith("bench_") and fn.endswith(".json"):
            try:
                with open(os.path.join(d, fn), "r", encoding="utf-8") as f:
                    r = json.load(f)
                    r["_file"] = fn
                    reports.append(r)
            except Exception:
                continue
    reports.sort(key=lambda r: r.get("genere_le", ""), reverse=True)
    return reports[:max(1, int(limit))]


def status() -> Dict[str, Any]:
    last = _latest_report()
    return {
        "module": "eval_loop.py",
        "last_report": last.get("genere_le") if last else None,
        "last_models": (last or {}).get("models") or (last or {}).get("modeles") or [],
        "history_count": len(history(limit=100)),
        "interval_h_default": 24.0,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2))
