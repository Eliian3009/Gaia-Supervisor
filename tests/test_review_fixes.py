"""Regression tests from Bugbot / Security review 2026-08-03."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(ROOT / "modules"))

import bootstrap  # noqa: F401


def test_mail_draft_id_top_level_extractable():
    from modules import email_client as ec

    res = ec.draft(to="a@b.c", subject="t", body="x")
    assert res.get("ok") is True
    assert res.get("draft_id")
    # Panel extraction contract (fixed): top-level OR nested result
    draft_id = res.get("draft_id")
    nested = res.get("result")
    if not draft_id and isinstance(nested, dict):
        draft_id = nested.get("draft_id")
    assert draft_id and str(draft_id).startswith("draft_")


def test_call_tool_rejects_arbitrary_module_function():
    from PyQt6.QtWidgets import QApplication
    from apps.base import BaseAppPanel

    app = QApplication.instance() or QApplication([])
    panel = BaseAppPanel()
    out = panel.call_tool("os.getcwd")
    assert out.get("ok") is False
    assert out.get("code") in ("tool_not_found", None) or "inconnu" in str(out.get("error", "")).lower()


def test_wifi_windows_failure_is_not_sim_success(monkeypatch):
    import modules.network_devices as nd

    monkeypatch.setenv("GAIA_NET_BACKEND", "windows")

    def boom(*_a, **_k):
        raise RuntimeError("netsh down")

    monkeypatch.setattr(nd, "wifi_scan", lambda: {
        "ok": True,
        "backend": "windows",
        "networks": [{"ssid": "GaiaHome", "security": "WPA2", "signal": 80}],
    })
    monkeypatch.setattr(nd, "_windows_wifi_connect", boom)
    res = nd.wifi_connect("GaiaHome", password="secret", force=False)
    assert res.get("ok") is False
    assert res.get("code") == "wifi_windows_failed"
    assert res.get("backend") == "windows"
