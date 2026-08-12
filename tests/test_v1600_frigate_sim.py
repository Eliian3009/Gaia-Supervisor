"""tests/test_v1600_frigate_sim.py — V1600 Frigate Dashboard (simulation, zéro réseau).

Valide :
  - ui/frigate_config.py (URL, caméra, bbox)
  - kernel/frigate_bridge.py (mode sim + EventBus + box)
  - ui/frigate_dashboard.py (EventBus → heatmap/badge)
  - apps/vision/panel.py (intégration widget)

Usage :
    GAIA_FRIGATE_BACKEND=sim pytest tests/test_v1600_frigate_sim.py -v
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.environ.setdefault("GAIA_FRIGATE_BACKEND", "sim")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture(autouse=True)
def _reset_eventbus():
    from kernel.eventbus import reset_bus

    reset_bus()
    yield
    reset_bus()


def test_frigate_config_url_and_camera(monkeypatch):
    from ui.frigate_config import frigate_base_url, frigate_camera

    monkeypatch.setenv("GAIA_FRIGATE_URL", "http://test:5000")
    monkeypatch.setenv("GAIA_FRIGATE_CAM", "cam_a")
    assert frigate_base_url() == "http://test:5000"
    assert frigate_camera() == "cam_a"


def test_frigate_config_legacy_fridge_alias(monkeypatch):
    from ui.frigate_config import frigate_base_url, frigate_camera

    monkeypatch.delenv("GAIA_FRIGATE_URL", raising=False)
    monkeypatch.setenv("GAIA_FRIDGE_URL", "http://legacy:5000")
    monkeypatch.delenv("GAIA_FRIGATE_CAM", raising=False)
    monkeypatch.setenv("GAIA_FRIDGE_CAM", "legacy_cam")
    assert frigate_base_url() == "http://legacy:5000"
    assert frigate_camera() == "legacy_cam"


def test_event_box_normalized():
    from ui.frigate_config import event_box

    assert event_box({"box": {"x": 0.1, "y": 0.2, "w": 0.3, "h": 0.4}}) == (
        0.1,
        0.2,
        0.3,
        0.4,
    )
    fallback = event_box({})
    assert len(fallback) == 4
    assert all(0 <= v <= 1 for v in fallback)


def test_kernel_bridge_sim_health_and_events():
    from kernel.frigate_bridge import FrigateBridge

    bridge = FrigateBridge(camera="usb")
    health = bridge.get_health()
    assert health.available is True
    assert health.detection_fps > 0
    events = bridge.get_recent_events(after=0, limit=5)
    assert len(events) >= 1
    assert all(isinstance(e.box, dict) and "w" in e.box for e in events)


def test_kernel_bridge_emits_eventbus_with_box():
    from kernel.eventbus import get_bus
    from kernel.frigate_bridge import FrigateBridge

    captured: list[dict] = []
    bus = get_bus()
    bus.subscribe("frigate.event.new", lambda _e, d: captured.append(d))

    bridge = FrigateBridge(camera="usb")
    bridge._tick()

    assert len(captured) >= 1
    payload = captured[0]
    assert payload.get("label") in ("person", "cat", "car")
    assert isinstance(payload.get("box"), dict)


def test_modules_bridge_sim_format():
    class _FakeGC:
        @classmethod
        def cfg(cls, k, d=None):
            return "" if k == "frigate_url" else d

    sys.modules["gaia_common"] = _FakeGC
    import modules.frigate_bridge as fb

    res = fb.get_events(limit=3)
    assert res["ok"] is True
    assert res["source"] == "sim"
    for ev in res["events"]:
        assert {"camera", "label", "score", "box"} <= set(ev.keys())


@pytest.mark.skipif(
    os.environ.get("GAIA_SKIP_GUI_TESTS") == "1",
    reason="GUI tests désactivés",
)
def test_dashboard_receives_eventbus():
    pytest.importorskip("PyQt6")
    from PyQt6.QtWidgets import QApplication

    from kernel.eventbus import get_bus
    from ui.frigate_dashboard import FrigateDashboardWidget

    app = QApplication.instance() or QApplication([])
    widget = FrigateDashboardWidget(camera="usb", use_poller=False, use_eventbus=True)
    app.processEvents()

    get_bus().emit(
        "frigate.event.new",
        {
            "event_id": "t1",
            "camera": "usb",
            "label": "person",
            "score": 0.88,
            "started_at": time.time(),
            "box": {"x": 0.1, "y": 0.2, "w": 0.2, "h": 0.3},
        },
    )
    app.processEvents()

    assert "person" in widget._badge.text()
    assert len(widget._heatmap._events) >= 1
    widget.close()


@pytest.mark.skipif(
    os.environ.get("GAIA_SKIP_GUI_TESTS") == "1",
    reason="GUI tests désactivés",
)
def test_vision_panel_has_frigate_dashboard():
    pytest.importorskip("PyQt6")
    from PyQt6.QtWidgets import QApplication

    from apps.vision.panel import VisionPanel

    app = QApplication.instance() or QApplication([])
    panel = VisionPanel()
    app.processEvents()
    assert hasattr(panel, "_frigate_dash")
    panel.close()
