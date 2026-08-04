"""Microsoft Graph — courriel OAuth v1.1 (squelette).

Branche l'envoi Graph sur les brouillons Trust=0 existants.
Activation : `oauth_ui_enabled` dans gaia.json ou `GAIA_OAUTH_UI=1`.

Prérequis :
  - config/oauth.json avec client_id Azure AD (redirect device / PKCE)
  - Connexion via modules/oauth_qr.py (device code Microsoft)
  - Scopes Graph : Mail.Send + offline_access
"""
from __future__ import annotations

import gaia_common as gc

GRAPH_SEND_URL = "https://graph.microsoft.com/v1.0/me/sendMail"
GRAPH_SCOPES = (
    "https://graph.microsoft.com/Mail.Send "
    "https://graph.microsoft.com/User.Read "
    "offline_access"
)


def graph_enabled() -> bool:
    try:
        from oauth_qr import oauth_ui_enabled

        return oauth_ui_enabled()
    except Exception:
        return False


def status() -> dict:
    try:
        from oauth_qr import has_token, is_configured, oauth_ui_enabled
    except Exception as exc:
        return gc.err(f"oauth_qr indisponible : {exc}", code="oauth_missing")

    return gc.ok(
        enabled=graph_enabled(),
        configured=is_configured("microsoft"),
        connected=has_token("microsoft"),
        scopes=GRAPH_SCOPES,
        send_url=GRAPH_SEND_URL,
        ui_enabled=oauth_ui_enabled(),
        phase="v1.1-skeleton",
    )


def send_draft(draft_id: str, confirm_token: str | None = None) -> dict:
    """Envoie un brouillon via Microsoft Graph (v1.1 — squelette)."""
    if not graph_enabled():
        return gc.err(
            "Microsoft Graph désactivé — activez oauth_ui_enabled ou GAIA_OAUTH_UI=1",
            code="graph_disabled",
        )
    try:
        from oauth_qr import has_token, load_token
    except Exception as exc:
        return gc.err(f"oauth_qr indisponible : {exc}", code="oauth_missing")

    if not has_token("microsoft"):
        return gc.err("Microsoft non connecté — onglet OAuth d'abord", code="not_connected")

    try:
        from core.confirm_tokens import require_token

        denied = require_token(confirm_token, "confirm_send", str(draft_id))
        if denied:
            return denied
    except Exception as exc:
        return gc.err(str(exc), code="needs_confirm_token")

    try:
        import email_client as ec

        draft = getattr(ec, "_DRAFTS", {}).get(str(draft_id))
    except Exception:
        draft = None

    if not draft:
        return gc.err("brouillon introuvable", code="draft_missing")

    # Token présent mais envoi Graph pas encore implémenté (v1.1 final).
    _ = load_token("microsoft")
    return gc.err(
        "Envoi Microsoft Graph — implémentation v1.1 en cours (token OK, API à brancher)",
        code="not_implemented",
        draft_id=draft_id,
        to=draft.get("to"),
        subject=draft.get("subject"),
    )


def build_send_payload(to: str, subject: str, body: str) -> dict:
    """Construit le JSON sendMail Graph (helper test / debug)."""
    return {
        "message": {
            "subject": subject,
            "body": {"contentType": "Text", "content": body},
            "toRecipients": [{"emailAddress": {"address": to}}],
        },
        "saveToSentItems": True,
    }


def preview_payload(draft_id: str) -> dict:
    """Retourne le payload Graph sans envoi (aperçu squelette)."""
    st = status()
    if not st.get("ok"):
        return st
    return gc.ok(preview=True, draft_id=draft_id, graph_payload_hint="use build_send_payload()")
