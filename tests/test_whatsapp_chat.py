"""Surface 6 — WhatsApp chat-only : contrat, pas de credentials, pas d'envoi sans config."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_module_exists_and_is_chat_only():
    from modules.whatsapp_chat import WhatsAppChatChannel, describe_channel

    ch = WhatsAppChatChannel()
    assert ch.SURFACE == "chat"
    assert ch.CHANNEL == "whatsapp"
    info = describe_channel()
    assert info["ok"] is True
    assert info["surface"] == "chat"
    assert info["channel"] == "whatsapp"
    assert info["configured"] is False
    assert info["send_enabled"] is False
    assert "34" not in str(info).lower() or "pas les 34" in str(info).lower()


def test_send_without_config_does_not_call_network(monkeypatch):
    from modules import whatsapp_chat as wa

    called = {"n": 0}

    def boom(*_a, **_k):
        called["n"] += 1
        raise AssertionError("aucun HTTP ne doit partir sans config")

    monkeypatch.setattr(wa, "_http_post", boom)
    ch = wa.WhatsAppChatChannel(config={})
    out = ch.send_text(to="33600000000", text="hello")
    assert out["ok"] is False
    assert "configur" in out["error"].lower()
    assert called["n"] == 0


def test_send_with_config_still_requires_explicit_send_flag(monkeypatch):
    from modules import whatsapp_chat as wa

    monkeypatch.delenv("GAIA_WHATSAPP_SEND", raising=False)
    cfg = {
        "access_token": "x",
        "phone_number_id": "123",
        "verify_token": "v",
    }
    called = {"n": 0}

    def boom(*_a, **_k):
        called["n"] += 1
        raise AssertionError("pas d'envoi réel sans GAIA_WHATSAPP_SEND=1")

    monkeypatch.setattr(wa, "_http_post", boom)
    ch = wa.WhatsAppChatChannel(config=cfg)
    out = ch.send_text(to="33600000000", text="hello")
    assert out["ok"] is False
    assert called["n"] == 0


def test_webhook_verify_and_incoming_parse():
    from modules.whatsapp_chat import WhatsAppChatChannel

    ch = WhatsAppChatChannel(config={"verify_token": "secret-test"})
    ok_challenge = ch.verify_webhook(
        {"hub.mode": "subscribe", "hub.verify_token": "secret-test", "hub.challenge": "42"}
    )
    assert ok_challenge["ok"] is True
    assert ok_challenge["challenge"] == "42"

    bad = ch.verify_webhook(
        {"hub.mode": "subscribe", "hub.verify_token": "wrong", "hub.challenge": "42"}
    )
    assert bad["ok"] is False

    incoming = ch.receive_webhook(
        {
            "entry": [
                {
                    "changes": [
                        {
                            "value": {
                                "messages": [
                                    {
                                        "from": "33600000000",
                                        "type": "text",
                                        "text": {"body": "bonjour"},
                                    }
                                ]
                            }
                        }
                    ]
                }
            ]
        }
    )
    assert incoming["ok"] is True
    assert incoming["surface"] == "chat"
    assert incoming["messages"][0]["text"] == "bonjour"
    assert incoming["messages"][0]["channel"] == "whatsapp"


def test_source_has_no_embedded_credentials():
    src = (ROOT / "modules" / "whatsapp_chat.py").read_text(encoding="utf-8")
    for needle in ("EAA", "sk-", "WHATSAPP_TOKEN="):
        assert needle not in src
    assert "chat" in src.lower()


def test_deploy_doc_exists():
    doc = (ROOT / "deploy" / "whatsapp" / "README.md").read_text(encoding="utf-8")
    assert "chat seulement" in doc.lower() or "CHAT SEULEMENT" in doc
    assert "pas les 34" in doc.lower() or "pas la suite" in doc.lower()
    assert "credential" in doc.lower() or "jeton" in doc.lower() or "token" in doc.lower()
