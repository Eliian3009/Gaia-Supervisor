"""Microsoft Graph — courriel OAuth v1.1.

Branche l'envoi Graph sur les brouillons Trust=0 existants.
Activation : `oauth_ui_enabled` dans gaia.json ou `GAIA_OAUTH_UI=1`.

Prérequis :
  - config/oauth.json avec client_id Azure AD
  - Connexion via modules/oauth_qr.py (device code Microsoft, scopes Graph)
  - packages requests
"""
from __future__ import annotations

import re

import gaia_common as gc

GRAPH_SEND_URL = "https://graph.microsoft.com/v1.0/me/sendMail"
GRAPH_SCOPES = (
    "https://graph.microsoft.com/Mail.Send "
    "https://graph.microsoft.com/User.Read "
    "offline_access"
)
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_PROVIDER = "microsoft"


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
        configured=is_configured(_PROVIDER),
        connected=has_token(_PROVIDER),
        scopes=GRAPH_SCOPES,
        send_url=GRAPH_SEND_URL,
        ui_enabled=oauth_ui_enabled(),
        phase="v1.1",
    )


def _validate_email(addr: str) -> bool:
    return bool(_EMAIL_RE.match((addr or "").strip()))


def build_send_payload(to: str, subject: str, body: str) -> dict:
    """Construit le JSON sendMail Graph."""
    return {
        "message": {
            "subject": subject,
            "body": {"contentType": "Text", "content": body},
            "toRecipients": [{"emailAddress": {"address": to.strip()}}],
        },
        "saveToSentItems": True,
    }


def _requests_ok() -> bool:
    try:
        from oauth_qr import REQ_OK

        return bool(REQ_OK)
    except Exception:
        return False


def _post_send_mail(access_token: str, payload: dict, *, retry_on_401: bool = True) -> dict:
    """POST /me/sendMail — succès Graph = HTTP 202."""
    if not _requests_ok():
        return gc.err("requests indisponible", code="deps_missing")
    try:
        import requests
    except Exception as exc:
        return gc.err(f"requests indisponible : {exc}", code="deps_missing")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    try:
        resp = requests.post(GRAPH_SEND_URL, headers=headers, json=payload, timeout=30)
    except Exception as exc:
        return gc.err(f"réseau Graph : {str(exc)[:160]}", code="network_error")

    if resp.status_code == 401 and retry_on_401:
        try:
            from oauth_qr import refresh_access_token

            ref = refresh_access_token(_PROVIDER)
            if ref.get("ok") and ref.get("access_token"):
                return _post_send_mail(ref["access_token"], payload, retry_on_401=False)
        except Exception:
            pass
        return gc.err("token Microsoft expiré — reconnectez l'onglet OAuth", code="token_expired")

    if resp.status_code in (200, 202, 204):
        return gc.ok(sent=True, status_code=resp.status_code)

    detail = ""
    try:
        body = resp.json()
        detail = body.get("error", {}).get("message") or body.get("error_description") or ""
    except Exception:
        detail = (resp.text or "")[:160]
    if not detail:
        detail = f"HTTP {resp.status_code}"
    return gc.err(f"Graph sendMail : {detail[:160]}", code="graph_send_failed")


def send_mail(
    to: str,
    subject: str,
    body: str,
    *,
    confirm_token: str | None = None,
    draft_id: str | None = None,
) -> dict:
    """Envoie un courriel via Microsoft Graph (Trust=0 : jeton obligatoire)."""
    if not graph_enabled():
        return gc.err(
            "Microsoft Graph désactivé — activez oauth_ui_enabled ou GAIA_OAUTH_UI=1",
            code="graph_disabled",
        )
    to = (to or "").strip()
    if not _validate_email(to):
        return gc.err("adresse destinataire invalide", code="invalid_recipient")
    if not (subject or "").strip():
        return gc.err("sujet requis", code="invalid_subject")

    resource = str(draft_id or to)
    try:
        from core.confirm_tokens import require_token

        denied = require_token(confirm_token, "confirm_send", resource)
        if denied:
            return denied
    except Exception as exc:
        return gc.err(str(exc), code="needs_confirm_token")

    try:
        from oauth_qr import get_access_token, has_token
    except Exception as exc:
        return gc.err(f"oauth_qr indisponible : {exc}", code="oauth_missing")

    if not has_token(_PROVIDER):
        return gc.err("Microsoft non connecté — onglet OAuth d'abord", code="not_connected")

    token = get_access_token(_PROVIDER)
    if not token:
        return gc.err(
            "token Microsoft indisponible — reconnectez via l'onglet OAuth",
            code="token_expired",
        )

    payload = build_send_payload(to, subject, body)
    result = _post_send_mail(token, payload)
    if not result.get("ok"):
        return result
    return gc.ok(
        sent_to=to,
        subject=subject,
        transport="microsoft_graph",
        status_code=result.get("status_code", 202),
    )


def send_draft(draft_id: str, confirm_token: str | None = None) -> dict:
    """Envoie un brouillon local via Microsoft Graph."""
    if not graph_enabled():
        return gc.err(
            "Microsoft Graph désactivé — activez oauth_ui_enabled ou GAIA_OAUTH_UI=1",
            code="graph_disabled",
        )

    try:
        import email_client as ec

        draft = ec._DRAFTS.get(str(draft_id))
    except Exception:
        draft = None

    if not draft:
        return gc.err("brouillon introuvable", code="draft_missing")

    res = send_mail(
        draft.get("to", ""),
        draft.get("subject", ""),
        draft.get("body", ""),
        confirm_token=confirm_token,
        draft_id=str(draft_id),
    )
    if res.get("ok"):
        try:
            import email_client as ec

            ec._DRAFTS.pop(str(draft_id), None)
        except Exception:
            pass
        res["draft_id"] = draft_id
    return res


def preview_payload(draft_id: str) -> dict:
    """Retourne le payload Graph sans envoi (aperçu debug)."""
    st = status()
    if not st.get("ok"):
        return st
    try:
        import email_client as ec

        draft = ec._DRAFTS.get(str(draft_id))
    except Exception:
        draft = None
    if not draft:
        return gc.err("brouillon introuvable", code="draft_missing")
    return gc.ok(
        preview=True,
        draft_id=draft_id,
        payload=build_send_payload(
            draft.get("to", ""),
            draft.get("subject", ""),
            draft.get("body", ""),
        ),
    )
