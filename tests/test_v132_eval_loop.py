"""tests/test_v132_eval_loop.py — V132 évaluation continue (mécanique).

Volume 4 du plan long terme. Valide la MÉCANIQUE de core.eval_loop.py :
maybe_run() skippe si le dernier rapport est récent (cache), force=True lance,
history() trie du plus récent au plus ancien, status() expose le dernier
rapport. Le benchmark RÉEL (eval_models, 30 questions × modèle) est un outil
périodique trop lent pour un test unitaire — on stub run_benchmark et on
isole le bench dir (tempfile). Aucun chemin en dur, aucun réseau.

Usage :
    python tests/test_v132_eval_loop.py
    python -m pytest tests/test_v132_eval_loop.py
"""
from __future__ import annotations

import json
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
for p in (str(ROOT / "core"), str(ROOT / "modules")):
    if p not in sys.path:
        sys.path.insert(0, p)

import core.eval_loop as el


def _isolated_bench():
    d = Path(tempfile.mkdtemp(prefix="hv_bench_"))
    el._bench_dir = lambda: str(d)
    return d


def _write_report(d, name, age_h):
    r = {
        "genere_le": (datetime.now(timezone.utc) - timedelta(hours=age_h)).isoformat(),
        "models": ["qwen2.5:3b"], "score_moyen_global": 0.7,
    }
    (d / name).write_text(json.dumps(r), encoding="utf-8")


def test_maybe_run_skips_fresh_cache():
    d = _isolated_bench()
    _write_report(d, "bench_recent.json", age_h=1)
    r = el.maybe_run(interval_h=24.0, force=False)
    assert r["ok"] is True
    assert r["ran"] is False
    assert "skipped_reason" in r
    import shutil; shutil.rmtree(d, ignore_errors=True)


def test_force_runs():
    d = _isolated_bench()
    el.run_benchmark = lambda models=None, questions=None: {
        "genere_le": datetime.now(timezone.utc).isoformat(),
        "models": models or [], "score_moyen_global": 0.5,
    }
    r = el.maybe_run(interval_h=0, force=True)
    assert r["ok"] is True
    assert r["ran"] is True
    import shutil; shutil.rmtree(d, ignore_errors=True)


def test_history_newest_first():
    d = _isolated_bench()
    _write_report(d, "bench_old.json", age_h=48)
    _write_report(d, "bench_new.json", age_h=1)
    h = el.history(limit=5)
    assert len(h) == 2
    assert h[0]["_file"] == "bench_new.json"  # plus récent en premier
    import shutil; shutil.rmtree(d, ignore_errors=True)


def test_status_exposes_last_report():
    d = _isolated_bench()
    _write_report(d, "bench_one.json", age_h=1)
    st = el.status()
    assert st["module"] == "eval_loop.py"
    assert st["last_report"] is not None
    assert st["history_count"] >= 1
    import shutil; shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    test_maybe_run_skips_fresh_cache()
    test_force_runs()
    test_history_newest_first()
    test_status_exposes_last_report()
    print("OK — test_v132_eval_loop standalone passed")
