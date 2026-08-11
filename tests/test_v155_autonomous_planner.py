"""tests/test_v155_autonomous_planner.py — V155 : planification autonome.

Valide core/autonomous_planner.py (bac à sable GAIA_BASE temp, isolé) :
  1. plan_goal() décompose + planifie via le scheduler prédictif (V152).
  2. run_pending() exécute les tâches à échéance (callables injectés).
  3. Une tâche sans callable est marquée done (pas de blocage).
  4. progress() reflète l'avancement (pct, next_due).
  5. cancel() annule proprement ; objectif vide / trop de tâches refusé.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _sandbox():
    base = Path(tempfile.mkdtemp(prefix="hv_plan_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def test_plan_goal():
    base = _sandbox()
    try:
        from core import autonomous_planner as ap
        r = ap.plan_goal("nettoyage hebdo", [
            {"id": "t1", "label": "backup", "estime_min": 2},
            {"id": "t2", "label": "consolider mémoire", "estime_min": 1},
        ], min_idle_h=2)
        assert r.get("ok") is True, r
        assert r["goal_id"].startswith("g")
        assert r["count"] == 2
        assert ap.stats()["plans"] == 1
    finally:
        _cleanup(base)


def test_run_pending_execute():
    base = _sandbox()
    try:
        from core import autonomous_planner as ap
        ap.plan_goal("tâches", [{"id": "a", "label": "A", "estime_min": 1}],
                     min_idle_h=2)
        # force l'échéance dans le passé
        data = json.loads(ap._state_path().read_text(encoding="utf-8"))
        for p in data["plans"]:
            for t in p["tasks"]:
                t["due_ts"] = time.time() - 1
        ap._state_path().write_text(json.dumps(data), encoding="utf-8")
        calls = []
        r = ap.run_pending(fns={"a": lambda: calls.append("A") or {"ok": True}})
        assert r["executed"] == 1, r
        assert calls == ["A"]
        pr = ap.progress()
        assert pr["plans"][0]["done"] == 1
        assert pr["plans"][0]["pct"] == 100.0
    finally:
        _cleanup(base)


def test_run_pending_sans_callable():
    base = _sandbox()
    try:
        from core import autonomous_planner as ap
        ap.plan_goal("orphelin", [{"id": "x", "label": "X", "estime_min": 1}],
                     min_idle_h=2)
        data = json.loads(ap._state_path().read_text(encoding="utf-8"))
        for p in data["plans"]:
            for t in p["tasks"]:
                t["due_ts"] = time.time() - 1
        ap._state_path().write_text(json.dumps(data), encoding="utf-8")
        r = ap.run_pending()  # aucun callable
        assert r["executed"] == 1
        assert r["results"][0]["result"]["ok"] is False
    finally:
        _cleanup(base)


def test_progress_pas_avant_echance():
    base = _sandbox()
    try:
        from core import autonomous_planner as ap
        ap.plan_goal("futur", [{"id": "f", "label": "F", "estime_min": 1}],
                     min_idle_h=4)
        pr = ap.progress()
        assert pr["count"] == 1
        p = pr["plans"][0]
        assert p["done"] == 0 and p["pct"] == 0.0
        assert p["next_due_in_h"] is not None and p["next_due_in_h"] >= 0
    finally:
        _cleanup(base)


def test_cancel_et_validation():
    base = _sandbox()
    try:
        from core import autonomous_planner as ap
        r = ap.plan_goal("", [{"id": "z", "label": "Z"}])
        assert r.get("ok") is False  # objectif vide
        r2 = ap.plan_goal("trop", [{"id": f"t{i}", "label": str(i)}
                                   for i in range(25)])
        assert r2.get("ok") is False  # trop de tâches
        r3 = ap.plan_goal("annulable", [{"id": "c", "label": "C"}], min_idle_h=2)
        assert r3.get("ok") is True
        c = ap.cancel(r3["goal_id"])
        assert c.get("ok") is True
        assert ap.stats()["plans"] == 0
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_plan_goal()
    test_run_pending_execute()
    test_run_pending_sans_callable()
    test_progress_pas_avant_echance()
    test_cancel_et_validation()
    print("OK — test_v155_autonomous_planner standalone passed")
