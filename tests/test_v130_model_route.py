"""tests/test_v130_model_route.py — V130 routage d'intents par modèle léger.

Volume 4 du plan long terme. Valide core/model_distill.select_route() : les
tâches simples routent vers edge (q4_K_M), les lourdes vers puissant (q8_0),
device explicite prioritaire, et la rétro-compat V93 (recommend/quant_estimate)
reste intacte. 100% offline (tables locales, pas de réseau).

Usage :
    python tests/test_v130_model_route.py
    python -m pytest tests/test_v130_model_route.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
for p in (str(ROOT / "core"), str(ROOT / "modules")):
    if p not in sys.path:
        sys.path.insert(0, p)

import core.model_distill as md


def test_light_task_routes_to_edge():
    r = md.select_route("wake")
    assert r["device"] == "edge"
    assert r["quant"] == "q4_K_M"
    assert r["light_routable"] is True
    assert r["model"] == "qwen2.5:0.5b"


def test_heavy_task_routes_to_puissant():
    r = md.select_route("code")
    assert r["device"] == "puissant"
    assert r["quant"] == "q8_0"
    assert r["light_routable"] is False


def test_explicit_device_wins():
    r = md.select_route("code", device="edge")
    assert r["device"] == "edge"


def test_light_route_tasks():
    lt = md.light_route_tasks()
    assert "wake" in lt and "triage" in lt


def test_v93_retrocompat():
    rec = md.recommend("mini_pc")
    assert rec["recommended"] == "qwen2.5:3b"
    qe = md.quant_estimate(30, "q4_K_M")
    assert qe["ok"] and qe["estimated_gb"] == 13.5


if __name__ == "__main__":
    test_light_task_routes_to_edge()
    test_heavy_task_routes_to_puissant()
    test_explicit_device_wins()
    test_light_route_tasks()
    test_v93_retrocompat()
    print("OK — test_v130_model_route standalone passed")
