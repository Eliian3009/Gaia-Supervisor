"""tests/test_v181_enterprise.py — V181 : mode entreprise.

Valide core/enterprise.py (bac à sable GAIA_BASE temp, isolé) :
  1. create_org + politique par défaut restrictive (deny sauf allowlist).
  2. add_member lie un utilisateur (V176) à une org.
  3. check() respecte la politique (allow/deny) et l'allowlist contexte.
  4. set_org_policy modifie les garde-fous.
  5. audit() trace les actions par org.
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
    base = Path(tempfile.mkdtemp(prefix="hv_ent_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def test_create_org_politique_restrictive():
    base = _sandbox()
    try:
        from core import enterprise as ent
        r = ent.create_org("acme")
        assert r.get("ok") is True, r
        assert r["policy"]["default"] == "deny"
        # une action non listée est refusée par défaut
        assert ent.check("acme", "network:out")["decision"] == "deny"
        # une action en allowlist est autorisée
        assert ent.check("acme", "memory:read")["decision"] == "allow"
    finally:
        _cleanup(base)


def test_add_member():
    base = _sandbox()
    try:
        from core import enterprise as ent
        ent.create_org("acme")
        r = ent.add_member("acme", "julien", "admin")
        assert r.get("ok") is True
        assert r["role"] == "admin"
        # org inexistant refuse
        assert ent.add_member("ghost", "x").get("ok") is False
    finally:
        _cleanup(base)


def test_check_allowlist_contexte():
    base = _sandbox()
    try:
        from core import enterprise as ent
        ent.create_org("acme")
        # action refusée par défaut mais allowlist contexte -> allow
        r = ent.check("acme", "network:out", {"allow": True})
        assert r["decision"] == "allow"
        # sans allowlist -> deny
        assert ent.check("acme", "network:out")["decision"] == "deny"
    finally:
        _cleanup(base)


def test_set_policy():
    base = _sandbox()
    try:
        from core import enterprise as ent
        ent.create_org("acme")
        r = ent.set_org_policy("acme", {"default": "allow", "allow": ["*"]})
        assert r.get("ok") is True
        assert ent.check("acme", "system:wipe")["decision"] == "allow"
    finally:
        _cleanup(base)


def test_audit():
    base = _sandbox()
    try:
        from core import enterprise as ent
        ent.create_org("acme")
        ent.audit("acme", "network:out", False, "refusé")
        rep = ent.status()
        assert rep["audit_total"] >= 1
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_create_org_politique_restrictive()
    test_add_member()
    test_check_allowlist_contexte()
    test_set_policy()
    test_audit()
    print("OK — test_v181_enterprise standalone passed")