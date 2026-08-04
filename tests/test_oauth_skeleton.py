"""Tests squelette OAuth / Microsoft Graph v1.1."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(ROOT / "modules"))

import bootstrap  # noqa: F401


def test_oauth_status_defaults(monkeypatch):
    import modules.oauth_qr as oq

    monkeypatch.delenv("GAIA_OAUTH_UI", raising=False)
    monkeypatch.setattr(oq, "OAUTH_CONF", Path("/nonexistent/oauth.json"))
    st = oq.status()
    assert st.get("ok") is True
    assert st.get("ui_enabled") is False
    assert "microsoft" in st.get("providers", {})


def test_oauth_ui_flag_env(monkeypatch):
    import modules.oauth_qr as oq

    monkeypatch.setenv("GAIA_OAUTH_UI", "1")
    assert oq.oauth_ui_enabled() is True


def test_oauth_revoke_idempotent(tmp_path, monkeypatch):
    import modules.oauth_qr as oq

    monkeypatch.setattr(oq, "TOKEN_FILE", tmp_path / "oauth_tokens.json")
    out = oq.revoke("microsoft")
    assert out.get("ok") is True


def test_graph_disabled_by_default(monkeypatch):
    import modules.oauth_graph as og

    monkeypatch.delenv("GAIA_OAUTH_UI", raising=False)
    res = og.send_draft("draft_test", confirm_token=None)
    assert res.get("ok") is False
    assert res.get("code") in ("graph_disabled", "needs_confirm_token")


def test_graph_build_payload():
    from modules.oauth_graph import build_send_payload

    payload = build_send_payload("a@b.c", "Sujet", "Corps")
    assert payload["message"]["subject"] == "Sujet"
    assert payload["message"]["toRecipients"][0]["emailAddress"]["address"] == "a@b.c"


def test_graph_status_shape():
    from modules.oauth_graph import status

    st = status()
    assert st.get("ok") is True
    assert st.get("phase") == "v1.1-skeleton"
