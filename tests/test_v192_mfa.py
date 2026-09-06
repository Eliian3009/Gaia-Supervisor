"""tests/test_v192_mfa.py — V192 : 2FA (TOTP local).

Valide core/mfa.py (bac à sable GAIA_BASE temp, isolé, zéro réseau) :
  1. enroll() génère uri + secret, stocké hashé (digest présent, pas secret brut).
  2. verify() accepte un code TOTP valide (±1 fenêtre).
  3. verify() refuse un mauvais code.
  4. enable() active après code valide, puis status enabled.
  5. disable() désactive après code (ré-enrollment requis).
"""
from __future__ import annotations

import base64
import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _sandbox():
    base = Path(tempfile.mkdtemp(prefix="hv_mfa_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def _valid_code(secret_b32: str) -> str:
    import core.mfa as mfa
    secret = base64.b32decode(secret_b32)  # secret_b32 déjà sans padding
    t = int(time.time())
    counter = t // mfa._STEP
    return f"{mfa._totp_code(secret, counter):0{mfa._DIGITS}d}"


def test_enroll_hash():
    base = _sandbox()
    try:
        from core import mfa
        e = mfa.enroll("admin")
        assert e["ok"] is True
        data = mfa._load()
        assert "digest" in data["admin"]
        assert data["admin"]["enabled"] is False
    finally:
        _cleanup(base)


def test_verify_ok():
    base = _sandbox()
    try:
        from core import mfa
        e = mfa.enroll("admin")
        code = _valid_code(e["secret_b32"])
        v = mfa.verify("admin", code)
        assert v["ok"] is True
    finally:
        _cleanup(base)


def test_verify_bad():
    base = _sandbox()
    try:
        from core import mfa
        e = mfa.enroll("admin")
        v = mfa.verify("admin", "000000")
        assert v["ok"] is False
    finally:
        _cleanup(base)


def test_enable_then_status():
    base = _sandbox()
    try:
        from core import mfa
        e = mfa.enroll("admin")
        code = _valid_code(e["secret_b32"])
        en = mfa.enable("admin", code)
        assert en["ok"] is True
        st = mfa.status("admin")
        assert st["enabled"] is True
    finally:
        _cleanup(base)


def test_disable():
    base = _sandbox()
    try:
        from core import mfa
        e = mfa.enroll("admin")
        code = _valid_code(e["secret_b32"])
        mfa.enable("admin", code)
        d = mfa.disable("admin", code)
        assert d["ok"] is True
        assert mfa.status("admin")["enabled"] is False
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_enroll_hash()
    test_verify_ok()
    test_verify_bad()
    test_enable_then_status()
    test_disable()
    print("OK — test_v192_mfa standalone passed")
