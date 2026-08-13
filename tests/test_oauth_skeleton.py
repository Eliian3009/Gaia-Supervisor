"""Tests OAuth / Microsoft Graph v1.1."""
from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(ROOT / "modules"))

import bootstrap  # noqa: F401


def test_oauth_status_defaults(monkeypatch):
    import oauth_qr as oq

    monkeypatch.delenv("GAIA_OAUTH_UI", raising=False)
    monkeypatch.setattr(oq, "OAUTH_CONF", Path("/nonexistent/oauth.json"))
    st = oq.status()
    assert st.get("ok") is True
    assert st.get("ui_enabled") is False
    assert "microsoft" in st.get("providers", {})


def test_oauth_ui_flag_env(monkeypatch):
    import oauth_qr as oq

    monkeypatch.setenv("GAIA_OAUTH_UI", "1")
    assert oq.oauth_ui_enabled() is True


def test_oauth_revoke_idempotent(tmp_path, monkeypatch):
    import oauth_qr as oq

    monkeypatch.setattr(oq, "TOKEN_FILE", tmp_path / "oauth_tokens.json")
    out = oq.revoke("microsoft")
    assert out.get("ok") is True


def test_graph_disabled_by_default(monkeypatch):
    import oauth_graph as og

    monkeypatch.delenv("GAIA_OAUTH_UI", raising=False)
    res = og.send_draft("draft_test", confirm_token=None)
    assert res.get("ok") is False
    assert res.get("code") in ("graph_disabled", "needs_confirm_token", "draft_missing")


def test_graph_build_payload():
    from oauth_graph import build_send_payload

    payload = build_send_payload("a@b.c", "Sujet", "Corps")
    assert payload["message"]["subject"] == "Sujet"
    assert payload["message"]["toRecipients"][0]["emailAddress"]["address"] == "a@b.c"


def test_graph_status_shape():
    from oauth_graph import status

    st = status()
    assert st.get("ok") is True
    assert st.get("phase") == "v1.1.1"
    assert "list_messages" in (st.get("features") or [])


def test_graph_send_mail_success(monkeypatch):
    import oauth_graph as og
    import oauth_qr as oq
    from core.confirm_tokens import issue_token

    monkeypatch.setenv("GAIA_OAUTH_UI", "1")
    monkeypatch.setattr(oq, "has_token", lambda _p: True)
    monkeypatch.setattr(oq, "get_access_token", lambda _p, **_: "tok-test")

    mock_resp = MagicMock()
    mock_resp.status_code = 202
    mock_resp.text = ""

    with patch("requests.post", return_value=mock_resp) as post:
        tok = issue_token("confirm_send", "dest@x.com")
        res = og.send_mail("dest@x.com", "Hi", "Body", confirm_token=tok)

    assert res.get("ok") is True
    assert res.get("transport") == "microsoft_graph"
    assert post.called
    args, kwargs = post.call_args
    assert args[0] == og.GRAPH_SEND_URL
    assert kwargs["headers"]["Authorization"] == "Bearer tok-test"


def test_graph_send_draft_pops_draft(monkeypatch):
    import email_client as ec
    import oauth_graph as og
    import oauth_qr as oq
    from core.confirm_tokens import issue_token

    monkeypatch.setenv("GAIA_OAUTH_UI", "1")
    ec._DRAFTS.clear()
    d = ec.draft("a@b.c", "S", "B")
    draft_id = d["draft_id"]
    monkeypatch.setattr(oq, "has_token", lambda _p: True)
    monkeypatch.setattr(oq, "get_access_token", lambda _p, **_: "tok")

    mock_resp = MagicMock()
    mock_resp.status_code = 202
    with patch("requests.post", return_value=mock_resp):
        tok = issue_token("confirm_send", draft_id)
        res = og.send_draft(draft_id, confirm_token=tok)

    assert res.get("ok") is True
    assert draft_id not in ec._DRAFTS


def test_graph_send_invalid_email(monkeypatch):
    import oauth_graph as og
    from core.confirm_tokens import issue_token

    monkeypatch.setenv("GAIA_OAUTH_UI", "1")
    tok = issue_token("confirm_send", "bad")
    res = og.send_mail("not-an-email", "S", "B", confirm_token=tok)
    assert res.get("ok") is False
    assert res.get("code") == "invalid_recipient"


def test_graph_list_messages(monkeypatch):
    import oauth_graph as og
    import oauth_qr as oq

    monkeypatch.setenv("GAIA_OAUTH_UI", "1")
    monkeypatch.setattr(oq, "has_token", lambda _p: True)
    monkeypatch.setattr(oq, "get_access_token", lambda _p, **_: "tok")

    mock_data = {
        "value": [
            {
                "id": "msg-1",
                "subject": "Test",
                "from": {"emailAddress": {"name": "A", "address": "a@b.c"}},
                "receivedDateTime": "2026-08-04T10:00:00Z",
                "isRead": False,
                "bodyPreview": "Hello",
            }
        ]
    }
    with patch.object(og, "_graph_request", return_value={"ok": True, "data": mock_data}):
        res = og.list_messages(limit=5)

    assert res.get("ok") is True
    assert res.get("count") == 1
    assert res["messages"][0]["subject"] == "Test"


def test_graph_get_message(monkeypatch):
    import oauth_graph as og

    monkeypatch.setenv("GAIA_OAUTH_UI", "1")
    mock_msg = {
        "id": "msg-1",
        "subject": "Sujet",
        "from": {"emailAddress": {"address": "a@b.c"}},
        "body": {"contentType": "Text", "content": "Corps"},
        "receivedDateTime": "2026-08-04",
        "isRead": True,
        "toRecipients": [],
    }
    with patch.object(og, "_graph_request", return_value={"ok": True, "data": mock_msg}):
        res = og.get_message("msg-1")

    assert res.get("ok") is True
    assert res.get("body") == "Corps"


def test_graph_delete_requires_token(monkeypatch):
    import oauth_graph as og

    monkeypatch.setenv("GAIA_OAUTH_UI", "1")
    res = og.delete_message("msg-1", confirm_token=None)
    assert res.get("ok") is False
    assert res.get("code") == "needs_confirm_token"


def test_email_client_routes_list_to_graph(monkeypatch):
    import email_client as ec
    import oauth_graph as og

    monkeypatch.setattr(ec, "_graph_mail_available", lambda: True)

    with patch.object(og, "list_messages", return_value={"ok": True, "messages": [], "transport": "microsoft_graph"}):
        res = ec.list_messages(limit=3)

    assert res.get("ok") is True
    assert res.get("transport") == "microsoft_graph"


def test_graph_mark_read(monkeypatch):
    import oauth_graph as og

    monkeypatch.setenv("GAIA_OAUTH_UI", "1")
    with patch.object(og, "_graph_request", return_value={"ok": True, "data": {"isRead": True}}):
        res = og.mark_read("msg-1", is_read=True)
    assert res.get("ok") is True


def test_graph_unread_count(monkeypatch):
    import oauth_graph as og

    monkeypatch.setenv("GAIA_OAUTH_UI", "1")
    data = {"unreadItemCount": 3, "totalItemCount": 10}
    with patch.object(og, "_graph_request", return_value={"ok": True, "data": data}):
        res = og.unread_count()
    assert res.get("unread") == 3


def test_graph_search(monkeypatch):
    import oauth_graph as og

    monkeypatch.setenv("GAIA_OAUTH_UI", "1")
    with patch.object(og, "_graph_request", return_value={"ok": True, "data": {"value": []}}):
        res = og.search_messages("test")
    assert res.get("ok") is True


def test_graph_reply_requires_token(monkeypatch):
    import oauth_graph as og

    monkeypatch.setenv("GAIA_OAUTH_UI", "1")
    res = og.reply_message("m1", "body", confirm_token=None)
    assert res.get("code") == "needs_confirm_token"


def test_graph_refresh_on_401(monkeypatch):
    import oauth_graph as og
    import oauth_qr as oq
    from core.confirm_tokens import issue_token

    monkeypatch.setenv("GAIA_OAUTH_UI", "1")
    monkeypatch.setattr(oq, "has_token", lambda _p: True)
    monkeypatch.setattr(oq, "get_access_token", lambda _p, **_: "old-tok")
    monkeypatch.setattr(
        oq,
        "refresh_access_token",
        lambda _p: {"ok": True, "access_token": "new-tok"},
    )

    resp401 = MagicMock(status_code=401, text="unauthorized")
    resp401.json = lambda: {"error": {"message": "Unauthorized"}}
    resp202 = MagicMock(status_code=202, text="")

    with patch("requests.post", side_effect=[resp401, resp202]) as post:
        tok = issue_token("confirm_send", "a@b.c")
        res = og.send_mail("a@b.c", "S", "B", confirm_token=tok)

    assert res.get("ok") is True
    assert post.call_count == 2
    assert post.call_args_list[1].kwargs["headers"]["Authorization"] == "Bearer new-tok"
