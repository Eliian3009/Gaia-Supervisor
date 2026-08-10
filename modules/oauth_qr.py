"""
oauth_qr.py - Connexion OAuth2 par QR (Google / Microsoft) pour Gaia.
Trust=0 : tes identifiants ne touchent JAMAIS Gaia. On affiche un QR
vers l'URL d'auth du fournisseur ; tu valides sur ton tel ; Gaia recupere
un token via device-code flow (polling) et le stocke CHIFFRE.

Flow :
  1. start(provider) -> genere auth URL + QR (PNG base64) + device_code state
  2. poll(state) -> si autorise, echange device_code contre access/refresh token
  3. token stocke CHIFFRE (keyring / DPAPI / AES) — jamais plaintext

client_id : a renseigner dans config/oauth.json
  {"google": "...", "microsoft": "..."}

Requirements : segno (QR), requests.
"""
import os, json, time, base64, threading, sys
from pathlib import Path

import gaia_common as gc

BASE_GAIA = gc.GAIA_BASE
CONF_DIR = BASE_GAIA / "config"
OAUTH_CONF = CONF_DIR / "oauth.json"
TOKEN_FILE = CONF_DIR / "oauth_tokens.json"
KEY_FILE = BASE_GAIA / ".oauth_key"

# Endpoints par fournisseur (device authorization grant)
PROVIDERS = {
    "google": {
        "auth": "https://accounts.google.com/o/oauth2/v2/auth",
        "token": "https://oauth2.googleapis.com/token",
        "scope": "https://www.googleapis.com/auth/gmail.readonly "
                 "https://www.googleapis.com/auth/gmail.send "
                 "https://www.googleapis.com/auth/gmail.labels "
                 "https://www.googleapis.com/auth/calendar",
        "redirect": f"http://127.0.0.1:{gc.cfg('server_port')}/oauth/callback",
    },
    "microsoft": {
        "auth": "https://login.microsoftonline.com/common/oauth2/v2.0/authorize",
        "token": "https://login.microsoftonline.com/common/oauth2/v2.0/token",
        "scope": (
            "https://graph.microsoft.com/Mail.Send "
            "https://graph.microsoft.com/Mail.ReadWrite "
            "https://graph.microsoft.com/User.Read "
            "offline_access"
        ),
        "redirect": f"http://127.0.0.1:{gc.cfg('server_port')}/oauth/callback",
    },
}

# etat des sessions en cours (memoire, pas disque)
_SESSIONS = {}
_SESS_LOCK = threading.Lock()

try:
    import segno
    SEGNO_OK = True
except Exception:
    SEGNO_OK = False

try:
    import requests
    REQ_OK = True
except Exception:
    REQ_OK = False


def _load_client_ids():
    if OAUTH_CONF.exists():
        try:
            return json.loads(OAUTH_CONF.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def _qr_png(url: str) -> str:
    """Retourne le QR en data-URI PNG base64 (ou '' si segno absent)."""
    if not SEGNO_OK:
        return ""
    import io
    buf = io.BytesIO()
    segno.make(url, micro=False).save(buf, kind="png", scale=4, border=2)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return "data:image/png;base64," + b64


def _gen_pkce():
    """Genere code_verifier + code_challenge (S256) pour PKCE."""
    import hashlib, base64 as _b64
    verifier = _b64.urlsafe_b64encode(os.urandom(32)).decode().rstrip("=")
    chal = _b64.urlsafe_b64encode(
        hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    return verifier, chal


def start(provider: str):
    """Genere URL d'auth + QR + etat de session. Retourne dict.
    Google: authorization-code + PKCE (flux desktop officiel).
    Microsoft: device-code flow."""
    if provider not in PROVIDERS:
        return {"ok": False, "error": "fournisseur inconnu"}
    p = PROVIDERS[provider]
    cids = _load_client_ids()
    cid = (cids.get(provider) or "").strip()
    if not cid:
        return {"ok": False, "error": f"client_id {provider} manquant dans oauth.json"}
    if not REQ_OK:
        return {"ok": False, "error": "requests indisponible"}
    state = base64.urlsafe_b64encode(os.urandom(12)).decode()[:16]
    try:
        if provider == "google":
            verifier, chal = _gen_pkce()
            auth_url = (f"{p['auth']}?client_id={cid}&redirect_uri={p['redirect']}"
                        f"&response_type=code&scope={p['scope']}"
                        f"&code_challenge={chal}&code_challenge_method=S256"
                        f"&state={state}")
            with _SESS_LOCK:
                _SESSIONS[state] = {"provider": provider, "verifier": verifier,
                                    "expires": time.time() + 600, "done": False}
            return {"ok": True, "state": state, "verification_url": auth_url,
                    "qr": _qr_png(auth_url), "provider": provider}
        else:
            # Microsoft device-code
            r = requests.post(p["token"].replace("/token", "/devicecode"),
                              data={"client_id": cid, "scope": p["scope"]}, timeout=15)
            d = r.json()
            if "error" in d:
                return {"ok": False, "error": d["error"]}
            vurl = d.get("verification_url") or d.get("verification_uri") or p["auth"]
            ucode = d.get("user_code") or d.get("user_code", "")
            qr_url = f"{vurl}?user_code={ucode}" if ucode else vurl
            with _SESS_LOCK:
                _SESSIONS[state] = {"provider": provider, "device_code": d.get("device_code"),
                                    "interval": int(d.get("interval", 5)),
                                    "expires": time.time() + int(d.get("expires_in", 600)),
                                    "done": False}
            return {"ok": True, "state": state, "verification_url": vurl,
                    "user_code": ucode, "qr": _qr_png(qr_url), "provider": provider}
    except Exception as e:
        return {"ok": False, "error": f"échec auth : {str(e)[:120]}"}


def poll(state: str):
    """Verifie si l'utilisateur a autorise (Microsoft device-code).
    Google utilise exchange_code() via le callback HTTP, pas poll."""
    with _SESS_LOCK:
        s = _SESSIONS.get(state)
    if not s:
        return {"ok": False, "error": "session inconnue"}
    if s.get("done"):
        return {"ok": True, "authorized": True}
    if time.time() > s["expires"]:
        return {"ok": False, "error": "delai depasse"}
    if s["provider"] == "google":
        # Google: le code arrive via /oauth/callback, pas polling
        return {"ok": True, "authorized": False, "waiting": "callback"}
    p = PROVIDERS[s["provider"]]
    cids = _load_client_ids()
    cid = cids.get(s["provider"], "")
    try:
        r = requests.post(p["token"], data={
            "client_id": cid, "device_code": s["device_code"],
            "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
        }, timeout=15)
        d = r.json()
        if d.get("error") in ("authorization_pending", "slow_down"):
            return {"ok": True, "authorized": False}
        if "access_token" in d:
            try:
                _store_token(s["provider"], d)
            except Exception as e:
                return {"ok": False, "error": f"store token: {str(e)[:120]}", "code": "secret_store_fail"}
            with _SESS_LOCK:
                s["done"] = True
            return {"ok": True, "authorized": True}
        return {"ok": False, "error": d.get("error", "échec")}
    except Exception as e:
        return {"ok": False, "error": f"poll: {str(e)[:120]}"}


def exchange_code(state: str, code: str):
    """Google: echange le code d'auth contre un token (PKCE)."""
    with _SESS_LOCK:
        s = _SESSIONS.get(state)
    if not s or s["provider"] != "google":
        return {"ok": False, "error": "session google inconnue"}
    p = PROVIDERS["google"]
    cids = _load_client_ids()
    cid = cids.get("google", "")
    try:
        r = requests.post(p["token"], data={
            "client_id": cid, "code": code, "redirect_uri": p["redirect"],
            "grant_type": "authorization_code",
            "code_verifier": s["verifier"],
        }, timeout=15)
        d = r.json()
        if "access_token" in d:
            try:
                _store_token("google", d)
            except Exception as e:
                return {"ok": False, "error": f"store token: {str(e)[:120]}", "code": "secret_store_fail"}
            with _SESS_LOCK:
                s["done"] = True
            return {"ok": True, "authorized": True}
        return {"ok": False, "error": d.get("error", "échec")}
    except Exception as e:
        return {"ok": False, "error": f"exchange: {str(e)[:120]}"}


def _store_token(provider, tok):
    """Stocke le token chiffré. Jamais de plaintext — fail closed Trust=0."""
    if isinstance(tok, dict):
        tok = dict(tok)
        if "obtained_at" not in tok:
            tok["obtained_at"] = time.time()
    TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    # 1) Prefer Windows DPAPI via keyring / win32crypt
    try:
        import keyring

        keyring.set_password("gaia-oauth", provider, json.dumps(tok))
        # marker file without secrets
        marker = {"provider": provider, "backend": "keyring", "ts": time.time()}
        TOKEN_FILE.write_text(json.dumps({provider: marker}, ensure_ascii=False), encoding="utf-8")
        return True
    except Exception:
        pass
    try:
        if sys.platform.startswith("win"):
            import win32crypt  # type: ignore

            blob = win32crypt.CryptProtectData(json.dumps(tok).encode("utf-8"), None, None, None, None, 0)
            enc_b64 = base64.b64encode(blob).decode("ascii")
            TOKEN_FILE.write_text(
                json.dumps({provider: {"backend": "dpapi", "blob": enc_b64}}, ensure_ascii=False),
                encoding="utf-8",
            )
            return True
    except Exception:
        pass
    # 2) Reuse email_client AES if available
    try:
        import email_client as ec

        enc = ec.encrypt(json.dumps(tok))
        TOKEN_FILE.write_text(
            json.dumps({provider: {"backend": "email_aes", "blob": enc}}, ensure_ascii=False),
            encoding="utf-8",
        )
        return True
    except Exception as e:
        # Fail closed — never write plaintext tokens to disk.
        raise RuntimeError(f"oauth store refuse plaintext: {e}") from e


def has_token(provider: str) -> bool:
    if not TOKEN_FILE.exists():
        return False
    try:
        d = json.loads(TOKEN_FILE.read_text(encoding="utf-8"))
        return provider in d
    except Exception:
        return False


def is_configured(provider: str) -> bool:
    if provider not in PROVIDERS:
        return False
    cids = _load_client_ids()
    return bool((cids.get(provider) or "").strip())


def oauth_ui_enabled() -> bool:
    """Feature flag v1.1 — panneau OAuth actif (sinon lecture seule)."""
    flag = os.environ.get("GAIA_OAUTH_UI", "").strip().lower()
    if flag in ("1", "true", "yes", "on"):
        return True
    try:
        return bool(gc.cfg("oauth_ui_enabled", False))
    except Exception:
        return False


def status() -> dict:
    """État OAuth sans exposer les tokens."""
    providers = {}
    for name in PROVIDERS:
        providers[name] = {
            "configured": is_configured(name),
            "connected": has_token(name),
        }
    return {
        "ok": True,
        "providers": providers,
        "deps": {"segno": SEGNO_OK, "requests": REQ_OK},
        "config_path": str(OAUTH_CONF),
        "ui_enabled": oauth_ui_enabled(),
    }


def load_token(provider: str) -> dict | None:
    """Charge un token OAuth (usage interne v1.1). Ne jamais afficher ni logger."""
    if provider not in PROVIDERS or not has_token(provider):
        return None
    try:
        import keyring

        raw = keyring.get_password("gaia-oauth", provider)
        if raw:
            return json.loads(raw)
    except Exception:
        pass
    if not TOKEN_FILE.exists():
        return None
    try:
        meta = json.loads(TOKEN_FILE.read_text(encoding="utf-8")).get(provider) or {}
        backend = meta.get("backend")
        if backend == "dpapi" and sys.platform.startswith("win"):
            import win32crypt  # type: ignore

            blob = base64.b64decode(meta["blob"])
            plain, _ = win32crypt.CryptUnprotectData(blob, None, None, None, None, 0)
            return json.loads(plain.decode("utf-8"))
        if backend == "email_aes":
            import email_client as ec

            plain = ec._decrypt(meta["blob"])
            return json.loads(plain)
    except Exception:
        return None
    return None


def revoke(provider: str) -> dict:
    """Révoque le token local (Trust=0 — pas d'appel réseau)."""
    if provider not in PROVIDERS:
        return {"ok": False, "error": "fournisseur inconnu"}
    try:
        import keyring

        try:
            keyring.delete_password("gaia-oauth", provider)
        except Exception:
            pass
    except Exception:
        pass
    if TOKEN_FILE.exists():
        try:
            data = json.loads(TOKEN_FILE.read_text(encoding="utf-8"))
            if provider in data:
                del data[provider]
                if data:
                    TOKEN_FILE.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
                else:
                    TOKEN_FILE.unlink(missing_ok=True)
        except Exception:
            pass
    with _SESS_LOCK:
        stale = [k for k, v in _SESSIONS.items() if v.get("provider") == provider]
        for key in stale:
            del _SESSIONS[key]
    return {"ok": True, "revoked": provider}


def refresh_access_token(provider: str) -> dict:
    """Rafraîchit access_token via refresh_token (Microsoft Graph / Google)."""
    if provider not in PROVIDERS:
        return {"ok": False, "error": "fournisseur inconnu"}
    if not REQ_OK:
        return {"ok": False, "error": "requests indisponible"}
    tok = load_token(provider)
    if not tok:
        return {"ok": False, "error": "token absent"}
    refresh = tok.get("refresh_token")
    if not refresh:
        return {"ok": False, "error": "refresh_token absent", "code": "reauth_required"}
    p = PROVIDERS[provider]
    cids = _load_client_ids()
    cid = (cids.get(provider) or "").strip()
    if not cid:
        return {"ok": False, "error": f"client_id {provider} manquant"}
    try:
        r = requests.post(
            p["token"],
            data={
                "client_id": cid,
                "grant_type": "refresh_token",
                "refresh_token": refresh,
                "scope": p["scope"],
            },
            timeout=15,
        )
        d = r.json()
        if "access_token" not in d:
            err = d.get("error_description") or d.get("error") or "échec refresh"
            return {"ok": False, "error": str(err)[:160], "code": "refresh_failed"}
        merged = dict(tok)
        merged.update(d)
        if "refresh_token" not in d and refresh:
            merged["refresh_token"] = refresh
        _store_token(provider, merged)
        return {"ok": True, "access_token": d["access_token"]}
    except Exception as e:
        return {"ok": False, "error": f"refresh: {str(e)[:120]}"}


def get_access_token(provider: str, *, allow_refresh: bool = True) -> str | None:
    """Retourne un access_token utilisable (refresh proactif si proche expiration)."""
    tok = load_token(provider)
    if not tok:
        return None
    access = tok.get("access_token")
    if not access:
        if allow_refresh:
            ref = refresh_access_token(provider)
            if ref.get("ok"):
                return ref.get("access_token")
        return None
    obtained = float(tok.get("obtained_at") or tok.get("ts") or 0)
    expires_in = int(tok.get("expires_in") or 3600)
    if obtained and time.time() > obtained + max(expires_in - 120, 0):
        if allow_refresh:
            ref = refresh_access_token(provider)
            if ref.get("ok"):
                return ref.get("access_token")
        return None
    return access
