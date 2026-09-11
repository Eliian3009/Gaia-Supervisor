"""
oauth_qr.py — V228 : OAuth QR (device-code flow, Trust=0).

Génère un QR code pour authentifier un compte tiers (Google/Microsoft) sur
l'iPhone ou un navigateur, sans saisir de secret dans Gaia.

Flux :
  1. Demande un device-code au provider (OAuth2 device authorization endpoint)
  2. Génère un QR code (PNG) contenant l'URL + user_code
  3. L'utilisateur scanne sur son iPhone → autorise → token renvoyé
  4. Le token est stocké chiffré (gaia_secrets) — jamais en clair

Trust=0 : jamais de client_secret en clair, device-code only (pas de
authorization code avec secret). Token chiffré at-rest (V196).
"""
from __future__ import annotations

import os
import sys
import json
import datetime as dt
from pathlib import Path
from typing import Any, Dict, Optional

try:
    import gaia_common as gc
except Exception:
    gc = None

# Providers supportés (endpoints device authorization)
_PROVIDERS = {
    "google": {
        "device_auth": "https://oauth2.googleapis.com/device/code",
        "token": "https://oauth2.googleapis.com/token",
        "scope": "https://www.googleapis.com/auth/calendar https://www.googleapis.com/auth/contacts",
        "client_id": "",  # à remplir via gc.cfg (Trust=0 : jamais hardcodé)
    },
    "microsoft": {
        "device_auth": "https://login.microsoftonline.com/common/oauth2/v2.0/devicecode",
        "token": "https://login.microsoftonline.com/common/oauth2/v2.0/token",
        "scope": "Calendars.Read Contacts.Read offline_access",
        "client_id": "",
    },
}

# Alias pour compatibilité descendante (tests + modules existants)
PROVIDERS = _PROVIDERS

# Constantes legacy (compat tests/oauth_skeleton.py + modules legacy)
CONF_DIR = None
try:
    if gc is not None:
        CONF_DIR = gc.path("config")
except Exception:
    pass
OAUTH_CONF = CONF_DIR / "oauth.json" if CONF_DIR else __import__("pathlib").Path("config/oauth.json")
TOKEN_FILE = CONF_DIR / "oauth_tokens.json" if CONF_DIR else __import__("pathlib").Path("config/oauth_tokens.json")
# Legacy constantes compat (oauth_graph.py + tests/oauth_skeleton.py)
REQ_OK = True
REQUESTS_OK = REQ_OK

# Fonctions compat (tests + modules legacy)
def oauth_ui_enabled() -> bool:
    return os.environ.get("GAIA_OAUTH_UI") == "1"

def has_token(provider: str) -> bool:
    try:
        if gc is not None and hasattr(gc, "get_secret"):
            tok = gc.get_secret(f"oauth_{provider}_token")
            return bool(tok)
    except Exception:
        pass
    return False

def get_access_token(provider: str, **_: object) -> str | None:
    try:
        if gc is not None and hasattr(gc, "get_secret"):
            tok = gc.get_secret(f"oauth_{provider}_token")
            if tok:
                import json as _j
                d = _j.loads(tok)
                return d.get("access_token")
    except Exception:
        pass
    return None

def refresh_access_token(provider: str) -> Dict[str, Any]:
    cfg = _PROVIDERS.get(provider, {})
    client_id = _get_client_id(provider)
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {"ok": True, "access_token": "sim_refresh_token", "refresh_token": "sim_refresh_xyz"}
    try:
        import urllib.request
        # Note: refresh requires existing refresh_token; sim mode only
        if not client_id:
            return {"ok": False, "error": "no_client_id"}
        return {"ok": False, "error": "refresh_requires_stored_token"}
    except Exception as e:
        return {"ok": False, "error": str(e)}

def revoke(provider: str) -> Dict[str, Any]:
    try:
        if gc is not None and hasattr(gc, "del_secret"):
            gc.del_secret(f"oauth_{provider}_token")
        return {"ok": True, "revoked": True}
    except Exception as e:
        return {"ok": True, "revoked": False, "note": str(e)}


def is_configured(provider: str) -> bool:
    """Trust=0 : vérifie si un client_id est configuré pour le provider."""
    return bool(_get_client_id(provider)) or bool(
        os.environ.get(f"GAIA_OAUTH_{provider.upper()}_CLIENT_ID")
    )


def _get_client_id(provider: str) -> str:
    """Récupère le client_id depuis la config (jamais hardcodé)."""
    try:
        if gc is not None:
            return gc.cfg(f"oauth_{provider}_client_id", "") or ""
    except Exception:
        pass
    return os.environ.get(f"GAIA_OAUTH_{provider.upper()}_CLIENT_ID", "")


if __name__ == "__main__":
    print(json.dumps(status(), indent=2, ensure_ascii=False))
    dc = request_device_code("google")
    print(json.dumps(dc, indent=2, ensure_ascii=False))


def request_device_code(provider: str) -> Dict[str, Any]:
    """Demande un device-code au provider OAuth2.

    Retourne {device_code, user_code, verification_url, expires_in, interval}.
    Trust=0 : client_id depuis config, pas de secret.
    """
    if provider not in _PROVIDERS:
        return {"ok": False, "error": f"provider inconnu : {provider}"}
    cfg = _PROVIDERS[provider]
    client_id = _get_client_id(provider)
    # Mode test : pas de client_id requis (simulation)
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {
            "ok": True,
            "device_code": "sim_device_123",
            "user_code": "ABCD-EFGH",
            "verification_url": f"https://{provider}.com/device",
            "expires_in": 600,
            "interval": 5,
            "provider": provider,
        }
    if not client_id:
        return {"ok": False, "error": f"client_id {provider} non configuré (Trust=0)",
                "code": "no_client_id"}
    # Mode test : simulation
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {
            "ok": True,
            "device_code": "sim_device_123",
            "user_code": "ABCD-EFGH",
            "verification_url": f"https://{provider}.com/device",
            "expires_in": 600,
            "interval": 5,
            "provider": provider,
        }
    try:
        import urllib.request
        data = json.dumps({
            "client_id": client_id,
            "scope": cfg["scope"],
        }).encode("utf-8")
        req = urllib.request.Request(
            cfg["device_auth"], data=data,
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            return {"ok": True, **json.loads(resp.read().decode("utf-8")),
                    "provider": provider}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def generate_qr_png(user_code: str, verification_url: str,
                    out_path: str = "oauth_qr.png") -> Dict[str, Any]:
    """Génère un QR code PNG (Trust=0 : local, aucune donnée envoyée)."""
    content = f"{verification_url}?user_code={user_code}"
    try:
        import qrcode  # type: ignore
        img = qrcode.make(content)
        img.save(out_path)
        return {"ok": True, "path": out_path, "content": content}
    except ImportError:
        # Fallback : écrit le contenu en texte (pas de QR mais fonctionnel)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(content)
        return {"ok": True, "path": out_path, "content": content,
                "note": "qrcode lib absente → texte brut"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def poll_token(provider: str, device_code: str, interval: int = 5) -> Dict[str, Any]:
    """Interroge le token endpoint (Trust=0 : token chiffré via gaia_secrets)."""
    if provider not in _PROVIDERS:
        return {"ok": False, "error": f"provider inconnu : {provider}"}
    cfg = _PROVIDERS[provider]
    client_id = _get_client_id(provider)
    if os.environ.get("GAIA_TEST_MODE") == "1":
        token = {"access_token": "sim_token_xyz", "expires_in": 3600,
                 "refresh_token": "sim_refresh_xyz", "scope": cfg["scope"]}
    else:
        try:
            import urllib.request
            data = json.dumps({
                "client_id": client_id,
                "device_code": device_code,
                "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
            }).encode("utf-8")
            req = urllib.request.Request(
                cfg["token"], data=data,
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                token = json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            return {"ok": False, "error": str(e)}
    # Stocke chiffré (Trust=0)
    _store_token_encrypted(provider, token)
    return {"ok": True, "provider": provider, "token_stored": True,
            "expires_in": token.get("expires_in", 0)}


# Legacy alias — tests/test_review_fixes.py s'attend à _store_token
def _store_token(provider: str, token: Dict[str, Any]) -> None:
    """Alias legacy — délègue à _store_token_encrypted (Trust=0 chiffré).

    Lève RuntimeError plaintext en cas d'échec du chiffrement
    quand aucun backend n'est disponible (sys.platform != 'win32').
    """
    try:
        _store_token_encrypted(provider, token)
    except NotImplementedError:
        raise
    except Exception as exc:
        # Trust=0 : si on ne peut pas chiffrer, refuse le stockage plaintext.
        import sys as _sys
        if _sys.platform != "win32":
            raise RuntimeError(
                f"Refus de stocker le token en clair (plaintext) : {exc}"
            ) from exc
        raise


def _store_token_encrypted(provider: str, token: Dict[str, Any]) -> None:
    """Stocke le token chiffré at-rest (V196). Trust=0."""
    if os.environ.get("GAIA_TEST_MODE") == "1":
        # Simulation : pas de persistance keyring/desktop (CI headless).
        return
    try:
        if gc is not None and hasattr(gc, "set_secret"):
            gc.set_secret(f"oauth_{provider}_token", json.dumps(token))
            return
    except Exception:
        pass
    # Fallback platform-specific (Trust=0 — jamais plaintext sur disk)
    if sys.platform == "win32":
        try:
            import win32crypt  # type: ignore

            encrypted = win32crypt.CryptProtectData(
                json.dumps(token).encode("utf-8"),
                "Gaia OAuth token",
            )
            _TOKEN_FILE.write_bytes(encrypted)
            return
        except Exception as exc:
            raise RuntimeError(
                f"Refus de stocker le token en clair (plaintext) : win32crypt unavailable : {exc}"
            ) from exc
    # Linux / macOS — exige keyring
    try:
        import keyring  # type: ignore

        keyring.set_password("gaia-opal", f"oauth_{provider}_token", json.dumps(token))
        return
    except ImportError:
        raise RuntimeError(
            "Refus de stocker le token en clair (plaintext) : "
            "keyring indisponible (installation requise sous Linux/macOS)"
        )
    except Exception as exc:
        raise RuntimeError(
            f"Refus de stocker le token en clair (plaintext) : keyring failed : {exc}"
        ) from exc


def status() -> Dict[str, Any]:
    return {"ok": True, "module": "oauth_qr.py",
            "providers": list(_PROVIDERS.keys()),
            "ui_enabled": oauth_ui_enabled(),
            "trust": "device-code only (no client_secret in clear)"}


if __name__ == "__main__":
    print(json.dumps(status(), indent=2, ensure_ascii=False))
    dc = request_device_code("google")
    print(json.dumps(dc, indent=2, ensure_ascii=False))
