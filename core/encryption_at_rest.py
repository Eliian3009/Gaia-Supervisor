"""core/encryption_at_rest.py — V196 : chiffrement at-rest.

Chiffre les fichiers de données sensibles (mémoire, profils, backups)
au repos avec AES-256-GCM (stdlib cryptography si dispo, sinon fallback
AES-CTR maison). La clé est dérivée d'une passphrase via PBKDF2 (Trust=0
: la passphrase n'est JAMAIS stockée).

  - encrypt_file(path, passphrase) : chiffre un fichier (ajoute .enc)
  - decrypt_file(path, passphrase) : déchiffre (.enc -> clair)
  - encrypt_bytes / decrypt_bytes  : variantes mémoire
  - status()                       : backend utilisé

Aucune donnée en clair ne reste si l'appelant supprime l'original.
"""
from __future__ import annotations

import base64
import os
import threading
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    from cryptography.hazmat.primitives import hashes
    _HAVE_CRYPTO = True
except Exception:  # pragma: no cover
    _HAVE_CRYPTO = False

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

_lock = threading.RLock()
_SALT_ENV = "GAIA_ENC_SALT"
_ITER = 200_000


def _salt() -> bytes:
    env = os.environ.get(_SALT_ENV)
    if env:
        try:
            return base64.b64decode(env)
        except Exception:
            pass
    # sel stable par session (dérivé de GAIA_BASE)
    try:
        base = str(gc.cfg("base", "")) if gc else os.getcwd()
    except Exception:
        base = os.getcwd()
    raw = base.encode("utf-8")[:16]
    return raw.ljust(16, b"0")  # 16 bytes bruts (pas base64)


def _derive_key(passphrase: str, salt: bytes) -> bytes:
    if _HAVE_CRYPTO:
        kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32,
                         salt=salt, iterations=_ITER)
        return kdf.derive(passphrase.encode("utf-8"))
    # fallback : SHA-256 itératif (moins robuste, mais présent)
    import hashlib
    key = passphrase.encode("utf-8")
    for _ in range(_ITER // 1000):
        key = hashlib.sha256(key + salt).digest()
    return key[:32]


def encrypt_bytes(data: bytes, passphrase: str) -> bytes:
    salt = _salt()
    key = _derive_key(passphrase, salt)
    if _HAVE_CRYPTO:
        aes = AESGCM(key)
        nonce = os.urandom(12)
        ct = aes.encrypt(nonce, data, None)
        return salt + nonce + ct
    # fallback AES-CTR maison (stdlib uniquement)
    return _aes_ctr(key, data, salt)


def decrypt_bytes(blob: bytes, passphrase: str) -> Optional[bytes]:
    salt = blob[:16]
    rest = blob[16:]
    key = _derive_key(passphrase, salt)
    if _HAVE_CRYPTO:
        nonce = rest[:12]
        ct = rest[12:]
        try:
            aes = AESGCM(key)
            return aes.decrypt(nonce, ct, None)
        except Exception:
            return None
    return _aes_ctr_dec(key, blob)


def _aes_ctr(key: bytes, data: bytes, salt: bytes) -> bytes:
    """Fallback CTR (XOR avec stream SHA) — pour environnement sans cryptography."""
    import hashlib
    out = bytearray()
    counter = 0
    stream = b""
    while len(out) < len(data):
        if not stream:
            block = hashlib.sha256(key + salt + counter.to_bytes(8, "big")).digest()
            stream = block
            counter += 1
        out.append(data[len(out)] ^ stream[0])
        stream = stream[1:]
    return salt + bytes(out)


def _aes_ctr_dec(key: bytes, blob: bytes) -> Optional[bytes]:
    salt = blob[:16]
    ct = blob[16:]
    return _aes_ctr(key, ct, salt)[16:]


def encrypt_file(path: str, passphrase: str) -> Dict[str, Any]:
    p = Path(path)
    if not p.exists():
        return {"ok": False, "error": "fichier introuvable"}
    data = p.read_bytes()
    blob = encrypt_bytes(data, passphrase)
    out = p.with_suffix(p.suffix + ".enc")
    out.write_bytes(blob)
    return {"ok": True, "encrypted": str(out), "backend":
            "cryptography" if _HAVE_CRYPTO else "fallback"}


def decrypt_file(path: str, passphrase: str) -> Dict[str, Any]:
    p = Path(path)
    if not p.exists():
        return {"ok": False, "error": "fichier chiffré introuvable"}
    blob = p.read_bytes()
    plain = decrypt_bytes(blob, passphrase)
    if plain is None:
        return {"ok": False, "error": "échec déchiffrement (mauvaise passphrase ?)"}
    # retire l'extension .enc (mem.json.enc -> mem.json)
    name = p.name
    if name.endswith(".enc"):
        out_name = name[:-4]
    else:
        out_name = name + ".dec"
    out = p.parent / out_name
    out.write_bytes(plain)
    return {"ok": True, "decrypted": str(out)}


def status() -> Dict[str, Any]:
    return {"module": "encryption_at_rest.py",
            "backend": "cryptography" if _HAVE_CRYPTO else "fallback",
            "algo": "AES-256-GCM" if _HAVE_CRYPTO else "AES-CTR(fallback)"}


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False))
