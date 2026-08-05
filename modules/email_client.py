"""
email_client.py - Gestionnaire de messagerie LOCAL (Gmail) pour Gaia.
100% offline-control : tes identifiants (app password) sont chiffres AES-GCM
dans gc.cfg("base") / GAIA_BASE et JAMAIS en clair, JAMAIS dans le repo.

CONTRAT DE CONFIANCE (Trust=0) :
- Aucun envoi/suppression n'est execute sans validation humaine explicite.
- Le flux : draft() prepare -> notifie -> confirm() execute (ou cancel()).
- Setup via page web /email/setup (UI Gaia) : tu tapes tes IDs sur la page
  locale, on teste la connexion IMAP AVANT stockage, on chiffre, on oublie.
- App password Gmail (16 chars) obligatoire (pas le mot de passe principal).

Stockage : sous GAIA_BASE/config (credentials chiffres)
  { "email": "...", "salt": "<b64>", "nonce": "<b64>", "cipher": "<b64>" }
La clef AES est derivee (scrypt) d'un secret local sous GAIA_BASE.
(genere une fois, 0600, hors repo). Sans ce fichier -> impossible de lire.
"""
import os
import json
import base64
import imaplib
import smtplib
import email as emaillib
from email.mime.text import MIMEText
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

try:
    import gaia_common as gc
    BASE_GAIA = str(gc.GAIA_BASE)
except Exception:
    BASE_GAIA = str(Path(__file__).resolve().parents[1])
CONFIG_DIR = os.path.join(BASE_GAIA, "config")
EMAIL_JSON = os.path.join(CONFIG_DIR, "email.json")
KEY_FILE = os.path.join(CONFIG_DIR, ".email_key")  # secret local, 0600


def _imap_host() -> str:
    try:
        return str(gc.cfg("imap_host", "imap.gmail.com"))
    except Exception:
        return "imap.gmail.com"


def _imap_port() -> int:
    try:
        return int(gc.cfg("imap_port", 993))
    except Exception:
        return 993


def _smtp_host() -> str:
    try:
        return str(gc.cfg("smtp_host", "smtp.gmail.com"))
    except Exception:
        return "smtp.gmail.com"


def _smtp_port() -> int:
    try:
        return int(gc.cfg("smtp_port", 587))
    except Exception:
        return 587

# --- dossiers/sentinelles ---
os.makedirs(CONFIG_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# CHIFFREMENT (AES-GCM, clef derivee scrypt depuis KEY_FILE local)
# ---------------------------------------------------------------------------
def _ensure_key():
    """Cree le fichier de clef local si absent (0600). Retourne la clef brut 32o."""
    if not os.path.exists(KEY_FILE):
        key = os.urandom(32)
        with open(KEY_FILE, "wb") as f:
            os.chmod(KEY_FILE, 0o600)
            f.write(key)
    with open(KEY_FILE, "rb") as f:
        return f.read()


def _derive(salt: bytes) -> bytes:
    k = _ensure_key()
    return Scrypt(salt=salt, length=32, n=2 ** 15, r=8, p=1).derive(k)


def _encrypt(plain: str) -> dict:
    salt = os.urandom(16)
    key = _derive(salt)
    aes = AESGCM(key)
    nonce = os.urandom(12)
    ct = aes.encrypt(nonce, plain.encode("utf-8"), None)
    return {
        "salt": base64.b64encode(salt).decode(),
        "nonce": base64.b64encode(nonce).decode(),
        "cipher": base64.b64encode(ct).decode(),
    }


def _decrypt(blob: dict) -> str:
    salt = base64.b64decode(blob["salt"])
    nonce = base64.b64decode(blob["nonce"])
    ct = base64.b64decode(blob["cipher"])
    key = _derive(salt)
    aes = AESGCM(key)
    return aes.decrypt(nonce, ct, None).decode("utf-8")


def encrypt(plain: str) -> dict:
    """Alias public pour stockage OAuth (oauth_qr)."""
    return _encrypt(plain)


# ---------------------------------------------------------------------------
# SETUP (teste AVANT stockage)
# ---------------------------------------------------------------------------
def test_connection(email_addr: str, app_password: str) -> dict:
    """Teste la connexion IMAP Gmail. Retourne {ok, error?}."""
    try:
        host = _imap_host()
        port = _imap_port()
        with imaplib.IMAP4_SSL(host, port, timeout=10) as m:
            m.login(email_addr, app_password)
            m.select("INBOX")
        return {"ok": True, "imap_host": host, "imap_port": port}
    except Exception as e:
        return {"ok": False, "error": str(e)[:160]}


def save_credentials(email_addr: str, app_password: str) -> dict:
    """Teste puis stocke (chiffre) les identifiants. JAMAIS en clair."""
    t = test_connection(email_addr, app_password)
    if not t["ok"]:
        return {"ok": False, "error": t["error"]}
    blob = _encrypt(f"{email_addr}\n{app_password}")
    with open(EMAIL_JSON, "w", encoding="utf-8") as f:
        os.chmod(EMAIL_JSON, 0o600)
        json.dump(blob, f)
    return {"ok": True, "email": email_addr}


def has_credentials() -> bool:
    return os.path.exists(EMAIL_JSON)


def _load() -> tuple[str, str] | None:
    if not has_credentials():
        return None
    try:
        blob = json.load(open(EMAIL_JSON, encoding="utf-8"))
        plain = _decrypt(blob)
        lines = plain.split("\n", 1)
        return lines[0], lines[1] if len(lines) > 1 else ""
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Routage Microsoft Graph (v1.1) si OAuth actif
# ---------------------------------------------------------------------------
def _graph_mail_available() -> bool:
    try:
        from oauth_graph import graph_enabled
        from oauth_qr import has_token

        return graph_enabled() and has_token("microsoft")
    except Exception:
        return False


# ---------------------------------------------------------------------------
# LECTURE (IMAP ou Graph) - read only, aucun risque
# ---------------------------------------------------------------------------
def list_messages(limit: int = 10, folder: str = "INBOX") -> dict:
    if _graph_mail_available():
        try:
            from oauth_graph import list_messages as graph_list

            return graph_list(limit=limit, folder=folder)
        except Exception as exc:
            return {"ok": False, "error": str(exc)[:160]}
    creds = _load()
    if not creds:
        return {"ok": False, "error": "non configure"}
    try:
        host = _imap_host()
        port = _imap_port()
        with imaplib.IMAP4_SSL(host, port, timeout=15) as m:
            m.login(*creds)
            m.select(folder)
            typ, data = m.search(None, "ALL")
            ids = data[0].split() if data and data[0] else []
            ids = ids[-limit:]
            out = []
            for mid in reversed(ids):
                typ, msg = m.fetch(mid, "(RFC822)")
                if not msg or not msg[0]:
                    continue
                raw = msg[0][1]
                if isinstance(raw, bytes):
                    msg_obj = emaillib.message_from_bytes(raw)
                else:
                    msg_obj = emaillib.message_from_string(raw)
                out.append({
                    "id": mid.decode(),
                    "from": msg_obj.get("From", ""),
                    "subject": msg_obj.get("Subject", ""),
                    "date": msg_obj.get("Date", ""),
                })
            return {"ok": True, "messages": out}
    except Exception as e:
        return {"ok": False, "error": str(e)[:160]}


def get_message(message_id: str) -> dict:
    """Détail message — Graph si connecté, sinon non disponible en IMAP v1.0."""
    if _graph_mail_available():
        try:
            from oauth_graph import get_message as graph_get

            return graph_get(message_id)
        except Exception as exc:
            return {"ok": False, "error": str(exc)[:160]}
    return {"ok": False, "error": "détail message disponible via Microsoft Graph uniquement", "code": "graph_only"}


def mark_read(message_id: str, is_read: bool = True) -> dict:
    if _graph_mail_available():
        try:
            from oauth_graph import mark_read as graph_mark

            return graph_mark(message_id, is_read=is_read)
        except Exception as exc:
            return {"ok": False, "error": str(exc)[:160]}
    return {"ok": False, "error": "marquer lu/non lu : Microsoft Graph requis", "code": "graph_only"}


def unread_mail_count(folder: str = "INBOX") -> dict:
    if _graph_mail_available():
        try:
            from oauth_graph import unread_count

            return unread_count(folder=folder)
        except Exception as exc:
            return {"ok": False, "error": str(exc)[:160]}
    return {"ok": False, "error": "compteur non-lus : Microsoft Graph requis", "code": "graph_only"}


def search_messages(query: str, limit: int = 15) -> dict:
    if _graph_mail_available():
        try:
            from oauth_graph import search_messages as graph_search

            return graph_search(query, limit=limit)
        except Exception as exc:
            return {"ok": False, "error": str(exc)[:160]}
    return {"ok": False, "error": "recherche : Microsoft Graph requis", "code": "graph_only"}


# ---------------------------------------------------------------------------
# Helpers (headless — pas de dépendance PyQt6)
# ---------------------------------------------------------------------------
def extract_draft_id(res: dict) -> str | None:
    """Extrait draft_id depuis réponse draft (top-level ou nested result)."""
    if not isinstance(res, dict) or not res.get("ok"):
        return None
    draft_id = res.get("draft_id")
    nested = res.get("result")
    if not draft_id and isinstance(nested, dict):
        draft_id = nested.get("draft_id")
    if draft_id is None:
        return None
    return str(draft_id)


# ---------------------------------------------------------------------------
# ECRITURE - DRAFT ONLY (jamais execute sans validation humaine)
# ---------------------------------------------------------------------------
def draft(to: str, subject: str, body: str) -> dict:
    """Prepare un brouillon. Stocke en memoire (pas d'envoi). Retourne draft_id.

    Trust=0: aucun confirm_token ici — seul le panneau Mail émet un jeton
    APRÈS QMessageBox Yes.
    """
    import time
    draft_id = f"draft_{int(time.time()*1000)}"
    _DRAFTS[draft_id] = {"to": to, "subject": subject, "body": body}
    return {
        "ok": True,
        "draft_id": draft_id,
        "preview": f"-> {to} | {subject}\n{body[:120]}",
    }


def confirm_send(draft_id: str, confirm_token: str = None) -> dict:
    """EXECUTE l'envoi (apres validation humaine uniquement)."""
    try:
        from core.confirm_tokens import require_token
    except Exception:
        try:
            from confirm_tokens import require_token
        except Exception:
            return {"ok": False, "error": "confirm_tokens indisponible", "code": "trust_blocked"}
    denied = require_token(confirm_token, "confirm_send", draft_id or "")
    if denied:
        return denied
    d = _DRAFTS.pop(draft_id, None)
    if not d:
        return {"ok": False, "error": "draft inconnu/expiré"}
    creds = _load()
    if not creds:
        return {"ok": False, "error": "non configure"}
    try:
        msg = MIMEText(d["body"], "plain", "utf-8")
        msg["From"] = creds[0]
        msg["To"] = d["to"]
        msg["Subject"] = d["subject"]
        with smtplib.SMTP(_smtp_host(), _smtp_port(), timeout=15) as s:
            s.starttls()
            s.login(*creds)
            s.sendmail(creds[0], [d["to"]], msg.as_string())
        return {"ok": True, "sent_to": d["to"], "subject": d["subject"]}
    except Exception as e:
        return {"ok": False, "error": str(e)[:160]}


def cancel_draft(draft_id: str) -> dict:
    d = _DRAFTS.pop(draft_id, None)
    return {"ok": True, "cancelled": d is not None}


def delete_message(msg_id: str, folder: str = "INBOX", confirm_token: str = None) -> dict:
    """Suppression — Graph ou IMAP selon config (Trust=0)."""
    if _graph_mail_available():
        try:
            from oauth_graph import delete_message as graph_delete

            return graph_delete(msg_id, confirm_token=confirm_token, folder=folder)
        except Exception as exc:
            return {"ok": False, "error": str(exc)[:160]}
    try:
        from core.confirm_tokens import require_token
    except Exception:
        try:
            from confirm_tokens import require_token
        except Exception:
            return {"ok": False, "error": "confirm_tokens indisponible", "code": "trust_blocked"}
    denied = require_token(confirm_token, "delete_message", msg_id or "")
    if denied:
        return denied
    creds = _load()
    if not creds:
        return {"ok": False, "error": "non configure"}
    try:
        host = _imap_host()
        port = _imap_port()
        with imaplib.IMAP4_SSL(host, port, timeout=15) as m:
            m.login(*creds)
            m.select(folder)
            m.store(msg_id, "+FLAGS", "\\Deleted")
            m.expunge()
        return {"ok": True, "deleted": msg_id}
    except Exception as e:
        return {"ok": False, "error": str(e)[:160]}


# brouillons en memoire (volatils, pas de persistance)
_DRAFTS: dict = {}


if __name__ == "__main__":
    gc.log_event("auto", "[email_client] module charge", "info")
    gc.log_event("auto", "  config:", EMAIL_JSON, "info")
    gc.log_event("auto", "  key:", KEY_FILE, "info")
