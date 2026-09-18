"""HMAC short-lived confirmation tokens (Trust=0 force / confirm_send).

Tokens are single-use and must be issued ONLY after a real UI consent dialog.
Never auto-issue a token inside a denial response (that would bypass Trust=0).
"""
from __future__ import annotations

import hashlib
import hmac
import os
import threading
import time
from collections import OrderedDict
from typing import Optional

# NOTE (Volume 47) : on utilise os.urandom et NON le module stdlib `secrets` :
# core/gaia_secrets.py (coffre-fort de secrets Gaia) est importe via sys.path et
# masque le module standard. os.urandom(32).hex() == secrets.token_hex(32)
# (meme CSPRNG), sans collision de nom de module.
# Secret process-wide via env (évite double-import core vs flat = secrets différents).
if not os.environ.get("GAIA_CONFIRM_SECRET"):
    os.environ["GAIA_CONFIRM_SECRET"] = os.urandom(32).hex()
_SECRET = os.environ["GAIA_CONFIRM_SECRET"].encode("utf-8")
_TTL_SEC = int(os.environ.get("GAIA_CONFIRM_TTL", "300"))  # 5 minutes
_USED: "OrderedDict[str, float]" = OrderedDict()
_LOCK = threading.Lock()


def issue_token(action: str, resource_id: str = "") -> str:
    """Émet un jeton HMAC pour une action (force wifi, confirm_send, …).

    À appeler UNIQUEMENT après confirmation UI (QMessageBox Yes).
    """
    exp = int(time.time()) + _TTL_SEC
    nonce = os.urandom(8).hex()
    payload = f"{action}|{resource_id}|{exp}|{nonce}"
    sig = hmac.new(_SECRET, payload.encode("utf-8"), hashlib.sha256).hexdigest()[:24]
    return f"{exp}.{nonce}.{sig}"


def verify_token(token: Optional[str], action: str, resource_id: str = "") -> bool:
    """Vérifie jeton + TTL + single-use. False si absent/expiré/invalide/déjà utilisé."""
    if not token or not isinstance(token, str):
        return False
    parts = token.split(".")
    # New format: exp.nonce.sig  | legacy: exp.sig
    if len(parts) == 3:
        exp_s, nonce, sig = parts
        try:
            exp = int(exp_s)
        except Exception:
            return False
        if time.time() > exp:
            return False
        payload = f"{action}|{resource_id}|{exp}|{nonce}"
        expected = hmac.new(_SECRET, payload.encode("utf-8"), hashlib.sha256).hexdigest()[:24]
        if not hmac.compare_digest(expected, sig):
            return False
        with _LOCK:
            if token in _USED:
                return False
            _USED[token] = time.time()
            while len(_USED) > 500:
                _USED.popitem(last=False)
        return True
    if len(parts) == 2:
        # Legacy tokens (pre-nonce): accept once then consume
        try:
            exp_s, sig = parts
            exp = int(exp_s)
        except Exception:
            return False
        if time.time() > exp:
            return False
        payload = f"{action}|{resource_id}|{exp}"
        expected = hmac.new(_SECRET, payload.encode("utf-8"), hashlib.sha256).hexdigest()[:24]
        if not hmac.compare_digest(expected, sig):
            return False
        with _LOCK:
            if token in _USED:
                return False
            _USED[token] = time.time()
            while len(_USED) > 500:
                _USED.popitem(last=False)
        return True
    return False


def require_token(token: Optional[str], action: str, resource_id: str = "") -> Optional[dict]:
    """Retourne un dict erreur norme Gaia si le jeton est invalide, sinon None."""
    if verify_token(token, action, resource_id):
        return None
    return {
        "ok": False,
        "error": "confirmation humaine requise (jeton manquant, expiré ou déjà utilisé)",
        "code": "needs_confirm_token",
        "needs_confirm": True,
        "action": action,
        "resource_id": resource_id,
    }
