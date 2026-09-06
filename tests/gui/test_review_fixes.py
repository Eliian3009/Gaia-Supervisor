"""Regression tests from Bugbot / Security review 2026-08-03."""
from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

os.environ["GAIA_TEST_MODE"] = "1"
os.environ["GAIA_NET_BACKEND"] = "sim"
os.environ["GAIA_BT_BACKEND"] = "sim"

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(ROOT / "modules"))

import bootstrap  # noqa: F401
import pytest

_PYQT6_OK = True
try:
    import PyQt6  # noqa: F401
except ImportError:
    _PYQT6_OK = False

_SKIP_GUI = os.environ.get("GAIA_SKIP_GUI_TESTS", "").strip().lower() in ("1", "true", "yes")
skip_gui = unittest.skipUnless(_PYQT6_OK and not _SKIP_GUI, "PyQt6 requis (GAIA_SKIP_GUI_TESTS=1 pour ignorer)")


@pytest.mark.gui
def test_mail_draft_id_top_level_extractable():
    from modules import email_client as ec

    res = ec.draft(to="a@b.c", subject="t", body="x")
    assert res.get("ok") is True
    assert res.get("draft_id")
    assert "confirm_token" not in res  # token only after UI Yes
    assert ec.extract_draft_id(res)
    # Nested wrap still extractable
    wrapped = {"ok": True, "result": {"draft_id": res["draft_id"], "preview": "x"}}
    assert ec.extract_draft_id(wrapped) == res["draft_id"]


@pytest.mark.gui
def test_confirm_send_requires_token():
    from modules import email_client as ec
    from core.confirm_tokens import issue_token

    d = ec.draft(to="a@b.c", subject="t", body="x")
    denied = ec.confirm_send(d["draft_id"])
    assert denied.get("ok") is False
    assert denied.get("code") == "needs_confirm_token"
    # Without real SMTP creds, token path should pass require then fail "non configure"
    tok = issue_token("confirm_send", d["draft_id"])
    out = ec.confirm_send(d["draft_id"], confirm_token=tok)
    assert out.get("ok") is False  # no creds in SIM
    assert "non configure" in str(out.get("error", "")).lower() or out.get("code")


@pytest.mark.gui
def test_force_denial_does_not_hint_token(monkeypatch):
    import modules.network_devices as nd

    monkeypatch.setenv("GAIA_NET_BACKEND", "sim")
    res = nd.wifi_connect("NoSuchNetXYZ", force=True)
    assert res.get("ok") is False
    assert "hint_token" not in res
    assert res.get("code") == "needs_confirm_token"


@pytest.mark.gui
def test_oauth_store_refuses_plaintext(tmp_path, monkeypatch):
    import modules.oauth_qr as oq

    monkeypatch.setattr(oq, "TOKEN_FILE", tmp_path / "oauth_tokens.json")
    # Force all backends to fail except we check no plaintext write of raw tok
    def boom(*_a, **_k):
        raise RuntimeError("no keyring")

    monkeypatch.setattr(oq, "_store_token", oq._store_token)
    # Call internal with patched encrypt paths — expect exception not plaintext file of access_token
    try:
        # Simulate email_client missing and non-windows
        import builtins
        real_import = builtins.__import__

        def fake_import(name, *a, **k):
            if name in ("keyring", "win32crypt", "email_client"):
                raise ImportError(name)
            return real_import(name, *a, **k)

        monkeypatch.setattr(builtins, "__import__", fake_import)
        monkeypatch.setattr(oq.sys, "platform", "linux")
        try:
            oq._store_token("google", {"access_token": "SECRET"})
            assert False, "should have raised"
        except RuntimeError as e:
            assert "plaintext" in str(e).lower() or "refuse" in str(e).lower()
        # File must not contain raw SECRET if created
        if oq.TOKEN_FILE.exists():
            assert "SECRET" not in oq.TOKEN_FILE.read_text(encoding="utf-8")
    finally:
        pass


@skip_gui
@pytest.mark.gui
def test_call_tool_rejects_arbitrary_module_function():
    from PyQt6.QtWidgets import QApplication
    from apps.base import BaseAppPanel

    app = QApplication.instance() or QApplication([])
    panel = BaseAppPanel()
    out = panel.call_tool("os.getcwd")
    assert out.get("ok") is False
    assert out.get("code") in ("tool_not_found", None) or "inconnu" in str(out.get("error", "")).lower()


@pytest.mark.gui
def test_wifi_windows_failure_is_not_sim_success(monkeypatch):
    import modules.network_devices as nd

    monkeypatch.setenv("GAIA_NET_BACKEND", "windows")
    monkeypatch.setattr(nd, "_netsh_available", lambda: True)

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
    assert res.get("code") in ("wifi_windows_failed", "wifi_windows_unavailable")
    assert res.get("backend") == "windows"
    assert res.get("backend") != "sim"
