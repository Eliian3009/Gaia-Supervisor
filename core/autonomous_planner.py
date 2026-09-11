"""core/autonomous_planner.py — V155 : planification autonome.

Décompose un OBJECTIF en sous-tâches exécutables et les planifie via
l'ordonnanceur prédictif (V152) dans les créneaux creux — le tout sans
intervention humaine, mais TOUJOURS dans un cadre Trust=0 (tâches =
callables enregistrés, aucune exécution de code arbitraire).

  - plan_goal(goal, tasks)      : décompose + planifie (V152)
  - progress()                  : avancement (done/total, prochaine échéance)
  - cancel(goal_id)             : annule un plan (tâches retirées)
  - list_plans()                : plans actifs / terminés

Persistance : <GAIA_BASE>/state/autonomous_plans.json. Un plan est borné
(max _MAX_TASKS tâches) et chaque tâche a un callable OPTIONNEL fourni à
l'exécution (jamais sérialisé — l'ID est stocké, la fn est injectée via
run_pending comme pour V152).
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
_MAX_TASKS = 20
_MAX_PLANS = 10


def _state_path() -> Path:
    # NORME §1 : GAIA_BASE env d'abord, puis détection auto — jamais gc.cfg("base")
    env = os.environ.get("GAIA_BASE")
    if env:
        return Path(env) / "state" / "autonomous_plans.json"
    if gc is not None and getattr(gc, "GAIA_BASE", None):
        return Path(str(gc.GAIA_BASE)) / "state" / "autonomous_plans.json"
    return Path.cwd() / "state" / "autonomous_plans.json"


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
    return {"plans": []}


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


def plan_goal(goal: str, tasks: List[Dict[str, Any]],
              min_idle_h: int = 1) -> Dict[str, Any]:
    """Planifie un objectif : tâches étalées sur les créneaux creux (V152).

    tasks = [{"id", "label", "estime_min"}] — les callables sont injectés à
    l'exécution (Trust=0). Retourne {ok, goal_id, plan}.
    """
    goal = (goal or "").strip()
    if not goal:
        return {"ok": False, "error": "objectif vide"}
    tasks = tasks or []
    if not tasks:
        return {"ok": False, "error": "aucune tâche"}
    if len(tasks) > _MAX_TASKS:
        return {"ok": False, "error": f"trop de tâches (max {_MAX_TASKS})"}
    from core import predictive_scheduler as ps
    heavy = [{"id": t["id"], "estime_min": t.get("estime_min", 1)}
             for t in tasks]
    sched = ps.plan(heavy, min_idle_h=min_idle_h)
    if not sched.get("ok"):
        return sched
    with _lock:
        data = _load()
        plans = data.setdefault("plans", [])
        if len(plans) >= _MAX_PLANS:
            return {"ok": False, "error": f"trop de plans (max {_MAX_PLANS})"}
        goal_id = f"g{int(time.time())}"
        plan_entries = []
        for task, slot in zip(tasks, sched["plan"]):
            plan_entries.append({
                "task_id": task["id"],
                "label": task.get("label", task["id"]),
                "due_ts": slot["due_ts"],
                "done": False,
                "result": None,
            })
        plans.append({"goal_id": goal_id, "goal": goal, "created": time.time(),
                      "tasks": plan_entries, "status": "planifie"})
        _save(data)
        return {"ok": True, "goal_id": goal_id, "plan": plan_entries,
                "count": len(plan_entries)}


def _all_due_tasks() -> List[tuple]:
    """(goal_id, task) pour toutes les tâches arrivées à échéance."""
    out = []
    with _lock:
        data = _load()
        now = time.time()
        for plan in data.get("plans", []):
            for t in plan.get("tasks", []):
                if not t.get("done") and t.get("due_ts", 0) <= now:
                    out.append((plan["goal_id"], t))
    return out


def run_pending(fns: Optional[Dict[str, Callable]] = None) -> Dict[str, Any]:
    """Exécute les tâches à échéance (callables injectés par task_id)."""
    fns = fns or {}
    due = _all_due_tasks()
    executed = []
    for goal_id, task in due:
        tid = task["task_id"]
        fn = fns.get(tid)
        if fn is None:
            task["done"] = True
            task["result"] = {"ok": False, "error": "callable non fourni"}
        else:
            try:
                res = fn()
                task["result"] = res if res is not None else {"ok": True, "note": "no return"}
            except Exception as exc:
                task["result"] = {"ok": False, "error": str(exc)[:120]}
            task["done"] = True
        task["ran_at"] = time.time()
        executed.append({"goal_id": goal_id, "task_id": tid,
                         "result": task["result"]})
    if executed:
        with _lock:
            data = _load()
            # applique les mutations (done/result) sur le state relu
            for plan in data.get("plans", []):
                for t in plan.get("tasks", []):
                    if not t.get("done"):
                        for e in executed:
                            if e["goal_id"] == plan["goal_id"] and \
                               e["task_id"] == t["task_id"]:
                                t["done"] = True
                                t["result"] = e["result"]
                                t["ran_at"] = time.time()
                                break
                if all(t.get("done") for t in plan.get("tasks", [])):
                    plan["status"] = "termine"
            _save(data)
    return {"ok": True, "executed": len(executed), "results": executed}


def progress(goal_id: Optional[str] = None) -> Dict[str, Any]:
    """Avancement : {total, done, pct, next_due} par plan (ou global)."""
    with _lock:
        data = _load()
        plans = data.get("plans", [])
        if goal_id:
            plans = [p for p in plans if p["goal_id"] == goal_id]
    out = []
    now = time.time()
    for p in plans:
        tasks = p.get("tasks", [])
        done = sum(1 for t in tasks if t.get("done"))
        next_due = min((t.get("due_ts") for t in tasks if not t.get("done")),
                       default=None)
        out.append({"goal_id": p["goal_id"], "goal": p.get("goal"),
                    "status": p.get("status"), "total": len(tasks),
                    "done": done,
                    "pct": round(100 * done / len(tasks), 1) if tasks else 100.0,
                    "next_due_in_h": round((next_due - now) / 3600.0, 2)
                    if next_due else None})
    return {"ok": True, "plans": out, "count": len(out)}


def cancel(goal_id: str) -> Dict[str, Any]:
    with _lock:
        data = _load()
        before = len(data.get("plans", []))
        data["plans"] = [p for p in data.get("plans", [])
                         if p["goal_id"] != goal_id]
        if len(data["plans"]) == before:
            return {"ok": False, "error": f"plan inconnu: {goal_id}"}
        _save(data)
        return {"ok": True, "cancelled": goal_id}


def stats() -> Dict[str, Any]:
    with _lock:
        data = _load()
    active = [p for p in data.get("plans", [])
              if p.get("status") != "termine"]
    return {"module": "autonomous_planner.py", "plans": len(data.get("plans", [])),
            "actifs": len(active), "max_tasks": _MAX_TASKS}


if __name__ == "__main__":
    import json
    print(json.dumps(stats(), indent=2, ensure_ascii=False))
