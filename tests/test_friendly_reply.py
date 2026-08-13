"""Tests core.friendly_reply — pas de code brut exposé."""
from __future__ import annotations

from core.friendly_reply import describe_user_request, to_friendly


def test_describe_user_request_image():
    t = describe_user_request("crée une image d'un chat")
    assert "image" in t.lower() or "génération" in t.lower()


def test_to_friendly_strips_json():
    raw = '{"ok": true, "message": "Fichier créé avec succès."}'
    out = to_friendly(raw)
    assert "{" not in out
    assert "ok" not in out.lower() or "succès" in out.lower()


def test_to_friendly_empty():
    assert to_friendly("") == "C'est fait."
