"""core/predictive_scheduler.py — V152 : ordonnanceur prédictif.

Planifie les tâches LOURDES (backup, indexation RAG, consolidation mémoire,
LoRA...) dans les CRÉNEAUX CREUX, appris depuis l'activité réelle (mémoire
épisodique V151 + fenêtres observées).

  - observe(hour) / observe_now()   : enregistre un créneau d'activité
  - activity_profile()              : probabilité d'activité par heure (0-23)
  - idle_windows(min_idle_h=1)      : créneaux creux contigus >= min_idle_h
  - plan(heavy_jobs)                : assigne chaque tâche lourde à un créneau
                                     creux (jamais pendant une fenêtre active)
  - run_due(now)                    : exécute les tâches planifiées à échéance

Persistance : <GAIA_BASE>/state/predictive.json {profile: {h: n}, plan: [...]}.
Aucun chemin en dur (GAIA_BASE env prioritaire). Trust=0 : les tâches sont
exécutées via des CALLABLES enregistrés (injection), jamais du code arbitraire.

Exemple :
    ps.observe_now()                       # apprentissage continu
    ps.plan([{"id": "backup", "fn": ma_fonction, "estime_min": 3}])
    ps.run_due(time.time())                # appelé par le kernel
"""
from __future__ import annotations

import os
import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

try:
    from core.state_store import write_json, read_json
except Exception:  # pragma: no cover
    write_json = read_json = None

_lock = threading.RLock()
_PROFILE_DECAY = 0.98  # décroissance des compteurs (l'activité vieillit)

# plages "créneau creux" par défaut si aucun profil : nuit
_DEFAULT_IDLE_HOURS = [0, 1, 2, 3, 4, 5, 6, 22, 23]


def _state_path() -> Path:
    env = os.environ.get("GAIA_BASE")
    if env:
        return Path(env) / "state" / "predictive.json"
    try:
        if gc is not None:
            p = gc.cfg("base", "")
            base = Path(str(p)) if p else Path.cwd()
        else:
            base = Path.cwd()
    except Exception:
        base = Path.cwd()
    return base / "state" / "predictive.json"


def _load() -> Dict[str, Any]:
    if read_json is not None:
        try:
            data = read_json(_state_path(), default=None)
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    if _state_path().is_file():
        import json
        try:
            data = json.loads(_state_path().read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except Exception:
            pass
    return {"profile": {}, "plan": [], "total_obs": 0}


def _save(data: Dict[str, Any]) -> None:
    if write_json is not None:
        try:
            write_json(_state_path(), data)
            return
        except Exception:
            pass
    _state_path().parent.mkdir(parents=True, exist_ok=True)
    import json
    _state_path().write_text(json.dumps(data, indent=2, ensure_ascii=False),
                             encoding="utf-8")


def observe(hour: int) -> Dict[str, Any]:
    """Enregistre une observation d'activité à `hour` (0-23)."""
    hour = int(hour) % 24
    with _lock:
        data = _load()
        profile = data.setdefault("profile", {})
        # décroissance globale (les heures inactives récentes pèsent moins)
        for h in list(profile):
            profile[h] = round(profile[h] * _PROFILE_DECAY, 3)
            if profile[h] < 0.01:
                profile.pop(h, None)
        profile[str(hour)] = profile.get(str(hour), 0.0) + 1.0
        data["total_obs"] = data.get("total_obs", 0) + 1
        _save(data)
        return {"ok": True, "hour": hour}


def observe_now() -> Dict[str, Any]:
    return observe(time.localtime().tm_hour)


def activity_profile() -> Dict[str, float]:
    """Probabilité d'activité par heure : {0..23: 0..1} (normalisée)."""
    with _lock:
        data = _load()
        profile = data.get("profile", {})
    total = sum(profile.values())
    if total <= 0:
        return {}
    return {int(h): round(v / total, 3) for h, v in profile.items()}


def _active_hours(threshold: float = 0.05) -> set:
    prof = activity_profile()
    if not prof:
        return set()
    return {h for h, p in prof.items() if p >= threshold}


def idle_windows(min_idle_h: int = 1, horizon_h: int = 24) -> List[Dict[str, Any]]:
    """Créneaux creux contigus (>= min_idle_h) sur les prochaines `horizon_h`
    heures, déduits du profil d'activité appris."""
    active = _active_hours()
    if not active:
        # pas encore de profil : créneaux par défaut (nuit)
        active = set()
        for h in range(24):
            if h not in _DEFAULT_IDLE_HOURS:
                active.add(h)
    now_h = time.localtime().tm_hour
    windows = []
    run_start = None
    for step in range(horizon_h):
        h = (now_h + step) % 24
        if h not in active:
            if run_start is None:
                run_start = step
        else:
            if run_start is not None and (step - run_start) >= min_idle_h:
                windows.append({"start_in_h": run_start, "duration_h": step - run_start})
            run_start = None
    if run_start is not None and (horizon_h - run_start) >= min_idle_h:
        windows.append({"start_in_h": run_start, "duration_h": horizon_h - run_start})
    return windows


def plan(heavy_jobs: List[Dict[str, Any]], min_idle_h: int = 1) -> Dict[str, Any]:
    """Assigne des tâches lourdes aux créneaux creux (jamais en fenêtre active).

    heavy_jobs = [{"id", "fn" (callable), "estime_min"}]. Retourne {ok, plan}.
    """
    if not heavy_jobs:
        return {"ok": True, "plan": []}
    with _lock:
        data = _load()
    windows = idle_windows(min_idle_h=min_idle_h)
    if not windows:
        return {"ok": False, "error": "aucun créneau creux dispo", "plan": []}
    plan_entries = []
    for job in heavy_jobs:
        jid = job.get("id", f"job{len(plan_entries)}")
        estime = float(job.get("estime_min", 1))
        # premier créneau assez grand
        slot = next((w for w in windows if w["duration_h"] >= estime / 60.0 + 0.1), None)
        if slot is None:
            slot = windows[0]
        due_ts = time.time() + slot["start_in_h"] * 3600
        plan_entries.append({"id": jid, "due_ts": due_ts, "done": False,
                             "start_in_h": slot["start_in_h"]})
    data["plan"] = plan_entries
    _save(data)
    return {"ok": True, "plan": plan_entries,
            "windows": windows, "count": len(plan_entries)}


def run_due(now: Optional[float] = None, fns: Optional[Dict[str, Callable]] = None,
            _now: Optional[float] = None) -> Dict[str, Any]:
    """Exécute les tâches planifiées arrivées à échéance (appelé par le kernel).

    fns = {job_id: callable} — injection des callables (Trust=0, jamais de
    code sérialisé). Une tâche qui échoue est marquée done (pas de boucle
    infinie) avec le résultat d'erreur.
    """
    now = now or _now or time.time()
    fns = fns or {}
    with _lock:
        data = _load()
        plan = data.get("plan", [])
    executed = []
    remaining = []
    for entry in plan:
        if entry.get("done"):
            continue
        if entry.get("due_ts", 0) <= now:
            jid = entry["id"]
            fn = fns.get(jid)
            if fn is None:
                entry["done"] = True
                entry["result"] = {"ok": False, "error": "callable non fourni"}
            else:
                try:
                    entry["result"] = fn() or {"ok": True}
                except Exception as exc:
                    entry["result"] = {"ok": False, "error": str(exc)[:120]}
                entry["done"] = True
            entry["ran_at"] = now
            executed.append(dict(entry))
        else:
            remaining.append(entry)
    if executed:
        done_ids = {e["id"] for e in executed}
        with _lock:
            data = _load()
            data["plan"] = [e for e in data.get("plan", [])
                            if e.get("id") not in done_ids]
            _save(data)
    return {"ok": True, "executed": len(executed), "results": executed,
            "pending": len([e for e in remaining if not e.get("done")])}


def stats() -> Dict[str, Any]:
    with _lock:
        data = _load()
    prof = activity_profile()
    return {"module": "predictive_scheduler.py",
            "observations": data.get("total_obs", 0),
            "heures_actives": sorted(prof.keys()),
            "profile": prof,
            "idle_windows": idle_windows(min_idle_h=1),
            "plan_pending": sum(1 for e in data.get("plan", []) if not e.get("done"))}


if __name__ == "__main__":
    import json
    print(json.dumps(stats(), indent=2, ensure_ascii=False))
