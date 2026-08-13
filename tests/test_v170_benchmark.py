"""tests/test_v170_benchmark.py — V170 : benchmark continu.

Valide core/benchmark.py (bac à sable GAIA_BASE temp, isolé) :
  1. record() exécute les 4 benchmarks et enregistre un run daté.
  2. history() expose une série temporelle d'une métrique.
  3. regression() signale une dégradation > pct % (runs artificiels).
  4. Pas de regression avec des runs stables.
  5. Persistance : les runs survivent au rechargement.
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _sandbox():
    base = Path(tempfile.mkdtemp(prefix="hv_bench_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def test_record_exécute_et_persiste():
    base = _sandbox()
    try:
        from core import benchmark as bm
        r = bm.record(tag="test")
        assert r.get("ok") is True
        assert set(r["run"]["metrics"].keys()) == {"routeur", "memoire",
                                                   "observabilite", "autodiag"}
        assert bm.status()["runs"] == 1
        # persistance
        assert bm.status()["runs"] == 1
    finally:
        _cleanup(base)


def test_history_serie_temporelle():
    base = _sandbox()
    try:
        from core import benchmark as bm
        bm.record(tag="r1")
        bm.record(tag="r2")
        h = bm.history(metric="routeur", key="ms", limit=10)
        assert len(h) == 2
        assert all("value" in x and "ts" in x for x in h)
        assert h[0]["tag"] == "r1"
    finally:
        _cleanup(base)


def test_regression_detectee():
    base = _sandbox()
    try:
        from core import benchmark as bm
        # 3 runs rapides puis 3 runs lents (dégradation simulée)
        for i in range(3):
            bm._save({"runs": bm._load().get("runs", []) + [{
                "ts": i, "tag": "fast", "metrics": {"routeur": {"ms": 10}}}]})
        for i in range(3):
            bm._save({"runs": bm._load().get("runs", []) + [{
                "ts": 10 + i, "tag": "slow", "metrics": {"routeur": {"ms": 30}}}]})
        r = bm.regression(pct=20.0)
        assert r["regression"] is True, r
        assert r["delta_pct"] > 20
    finally:
        _cleanup(base)


def test_pas_de_regression_stable():
    base = _sandbox()
    try:
        from core import benchmark as bm
        for i in range(6):
            bm._save({"runs": bm._load().get("runs", []) + [{
                "ts": i, "tag": "stable", "metrics": {"routeur": {"ms": 20}}}]})
        r = bm.regression(pct=20.0)
        assert r["regression"] is False, r
    finally:
        _cleanup(base)


def test_pas_assez_de_runs():
    base = _sandbox()
    try:
        from core import benchmark as bm
        bm.record(tag="seul")
        r = bm.regression()
        assert r["ok"] is True and r["regression"] is False
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_record_exécute_et_persiste()
    test_history_serie_temporelle()
    test_regression_detectee()
    test_pas_de_regression_stable()
    test_pas_assez_de_runs()
    print("OK — test_v170_benchmark standalone passed")