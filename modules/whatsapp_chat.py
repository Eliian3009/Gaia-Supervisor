"""Surface 6 — canal WhatsApp chat-only.

Pas de credentials dans le dépôt. Aucun envoi HTTP tant que le canal n'est
pas configuré ET que GAIA_WHATSAPP_SEND=1. Trust=0.
"""
from __future__ import annotations

import os
from typing import Any

from core.gaia_common import err, ok

GRAPH_MESSAGES_URL = "https://graph.facebook.com/v21.0/{phone_number_id}/messages"


def _http_post(url: str, json: dict, headers: dict, timeout: float = 10.0) -> dict:
    """Point unique HTTP (mockable). Ne pas appeler sans garde send_enabled."""
    import requests

    r = requests.post(url, json=json, headers=headers, timeout=timeout)
    try:
        body = r.json()
    except Exception:
        body = {"text": r.text[:200]}
    return {"status": r.status_code, "body": body}


def describe_channel(config: dict | None = None) -> dict:
    ch = WhatsAppChatChannel(config=config)
    return ok(
        surface=ch.SURFACE,
        channel=ch.CHANNEL,
        configured=ch.is_configured(),
        send_enabled=ch.send_enabled(),
    )


class WhatsAppChatChannel:
    SURFACE = "chat"
    CHANNEL = "whatsapp"

    def __init__(self, config: dict | None = None):
        self.config = dict(config or {})

    def _token(self) -> str:
        return str(
            self.config.get("access_token")
            or os.environ.get("WHATSAPP_ACCESS_TOKEN")
            or ""
        ).strip()

    def _phone_id(self) -> str:
        return str(
            self.config.get("phone_number_id")
            or os.environ.get("WHATSAPP_PHONE_NUMBER_ID")
            or ""
        ).strip()

    def _verify_token(self) -> str:
        return str(
            self.config.get("verify_token")
            or os.environ.get("WHATSAPP_VERIFY_TOKEN")
            or ""
        ).strip()

    def is_configured(self) -> bool:
        return bool(self._token() and self._phone_id() and self._verify_token())

    def send_enabled(self) -> bool:
        return os.environ.get("GAIA_WHATSAPP_SEND") == "1" and self.is_configured()

    def send_text(self, to: str, text: str) -> dict:
        if not self.is_configured():
            return err("whatsapp non configuré (pas d'envoi réel)")
        if not self.send_enabled():
            return err("envoi WhatsApp refusé (GAIA_WHATSAPP_SEND≠1)")
        url = GRAPH_MESSAGES_URL.format(phone_number_id=self._phone_id())
        payload = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {"body": text},
        }
        headers = {
            "Authorization": f"Bearer {self._token()}",
            "Content-Type": "application/json",
        }
        result = _http_post(url, json=payload, headers=headers)
        if int(result.get("status") or 0) >= 400:
            return err("envoi WhatsApp échoué", status=result.get("status"))
        return ok(surface=self.SURFACE, channel=self.CHANNEL, remote=result.get("body"))

    def verify_webhook(self, params: dict[str, Any]) -> dict:
        mode = str(params.get("hub.mode") or params.get("hub_mode") or "")
        token = str(params.get("hub.verify_token") or params.get("hub_verify_token") or "")
        challenge = str(params.get("hub.challenge") or params.get("hub_challenge") or "")
        expected = self._verify_token()
        if mode != "subscribe" or not expected or token != expected:
            return err("vérification webhook refusée")
        return ok(challenge=challenge, surface=self.SURFACE)

    def receive_webhook(self, payload: dict[str, Any]) -> dict:
        messages: list[dict] = []
        for entry in payload.get("entry") or []:
            for change in entry.get("changes") or []:
                value = change.get("value") or {}
                for msg in value.get("messages") or []:
                    if msg.get("type") != "text":
                        continue
                    body = (msg.get("text") or {}).get("body") or ""
                    messages.append(
                        {
                            "from": msg.get("from") or "",
                            "text": body,
                            "channel": self.CHANNEL,
                        }
                    )
        return ok(surface=self.SURFACE, channel=self.CHANNEL, messages=messages)
