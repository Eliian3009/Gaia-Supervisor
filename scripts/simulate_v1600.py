#!/usr/bin/env python3
"""Simulation V1600 — valide la chaîne Frigate sans réseau réel.

Usage:
    GAIA_FRIGATE_BACKEND=sim python scripts/simulate_v1600.py
    python scripts/simulate_v1600.py --json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.environ.setdefault("GAIA_FRIGATE_BACKEND", "sim")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def _check(label: str, ok: bool, detail: str = "") -> dict:
    return {"label": label, "ok": ok, "detail": detail}


def sim_config() -> list[dict]:
    from ui.frigate_config import event_box, frigate_base_url, frigate_camera

    results = []
    os.environ["GAIA_FRIGATE_URL"] = "http://sim.local:5000"
    os.environ["GAIA_FRIGATE_CAM"] = "usb_sim"
    results.append(
        _check(
            "frigate_config.url",
            frigate_base_url() == "http://sim.local:5000",
            frigate_base_url(),
        )
    )
    results.append(
        _check("frigate_config.camera", frigate_camera() == "usb_sim", frigate_camera())
    )
    # alias legacy FRIDGE
    del os.environ["GAIA_FRIGATE_URL"]
    os.environ["GAIA_FRIDGE_URL"] = "http://legacy:5000"
    results.append(
        _check(
            "frigate_config.legacy_alias",
            frigate_base_url() == "http://legacy:5000",
            frigate_base_url(),
        )
    )
    bx = event_box({"box": {"x": 0.1, "y": 0.2, "w": 0.3, "h": 0.4}})
    results.append(
        _check("frigate_config.event_box", bx == (0.1, 0.2, 0.3, 0.4), str(bx))
    )
    return results


def sim_kernel_bridge() -> list[dict]:
    from kernel.eventbus import get_bus, reset_bus
    from kernel.frigate_bridge import FrigateBridge

    reset_bus()
    bus = get_bus()
    captured: list[dict] = []

    def _on_new(event: str, data: dict) -> None:
        captured.append({"event": event, "data": data})

    bus.subscribe("frigate.event.new", _on_new)
    bridge = FrigateBridge(camera="usb_sim")
    health = bridge.get_health()
    events = bridge.get_recent_events(after=0, limit=5)

    results = [
        _check("kernel_bridge.health_sim", health.available and health.detection_fps > 0),
        _check("kernel_bridge.events_sim", len(events) >= 1),
        _check(
            "kernel_bridge.bbox_present",
            all(isinstance(e.box, dict) and "w" in e.box for e in events),
        ),
    ]

    bridge._tick()
    results.append(
        _check(
            "kernel_bridge.eventbus_emit",
            any(c["event"] == "frigate.event.new" for c in captured),
            f"captured={len(captured)}",
        )
    )
    emitted = next(c for c in captured if c["event"] == "frigate.event.new")
    results.append(
        _check(
            "kernel_bridge.eventbus_bbox",
            isinstance(emitted["data"].get("box"), dict),
            str(emitted["data"].get("box")),
        )
    )
    reset_bus()
    return results


def sim_modules_bridge() -> list[dict]:
    class _FakeGC:
        @classmethod
        def cfg(cls, k, d=None):
            return "" if k == "frigate_url" else d

    sys.modules["gaia_common"] = _FakeGC
    import modules.frigate_bridge as fb

    ev = fb.get_events(limit=3)
    return [
        _check("modules_bridge.sim_events", ev["ok"] and ev["source"] == "sim"),
        _check(
            "modules_bridge.format",
            all({"camera", "label", "score", "box"} <= set(e) for e in ev["events"]),
        ),
    ]


def sim_dashboard_eventbus() -> list[dict]:
    try:
        from PyQt6.QtWidgets import QApplication
    except ImportError:
        return [_check("dashboard.qt", False, "PyQt6 absent — skip GUI")]

    from PyQt6.QtWidgets import QApplication

    from kernel.eventbus import get_bus, reset_bus
    from ui.frigate_dashboard import FrigateDashboardWidget

    reset_bus()
    app = QApplication.instance() or QApplication([])
    widget = FrigateDashboardWidget(
        camera="usb_sim",
        use_poller=False,
        use_eventbus=True,
    )
    app.processEvents()

    bus = get_bus()
    bus.emit(
        "frigate.event.new",
        {
            "event_id": "sim_evt_1",
            "camera": "usb_sim",
            "label": "person",
            "score": 0.92,
            "started_at": time.time(),
            "box": {"x": 0.15, "y": 0.25, "w": 0.2, "h": 0.35},
        },
    )
    app.processEvents()

    badge_text = widget._badge.text()
    events_count = len(widget._heatmap._events)
    widget.close()
    reset_bus()

    return [
        _check("dashboard.widget_create", True),
        _check("dashboard.eventbus_badge", "person" in badge_text, badge_text),
        _check("dashboard.eventbus_heatmap", events_count >= 1, str(events_count)),
    ]


def sim_vision_panel() -> list[dict]:
    try:
        from PyQt6.QtWidgets import QApplication
    except ImportError:
        return [_check("vision_panel.qt", False, "PyQt6 absent — skip")]

    from PyQt6.QtWidgets import QApplication

    from apps.vision.panel import VisionPanel

    app = QApplication.instance() or QApplication([])
    panel = VisionPanel()
    app.processEvents()
    has_dash = hasattr(panel, "_frigate_dash")
    panel.close()
    return [_check("vision_panel.integrated", has_dash, f"has_dash={has_dash}")]


def run_all() -> dict:
    sections = {
        "config": sim_config(),
        "kernel_bridge": sim_kernel_bridge(),
        "modules_bridge": sim_modules_bridge(),
        "dashboard": sim_dashboard_eventbus(),
        "vision_panel": sim_vision_panel(),
    }
    all_results = [r for sec in sections.values() for r in sec]
    passed = sum(1 for r in all_results if r["ok"])
    failed = [r for r in all_results if not r["ok"]]
    return {
        "ok": len(failed) == 0,
        "passed": passed,
        "failed": len(failed),
        "sections": sections,
        "failures": failed,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Simulation V1600 Frigate")
    parser.add_argument("--json", action="store_true", help="Sortie JSON")
    args = parser.parse_args()
    report = run_all()
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print("=== Simulation V1600 ===")
        for name, results in report["sections"].items():
            print(f"\n[{name}]")
            for r in results:
                mark = "PASS" if r["ok"] else "FAIL"
                detail = f" — {r['detail']}" if r.get("detail") else ""
                print(f"  {mark} {r['label']}{detail}")
        print(f"\nTotal: {report['passed']} passed, {report['failed']} failed")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
