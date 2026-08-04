"""Microsoft Graph — courriel OAuth v1.1.

Envoi, lecture boîte, détail message, suppression (Trust=0).
Activation : `oauth_ui_enabled` dans gaia.json ou `GAIA_OAUTH_UI=1`.
"""
from __future__ import annotations

import re

import gaia_common as gc

GRAPH_BASE = "https://graph.microsoft.com/v1.0"
GRAPH_SEND_URL = f"{GRAPH_BASE}/me/sendMail"
GRAPH_SCOPES = (
    "https://graph.microsoft.com/Mail.Send "
    "https://graph.microsoft.com/Mail.ReadWrite "
    "https://graph.microsoft.com/User.Read "
    "offline_access"
)
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_PROVIDER = "microsoft"

_FOLDER_ALIASES = {
    "INBOX": "inbox",
    "inbox": "inbox",
    "SENT": "sentitems",
    "sent": "sentitems",
    "sentitems": "sentitems",
    "DRAFTS": "drafts",
    "drafts": "drafts",
    "TRASH": "deleteditems",
    "trash": "deleteditems",
    "deleteditems": "deleteditems",
}

_LIST_SELECT = "id,subject,from,receivedDateTime,isRead,bodyPreview"
_DETAIL_SELECT = "id,subject,from,toRecipients,receivedDateTime,isRead,body,bodyPreview"


def graph_enabled() -> bool:
    try:
        from oauth_qr import oauth_ui_enabled

        return oauth_ui_enabled()
    except Exception:
        return False


def _requests_ok() -> bool:
    try:
        from oauth_qr import REQ_OK

        return bool(REQ_OK)
    except Exception:
        return False


def _validate_email(addr: str) -> bool:
    return bool(_EMAIL_RE.match((addr or "").strip()))


def _folder_segment(folder: str) -> str:
    key = (folder or "INBOX").strip()
    return _FOLDER_ALIASES.get(key) or _FOLDER_ALIASES.get(key.upper()) or "inbox"


def _format_address(addr: dict | None) -> str:
    if not isinstance(addr, dict):
        return ""
    email = addr.get("emailAddress") or {}
    name = (email.get("name") or "").strip()
    address = (email.get("address") or "").strip()
    if name and address:
        return f"{name} <{address}>"
    return address or name


def _normalize_list_item(msg: dict) -> dict:
    return {
        "id": msg.get("id", ""),
        "from": _format_address(msg.get("from")),
        "subject": msg.get("subject") or "(sans sujet)",
        "date": msg.get("receivedDateTime") or "",
        "preview": msg.get("bodyPreview") or "",
        "is_read": bool(msg.get("isRead")),
        "transport": "microsoft_graph",
    }


def _graph_ready() -> dict | None:
    if not graph_enabled():
        return gc.err(
            "Microsoft Graph désactivé — activez oauth_ui_enabled ou GAIA_OAUTH_UI=1",
            code="graph_disabled",
        )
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
    return None


def _graph_request(
    method: str,
    path: str,
    *,
    params: dict | None = None,
    json_body: dict | None = None,
    extra_headers: dict | None = None,
    retry_on_401: bool = True,
) -> dict:
    """Requête Graph authentifiée. Retourne gc.ok avec `data` ou gc.err."""
    blocked = _graph_ready()
    if blocked:
        return blocked
    if not _requests_ok():
        return gc.err("requests indisponible", code="deps_missing")
    try:
        import requests
        from oauth_qr import get_access_token, refresh_access_token
    except Exception as exc:
        return gc.err(f"requests indisponible : {exc}", code="deps_missing")

    token = get_access_token(_PROVIDER)
    if not token:
        return gc.err("token Microsoft indisponible", code="token_expired")

    url = path if path.startswith("http") else f"{GRAPH_BASE}/{path.lstrip('/')}"
    headers = {"Authorization": f"Bearer {token}"}
    if extra_headers:
        headers.update(extra_headers)
    if json_body is not None:
        headers["Content-Type"] = "application/json"

    try:
        resp = requests.request(
            method.upper(),
            url,
            headers=headers,
            params=params,
            json=json_body,
            timeout=30,
        )
    except Exception as exc:
        return gc.err(f"réseau Graph : {str(exc)[:160]}", code="network_error")

    if resp.status_code == 401 and retry_on_401:
        ref = refresh_access_token(_PROVIDER)
        if ref.get("ok") and ref.get("access_token"):
            return _graph_request(
                method,
                path,
                params=params,
                json_body=json_body,
                extra_headers=extra_headers,
                retry_on_401=False,
            )
        return gc.err("token Microsoft expiré — reconnectez l'onglet OAuth", code="token_expired")

    if resp.status_code in (200, 201, 202, 204):
        if resp.status_code == 204 or not (resp.text or "").strip():
            return gc.ok(data=None, status_code=resp.status_code)
        try:
            return gc.ok(data=resp.json(), status_code=resp.status_code)
        except Exception:
            return gc.ok(data=resp.text, status_code=resp.status_code)

    detail = ""
    try:
        body = resp.json()
        detail = body.get("error", {}).get("message") or body.get("error_description") or ""
    except Exception:
        detail = (resp.text or "")[:160]
    if not detail:
        detail = f"HTTP {resp.status_code}"
    return gc.err(f"Graph : {detail[:160]}", code="graph_error")


def status() -> dict:
    try:
        from oauth_qr import has_token, is_configured, oauth_ui_enabled
    except Exception as exc:
        return gc.err(f"oauth_qr indisponible : {exc}", code="oauth_missing")

    out = gc.ok(
        enabled=graph_enabled(),
        configured=is_configured(_PROVIDER),
        connected=has_token(_PROVIDER),
        scopes=GRAPH_SCOPES,
        send_url=GRAPH_SEND_URL,
        ui_enabled=oauth_ui_enabled(),
        phase="v1.1.1",
        features=[
            "sendMail", "list_messages", "get_message", "delete_message", "profile",
            "mark_read", "unread_count", "folders", "reply", "forward", "search",
            "attachments", "graph_drafts",
        ],
    )
    if has_token(_PROVIDER) and graph_enabled():
        prof = profile()
        if prof.get("ok"):
            out["mailbox"] = prof.get("mail") or prof.get("user_principal_name")
    return out


def profile() -> dict:
    """Profil du compte Microsoft connecté."""
    res = _graph_request("GET", "me", params={"$select": "displayName,mail,userPrincipalName"})
    if not res.get("ok"):
        return res
    data = res.get("data") or {}
    return gc.ok(
        display_name=data.get("displayName") or "",
        mail=data.get("mail") or "",
        user_principal_name=data.get("userPrincipalName") or "",
        transport="microsoft_graph",
    )


def list_messages(limit: int = 10, folder: str = "INBOX") -> dict:
    """Liste les messages d'un dossier Graph (lecture seule)."""
    lim = max(1, min(int(limit or 10), 50))
    seg = _folder_segment(folder)
    path = f"me/mailFolders/{seg}/messages"
    res = _graph_request(
        "GET",
        path,
        params={
            "$top": lim,
            "$select": _LIST_SELECT,
            "$orderby": "receivedDateTime desc",
        },
    )
    if not res.get("ok"):
        return res
    data = res.get("data") or {}
    items = [_normalize_list_item(m) for m in (data.get("value") or []) if isinstance(m, dict)]
    return gc.ok(
        messages=items,
        count=len(items),
        folder=seg,
        transport="microsoft_graph",
    )


def get_message(message_id: str) -> dict:
    """Détail d'un message (corps inclus)."""
    mid = (message_id or "").strip()
    if not mid:
        return gc.err("id message requis", code="invalid_id")
    res = _graph_request(
        "GET",
        f"me/messages/{mid}",
        params={"$select": _DETAIL_SELECT},
    )
    if not res.get("ok"):
        return res
    msg = res.get("data") or {}
    body = msg.get("body") or {}
    content = body.get("content") or msg.get("bodyPreview") or ""
    if body.get("contentType", "").lower() == "html":
        content = re.sub(r"<[^>]+>", " ", content)
        content = re.sub(r"\s+", " ", content).strip()
    to_list = [
        _format_address({"emailAddress": r.get("emailAddress")})
        for r in (msg.get("toRecipients") or [])
        if isinstance(r, dict)
    ]
    return gc.ok(
        id=msg.get("id", mid),
        from_addr=_format_address(msg.get("from")),
        to=", ".join(to_list),
        subject=msg.get("subject") or "(sans sujet)",
        date=msg.get("receivedDateTime") or "",
        body=content[:8000],
        is_read=bool(msg.get("isRead")),
        transport="microsoft_graph",
    )


def delete_message(message_id: str, confirm_token: str | None = None, folder: str = "INBOX") -> dict:
    """Supprime un message Graph (Trust=0 : jeton obligatoire)."""
    mid = (message_id or "").strip()
    if not mid:
        return gc.err("id message requis", code="invalid_id")
    try:
        from core.confirm_tokens import require_token

        denied = require_token(confirm_token, "delete_message", mid)
        if denied:
            return denied
    except Exception as exc:
        return gc.err(str(exc), code="needs_confirm_token")

    res = _graph_request("DELETE", f"me/messages/{mid}")
    if not res.get("ok"):
        return res
    return gc.ok(deleted=mid, folder=_folder_segment(folder), transport="microsoft_graph")


FOLDER_LABELS = {
    "INBOX": "Boîte de réception",
    "SENT": "Envoyés",
    "DRAFTS": "Brouillons",
    "TRASH": "Corbeille",
}


def list_folders() -> dict:
    """Dossiers Graph supportés (v1.1.1)."""
    folders = [
        {"id": key, "segment": _folder_segment(key), "label": label}
        for key, label in FOLDER_LABELS.items()
    ]
    return gc.ok(folders=folders, transport="microsoft_graph")


def mark_read(message_id: str, is_read: bool = True) -> dict:
    """Marque un message lu / non lu (PATCH)."""
    mid = (message_id or "").strip()
    if not mid:
        return gc.err("id message requis", code="invalid_id")
    res = _graph_request("PATCH", f"me/messages/{mid}", json_body={"isRead": bool(is_read)})
    if not res.get("ok"):
        return res
    return gc.ok(message_id=mid, is_read=bool(is_read), transport="microsoft_graph")


def unread_count(folder: str = "INBOX") -> dict:
    """Nombre de messages non lus dans un dossier."""
    seg = _folder_segment(folder)
    res = _graph_request(
        "GET",
        f"me/mailFolders/{seg}",
        params={"$select": "displayName,unreadItemCount,totalItemCount"},
    )
    if not res.get("ok"):
        return res
    data = res.get("data") or {}
    return gc.ok(
        folder=seg,
        unread=int(data.get("unreadItemCount") or 0),
        total=int(data.get("totalItemCount") or 0),
        transport="microsoft_graph",
    )


def search_messages(query: str, limit: int = 15) -> dict:
    """Recherche OData $search dans la boîte."""
    q = (query or "").strip()
    if not q:
        return gc.err("requête de recherche vide", code="invalid_query")
    lim = max(1, min(int(limit or 15), 50))
    res = _graph_request(
        "GET",
        "me/messages",
        params={"$search": f'"{q}"', "$top": lim, "$select": _LIST_SELECT},
        extra_headers={"ConsistencyLevel": "eventual"},
    )
    if not res.get("ok"):
        return res
    data = res.get("data") or {}
    items = [_normalize_list_item(m) for m in (data.get("value") or []) if isinstance(m, dict)]
    return gc.ok(messages=items, count=len(items), query=q, transport="microsoft_graph")


def reply_message(message_id: str, body: str, confirm_token: str | None = None) -> dict:
    """Répond à un message (Trust=0)."""
    mid = (message_id or "").strip()
    if not mid:
        return gc.err("id message requis", code="invalid_id")
    try:
        from core.confirm_tokens import require_token

        denied = require_token(confirm_token, "confirm_send", mid)
        if denied:
            return denied
    except Exception as exc:
        return gc.err(str(exc), code="needs_confirm_token")
    res = _graph_request(
        "POST",
        f"me/messages/{mid}/reply",
        json_body={"comment": body or ""},
    )
    if not res.get("ok"):
        return res
    return gc.ok(replied_to=mid, transport="microsoft_graph")


def forward_message(
    message_id: str,
    to: str,
    comment: str = "",
    confirm_token: str | None = None,
) -> dict:
    """Transfère un message (Trust=0)."""
    mid = (message_id or "").strip()
    to = (to or "").strip()
    if not mid:
        return gc.err("id message requis", code="invalid_id")
    if not _validate_email(to):
        return gc.err("adresse destinataire invalide", code="invalid_recipient")
    try:
        from core.confirm_tokens import require_token

        denied = require_token(confirm_token, "confirm_send", f"fwd:{mid}:{to}")
        if denied:
            return denied
    except Exception as exc:
        return gc.err(str(exc), code="needs_confirm_token")
    res = _graph_request(
        "POST",
        f"me/messages/{mid}/forward",
        json_body={
            "comment": comment or "",
            "toRecipients": [{"emailAddress": {"address": to}}],
        },
    )
    if not res.get("ok"):
        return res
    return gc.ok(forwarded_to=to, message_id=mid, transport="microsoft_graph")


def list_attachments(message_id: str) -> dict:
    """Liste les pièces jointes d'un message."""
    mid = (message_id or "").strip()
    if not mid:
        return gc.err("id message requis", code="invalid_id")
    res = _graph_request("GET", f"me/messages/{mid}/attachments", params={"$top": 25})
    if not res.get("ok"):
        return res
    data = res.get("data") or {}
    items = []
    for att in data.get("value") or []:
        if not isinstance(att, dict):
            continue
        items.append({
            "id": att.get("id", ""),
            "name": att.get("name") or "piece_jointe",
            "size": att.get("size") or 0,
            "content_type": att.get("contentType") or "",
        })
    return gc.ok(attachments=items, count=len(items), message_id=mid, transport="microsoft_graph")


def list_graph_drafts(limit: int = 20) -> dict:
    """Brouillons sur le serveur Graph."""
    return list_messages(limit=limit, folder="DRAFTS")


def sync_graph_drafts_to_local() -> dict:
    """Synchronise les brouillons Graph vers _DRAFTS locaux (miroir lecture)."""
    res = list_graph_drafts(limit=30)
    if not res.get("ok"):
        return res
    try:
        import email_client as ec
    except Exception as exc:
        return gc.err(f"email_client : {exc}", code="deps_missing")
    imported = 0
    for msg in res.get("messages") or []:
        if not isinstance(msg, dict):
            continue
        gid = msg.get("id")
        if not gid:
            continue
        local_key = f"graph_{gid}"
        if local_key in ec._DRAFTS:
            continue
        detail = get_message(str(gid))
        if not detail.get("ok"):
            continue
        ec._DRAFTS[local_key] = {
            "to": detail.get("to") or "",
            "subject": detail.get("subject") or "",
            "body": detail.get("body") or msg.get("preview") or "",
            "graph_id": gid,
        }
        imported += 1
    return gc.ok(imported=imported, total_local=len(ec._DRAFTS), transport="microsoft_graph")


def build_send_payload(
    to: str,
    subject: str,
    body: str,
    attachments: list[dict] | None = None,
) -> dict:
    """Construit le JSON sendMail Graph."""
    payload = {
        "message": {
            "subject": subject,
            "body": {"contentType": "Text", "content": body},
            "toRecipients": [{"emailAddress": {"address": to.strip()}}],
        },
        "saveToSentItems": True,
    }
    if attachments:
        payload["message"]["attachments"] = attachments
    return payload


def _post_send_mail(access_token: str, payload: dict, *, retry_on_401: bool = True) -> dict:
    if not _requests_ok():
        return gc.err("requests indisponible", code="deps_missing")
    try:
        import requests
        from oauth_qr import refresh_access_token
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
        ref = refresh_access_token(_PROVIDER)
        if ref.get("ok") and ref.get("access_token"):
            return _post_send_mail(ref["access_token"], payload, retry_on_401=False)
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
    attachments: list[dict] | None = None,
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

    blocked = _graph_ready()
    if blocked:
        return blocked

    try:
        from oauth_qr import get_access_token
    except Exception as exc:
        return gc.err(f"oauth_qr indisponible : {exc}", code="oauth_missing")

    token = get_access_token(_PROVIDER)
    if not token:
        return gc.err("token Microsoft indisponible", code="token_expired")

    payload = build_send_payload(to, subject, body, attachments=attachments)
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
