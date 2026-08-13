"""tests/test_v198_audit_log.py — V198 : audit continu.

Valide core/audit_log.py (bac à sable GAIA_BASE temp, isolé) :
  1. log() ajoute une entrée avec hash chaîné.
  2. verify_chain() valide l'intégrité (total > 0, integrity True).
  3. falsification d'une entrée casse la chaîne (verify détecte).
  4. alerts() détecte N échecs auth (seuil _ALERT_AUTH_FAIL).
  5. export() anonymise (pas de detail personnel).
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
    base = Path(tempfile.mkdtemp(prefix="hv_aud_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def test_log_hash():
    base = _sandbox()
    try:
        from core import audit_log as al
        r = al.log("auth_ok", "admin", "connexion")
        assert r["ok"] is True
        assert len(r["hash"]) == 64
        assert al.status()["entries"] == 1
    finally:
        _cleanup(base)


def test_verify_chain():
    base = _sandbox()
    try:
        from core import audit_log as al
        for i in range(3):
            al.log("action", "u", str(i))
        v = al.verify_chain()
        assert v["ok"] is True
        assert v["integrity"] is True
        assert v["total"] == 3
    finally:
        _cleanup(base)


def test_falsification():
    base = _sandbox()
    try:
        from core import audit_log as al
        al.log("action1", "u")
        al.log("action2", "u")
        # falsifie la 1ère entrée sur disque
        p = al._path()
        lines = p.read_text(encoding="utf-8").splitlines()
        e = __import__("json").loads(lines[0])
        e["detail"] = "PIRE"
        lines[0] = __import__("json").dumps(e)
        p.write_text("\n".join(lines), encoding="utf-8")
        v = al.verify_chain()
        assert v["integrity"] is False
        assert v["broken_at"] == 0
    finally:
        _cleanup(base)


def test_alerts_auth():
    base = _sandbox()
    try:
        from core import audit_log as al
        import core.audit_log as A
        for _ in range(A._ALERT_AUTH_FAIL):
            al.log("auth_fail", "intrus", "raté")
        a = al.alerts()
        assert "intrus" in a["auth_fail_alerts"]
    finally:
        _cleanup(base)


def test_export_anonyme():
    base = _sandbox()
    try:
        from core import audit_log as al
        al.log("action", "u", "detail secret")
        exp = al.export()
        assert exp["ok"] is True
        for e in exp["entries"]:
            assert "detail" not in e
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_log_hash()
    test_verify_chain()
    test_falsification()
    test_alerts_auth()
    test_export_anonyme()
    print("OK — test_v198_audit_log standalone passed")
