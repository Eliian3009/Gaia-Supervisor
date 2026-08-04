#!/usr/bin/env python3
"""Petit benchmark offline Gaia-OS / Opal (sans serveur web, sans caméra).

Usage:
  PYTHONPATH=. GAIA_BASE=. GAIA_SIM=1 QT_QPA_PLATFORM=offscreen \\
    python3 scripts/bench_opal_micro.py
"""
from __future__ import annotations

import os
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(ROOT / "modules"))
os.environ.setdefault("GAIA_BASE", str(ROOT))
os.environ.setdefault("GAIA_SIM", "1")
os.environ.setdefault("GAIA_AUTOPILOT", "1")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("GAIA_CRG_BACKEND", "sim")
os.environ.setdefault("GAIA_OPENSHIP_BACKEND", "sim")
os.environ.setdefault("GAIA_RUVIEW_BACKEND", "sim")
os.environ.setdefault("GAIA_WORLDMONITOR_BACKEND", "sim")
os.environ.setdefault("GAIA_ORCA_BACKEND", "sim")


def _ms(t0: float) -> float:
    return (time.perf_counter() - t0) * 1000.0


def _repeat(fn, n: int = 5) -> list[float]:
    samples = []
    for _ in range(n):
        t0 = time.perf_counter()
        fn()
        samples.append(_ms(t0))
    return samples


def _fmt(samples: list[float]) -> str:
    return (
        f"med={statistics.median(samples):.1f} ms  "
        f"mean={statistics.mean(samples):.1f} ms  "
        f"min={min(samples):.1f}  max={max(samples):.1f}"
    )


def main() -> int:
    rows: list[tuple[str, list[float], str]] = []

    # --- cold imports ---
    t0 = time.perf_counter()
    from core.integrations_registry import status as integ_status, list_integrations
    from core import autopilot as ap
    from core.skills import list_skills
    from apps.registry import list_apps, build_panel
    from kernel.tool import get_tool_registry, reset_tool_registry
    from modules.agent_loop import GaiaAgentLoop, get_agent_loop
    from modules import openship_deploy, orca_orchestrator, ruview_bridge
    from modules import code_review_graph_bridge, worldmonitor_feed, omniroute_local
    rows.append(("cold_imports_core", [_ms(t0)], "once"))

    # --- integrations / skills / apps ---
    samples = _repeat(lambda: integ_status(), 20)
    rows.append(("integrations.status x20", samples, f"count={integ_status().get('count')}"))

    samples = _repeat(lambda: list_skills(), 10)
    sk = list_skills()
    rows.append(("skills.list x10", samples, f"skills={sk.get('count')}"))

    samples = _repeat(lambda: list_apps(), 50)
    apps = list_apps()
    rows.append(("apps.list_apps x50", samples, f"apps={len(apps)}"))

    # --- ToolRegistry scan ---
    def _scan():
        reset_tool_registry()
        return get_tool_registry().count()

    samples = _repeat(_scan, 3)
    n_tools = get_tool_registry().count()
    rows.append(("ToolRegistry.scan_all x3", samples, f"tools={n_tools}"))

    # --- bridges SIM ---
    samples = _repeat(lambda: ruview_bridge.presence_sim("salon"), 20)
    rows.append(("ruview.presence_sim x20", samples, "SIM"))

    samples = _repeat(lambda: worldmonitor_feed.brief("tech"), 20)
    rows.append(("worldmonitor.brief x20", samples, "SIM"))

    samples = _repeat(lambda: code_review_graph_bridge.build_or_update(), 5)
    rows.append(("crg.build_or_update x5", samples, "SIM inventory"))

    samples = _repeat(lambda: omniroute_local.route("bench hello"), 5)
    rows.append(("omniroute.route x5", samples, "Ollama-or-SIM"))

    samples = _repeat(lambda: openship_deploy.openship_list(), 20)
    rows.append(("openship.list x20", samples, "SIM"))

    # --- Autopilot allow + tick ---
    ap.kill_switch(False)
    ap.disable()

    def _trust_cycle():
        ap.enable(5)
        tok = ap.enter_agent_loop_context()
        ok = ap.allow_mutation("openship_deploy")
        ap.reset_caller_context(tok)
        ap.disable()
        return ok

    samples = _repeat(_trust_cycle, 30)
    rows.append(("autopilot.enable+allow+reset x30", samples, "contextvars"))

    ap.enable(5)
    ap.enqueue_goal("bench integrations_status", priority=9)
    loop = get_agent_loop("head")

    def _tick():
        ap.enqueue_goal("bench tick", priority=9)
        return loop.tick()

    samples = _repeat(_tick, 5)
    rows.append(("agent_loop.tick x5", samples, "sim_success path"))
    ap.disable()

    # --- UI: construct all AppSpec panels (optional PyQt6) ---
    try:
        from PyQt6.QtWidgets import QApplication

        t0 = time.perf_counter()
        qapp = QApplication.instance() or QApplication([])
        rows.append(("QApplication", [_ms(t0)], "offscreen"))

        def _build_all():
            panels = []
            for spec in list_apps():
                panels.append(build_panel(spec.app_id))
            for p in panels:
                p.deleteLater()
            return len(panels)

        samples = _repeat(_build_all, 3)
        rows.append(("build_all_panels x3", samples, f"n={len(apps)}"))

        t0 = time.perf_counter()
        from gaia_opal import GaiaOpalWindow

        win = GaiaOpalWindow(qapp)
        dt_win = _ms(t0)
        n_panels = win.panels.count()
        win.close()
        rows.append(("GaiaOpalWindow ctor", [dt_win], f"panels={n_panels}"))
    except ImportError:
        rows.append(("QApplication", [0.0], "SKIP PyQt6 absent"))
        rows.append(("build_all_panels x3", [0.0], "SKIP PyQt6 absent"))
        rows.append(("GaiaOpalWindow ctor", [0.0], "SKIP PyQt6 absent"))

    # --- print ---
    print("=== Gaia-Opal micro-benchmark (offline / SIM) ===")
    print(f"base={ROOT}  python={sys.version.split()[0]}")
    print()
    width = max(len(name) for name, _, _ in rows)
    for name, samples, note in rows:
        print(f"{name:<{width}}  {_fmt(samples)}  [{note}]")

    # rough budget checks (soft)
    budgets = {
        "integrations.status x20": 50,
        "apps.list_apps x50": 20,
        "autopilot.enable+allow+reset x30": 30,
        "build_all_panels x3": 5000,
        "GaiaOpalWindow ctor": 8000,
    }
    fails = []
    for name, samples, note in rows:
        if "SKIP" in str(note):
            continue
        if name in budgets and statistics.median(samples) > budgets[name]:
            fails.append(f"{name} med={statistics.median(samples):.0f}>{budgets[name]}")

    print()
    if fails:
        print("BUDGET WARN:", "; ".join(fails))
        return 1
    print("BUDGET OK (soft thresholds)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
