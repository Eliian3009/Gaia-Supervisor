"""tests/test_v196_encryption.py — V196 : chiffrement at-rest.

Valide core/encryption_at_rest.py (zéro réseau, bac à sable temp) :
  1. encrypt_bytes/decrypt_bytes round-trip (même passphrase).
  2. mauvaise passphrase -> decrypt_bytes None (échec silencieux).
  3. encrypt_file/decrypt_file round-trip sur fichier réel.
  4. le fichier chiffré (.enc) diffère du clair.
  5. backend cryptography présent (venv CI) ou fallback.
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _sandbox():
    return Path(tempfile.mkdtemp(prefix="hv_enc_"))


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)


def test_roundtrip_bytes():
    from core import encryption_at_rest as enc
    data = b"secret personnel julien"
    blob = enc.encrypt_bytes(data, "motdepasse")
    assert blob != data
    plain = enc.decrypt_bytes(blob, "motdepasse")
    assert plain == data


def test_mauvaise_passphrase():
    from core import encryption_at_rest as enc
    data = b"hello"
    blob = enc.encrypt_bytes(data, "bon")
    assert enc.decrypt_bytes(blob, "mauvais") is None


def test_roundtrip_fichier():
    base = _sandbox()
    try:
        from core import encryption_at_rest as enc
        f = base / "mem.json"
        f.write_text('{"user":"julien","data":[1,2,3]}', encoding="utf-8")
        r = enc.encrypt_file(str(f), "pwd")
        assert r["ok"] is True
        enc_path = base / "mem.json.enc"
        assert enc_path.exists()
        # déchiffre vers nouveau fichier
        out = base / "mem.json.enc"
        d = enc.decrypt_file(str(out), "pwd")
        assert d["ok"] is True
        assert (base / "mem.json").read_text(encoding="utf-8") == '{"user":"julien","data":[1,2,3]}'
    finally:
        _cleanup(base)


def test_chiffre_differe_clair():
    from core import encryption_at_rest as enc
    data = b"x" * 50
    blob = enc.encrypt_bytes(data, "p")
    assert blob != data
    # le clair ne doit pas apparaître tel quel
    assert b"x" * 50 not in blob


def test_backend():
    from core import encryption_at_rest as enc
    s = enc.status()
    assert s["backend"] in ("cryptography", "fallback")


if __name__ == "__main__":
    test_roundtrip_bytes()
    test_mauvaise_passphrase()
    test_roundtrip_fichier()
    test_chiffre_differe_clair()
    test_backend()
    print("OK — test_v196_encryption standalone passed")
