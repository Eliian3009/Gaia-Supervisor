"""tests/test_v152_predictive_scheduler.py — V152 : ordonnanceur prédictif.

Valide core/predictive_scheduler.py (bac à sable GAIA_BASE temp, isolé) :
  1. observe() alimente le profil d'activité (persiste).
  2. plan() assigne une tâche lourde à un créneau creux (due dans le futur).
  3. run_due() exécute la tâche à échéance (callable injecté) — jamais avant.
  4. Une tâche sans callable fourni est marquée done (pas de boucle infinie).
  5. idle_windows() retourne des créneaux contigus >= min_idle_h.
"""
from __future__ import annotations

import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _sandbox():
    base = Path(tempfile.mkdtemp(prefix="hv_predsched_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def test_observe_profil_persiste():
    base = _sandbox()
    try:
        from core import predictive_scheduler as ps
        r = ps.observe(9)
        assert r["ok"] is True and r["hour"] == 9
        prof = ps.activity_profile()
        assert 9 in prof and prof[9] > 0
        assert ps.stats()["observations"] == 1
    finally:
        _cleanup(base)


def test_plan_creneau_creux():
    base = _sandbox()
    try:
        from core import predictive_scheduler as ps
        # aucun profil -> créneaux par défaut (nuit), plan possible
        r = ps.plan([{"id": "backup", "fn": lambda: {"ok": True}, "estime_min": 2}])
        assert r.get("ok") is True, r
        assert len(r["plan"]) == 1
        # la tâche est planifiée sans délai négatif (tolerance epsilon nuit)
        assert r["plan"][0]["due_ts"] >= time.time() - 1.0, r
        # et dans un créneau identifié comme creux (start_in_h >= 0)
        assert r["plan"][0]["start_in_h"] >= 0
    finally:
        _cleanup(base)


def test_run_due_execute_a_echance():
    base = _sandbox()
    try:
        from core import predictive_scheduler as ps
        import json
        calls = []
        # plan avec échéance FUTURE explicite (start_in_h=2 -> due dans 2 h)
        r = ps.plan([{"id": "job1", "fn": None, "estime_min": 1}], min_idle_h=2)
        assert r.get("ok") is True, r
        # force l'échéance dans le futur (2 h) pour tester "pas avant"
        data = json.loads(ps._state_path().read_text(encoding="utf-8"))
        for e in data["plan"]:
            e["due_ts"] = time.time() + 7200
        ps._state_path().write_text(json.dumps(data), encoding="utf-8")
        r0 = ps.run_due(now=time.time())
        assert r0["executed"] == 0, r0
        assert r0["pending"] == 1
        # force l'échéance dans le passé puis exécute
        data = json.loads(ps._state_path().read_text(encoding="utf-8"))
        for e in data["plan"]:
            e["due_ts"] = time.time() - 1
        ps._state_path().write_text(json.dumps(data), encoding="utf-8")
        def fn():
            calls.append("job1")
            return {"ok": True}
        r = ps.run_due(now=time.time(), fns={"job1": fn})
        assert r["executed"] == 1, r
        assert calls == ["job1"]
        # tâche consommée : plus rien en attente
        assert ps.stats()["plan_pending"] == 0
    finally:
        _cleanup(base)


def test_run_due_sans_callable_pas_de_boucle():
    base = _sandbox()
    try:
        from core import predictive_scheduler as ps
        import json
        ps.plan([{"id": "orphan", "fn": None, "estime_min": 1}], min_idle_h=2)
        data = json.loads(ps._state_path().read_text(encoding="utf-8"))
        for e in data["plan"]:
            e["due_ts"] = time.time() - 1
        ps._state_path().write_text(json.dumps(data), encoding="utf-8")
        r = ps.run_due(now=time.time())  # pas de fns fourni
        assert r["executed"] == 1
        assert r["results"][0]["result"]["ok"] is False  # callable manquant
        assert ps.stats()["plan_pending"] == 0  # consommée, pas de boucle
    finally:
        _cleanup(base)


def test_idle_windows():
    base = _sandbox()
    try:
        from core import predictive_scheduler as ps
        # profil vide -> fenêtres par défaut (nuit) : au moins une >= 4h
        windows = ps.idle_windows(min_idle_h=4)
        assert windows, "aucun créneau creux"
        assert all(w["duration_h"] >= 4 for w in windows)
        assert all(w["start_in_h"] >= 0 for w in windows)
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_observe_profil_persiste()
    test_plan_creneau_creux()
    test_run_due_execute_a_echance()
    test_run_due_sans_callable_pas_de_boucle()
    test_idle_windows()
    print("OK — test_v152_predictive_scheduler standalone passed")
