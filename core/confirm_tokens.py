"""HMAC short-lived confirmation tokens (Trust=0 force / confirm_send)."""
from __future__ import annotations

import hashlib
import hmac
import os
import time
from typing import Optional

# Secret process-wide via env (évite double-import core vs flat = secrets différents).
if not os.environ.get("GAIA_CONFIRM_SECRET"):
    os.environ["GAIA_CONFIRM_SECRET"] = hashlib.sha256(
        b"gaia-confirm-local-trust0"
    ).hexdigest()
_SECRET = os.environ["GAIA_CONFIRM_SECRET"].encode("utf-8")
_TTL_SEC = int(os.environ.get("GAIA_CONFIRM_TTL", "300"))  # 5 minutes


def issue_token(action: str, resource_id: str = "") -> str:
    """Émet un jeton HMAC pour une action (force wifi, confirm_send, …)."""
    exp = int(time.time()) + _TTL_SEC
    payload = f"{action}|{resource_id}|{exp}"
    sig = hmac.new(_SECRET, payload.encode("utf-8"), hashlib.sha256).hexdigest()[:24]
    return f"{exp}.{sig}"


def verify_token(token: Optional[str], action: str, resource_id: str = "") -> bool:
    """Vérifie jeton + TTL. False si absent/expiré/invalide."""
    if not token or not isinstance(token, str) or "." not in token:
        return False
    try:
        exp_s, sig = token.split(".", 1)
        exp = int(exp_s)
    except Exception:
        return False
    if time.time() > exp:
        return False
    payload = f"{action}|{resource_id}|{exp}"
    expected = hmac.new(_SECRET, payload.encode("utf-8"), hashlib.sha256).hexdigest()[:24]
    return hmac.compare_digest(expected, sig)


def require_token(token: Optional[str], action: str, resource_id: str = "") -> Optional[dict]:
    """Retourne un dict erreur norme Gaia si le jeton est invalide, sinon None."""
    if verify_token(token, action, resource_id):
        return None
    return {
        "ok": False,
        "error": "confirmation humaine requise (jeton manquant ou expire)",
        "code": "needs_confirm_token",
        "needs_confirm": True,
        "action": action,
        "resource_id": resource_id,
    }
