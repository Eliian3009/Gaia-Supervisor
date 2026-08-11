"""tests/test_v183_perf.py — V183 : performances.

Valide core/perf_profiler.py (déterministe, zéro réseau) :
  1. profile() mesure moyenne/min/max (ms) sur n appels.
  2. cache() accélère les appels répétés (2e appel < 1er) + cache_clear.
  3. memoize() mémoïse sur args identiques.
  4. hotspot() retourne un top (cProfile) sans erreur.
  5. report() conserve l'historique des profils.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_profile_mesure():
    from core import perf_profiler as pp
    calls = {"n": 0}

    def work():
        calls["n"] += 1
        time.sleep(0.001)

    r = pp.profile(work, n=5)
    assert r["ok"] is True
    assert r["calls"] == 5
    assert r["avg_ms"] > 0
    assert r["min_ms"] <= r["max_ms"]


def test_cache_accelere():
    from core import perf_profiler as pp
    costly = {"n": 0}

    @pp.cache(maxsize=4)
    def compute(x):
        costly["n"] += 1
        time.sleep(0.002)
        return x * 2

    t0 = time.perf_counter()
    compute(21)
    t_first = time.perf_counter() - t0
    t1 = time.perf_counter()
    compute(21)  # hit cache
    t_second = time.perf_counter() - t1
    assert t_second < t_first  # cache plus rapide
    assert costly["n"] == 1  # fonction appelée une seule fois
    compute.cache_clear()
    compute(21)  # recalcul
    assert costly["n"] == 2


def test_memoize():
    from core import perf_profiler as pp
    seen = []

    @pp.memoize
    def f(x):
        seen.append(x)
        return x + 1

    assert f(1) == 2
    assert f(1) == 2  # memoized
    assert seen == [1]  # pas de 2e appel


def test_hotspot():
    from core import perf_profiler as pp

    def work():
        sum(range(100))

    r = pp.hotspot(work, n=10)
    assert r["ok"] is True
    assert "top" in r


def test_report():
    from core import perf_profiler as pp

    def work():
        return 1

    pp.profile(work, n=2)
    rep = pp.report()
    assert rep["count"] >= 1


if __name__ == "__main__":
    test_profile_mesure()
    test_cache_accelere()
    test_memoize()
    test_hotspot()
    test_report()
    print("OK — test_v183_perf standalone passed")