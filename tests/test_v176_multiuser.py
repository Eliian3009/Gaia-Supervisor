"""tests/test_v176_multiuser.py — V176 : multi-utilisateur complet.

Valide core/multiuser.py (bac à sable GAIA_BASE temp, isolé) :
  1. add_user + authenticate (mot de passe hashé, jamais en clair).
  2. Rôle admin a toutes permissions (*) ; user/guest bornés.
  3. can() vérifie les permissions par rôle.
  4. set_active_user / active_user gèrent la session.
  5. Mauvais mot de passe refusé ; doublon refusé.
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
    base = Path(tempfile.mkdtemp(prefix="hv_mu_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def test_add_auth():
    base = _sandbox()
    try:
        from core import multiuser as mu
        r = mu.add_user("julien", "admin", "secret123")
        assert r.get("ok") is True, r
        auth = mu.authenticate("julien", "secret123")
        assert auth.get("ok") is True
        assert auth["role"] == "admin"
        # mot de passe en clair jamais stocké
        from core import state_store
        users = state_store.read_json(str(base / "state" / "users.json"))
        assert users["users"]["julien"]["hash"] != "secret123"
        assert "salt" in users["users"]["julien"]
    finally:
        _cleanup(base)


def test_roles_permissions():
    base = _sandbox()
    try:
        from core import multiuser as mu
        mu.add_user("a", "admin", "x")
        mu.add_user("u", "user", "x")
        mu.add_user("g", "guest", "x")
        assert mu.can("a", "rules:write") is True   # admin
        assert mu.can("u", "rules:write") is True   # user
        assert mu.can("u", "system:wipe") is False  # user ne peut pas tout
        assert mu.can("g", "rules:write") is False  # guest en lecture seule
        assert mu.can("g", "memory:read") is True
    finally:
        _cleanup(base)


def test_mauvais_mdp_et_doublon():
    base = _sandbox()
    try:
        from core import multiuser as mu
        mu.add_user("j", "user", "pwd")
        assert mu.authenticate("j", "mauvais").get("ok") is False
        r2 = mu.add_user("j", "user", "autre")
        assert r2.get("ok") is False  # doublon
    finally:
        _cleanup(base)


def test_session_active():
    base = _sandbox()
    try:
        from core import multiuser as mu
        mu.add_user("sess", "user", "p")
        assert mu.set_active_user("sess").get("ok") is True
        assert mu.active_user() == "sess"
        assert mu.set_active_user("inexistant").get("ok") is False
    finally:
        _cleanup(base)


def test_role_inconnu_refuse():
    base = _sandbox()
    try:
        from core import multiuser as mu
        assert mu.add_user("x", "superhero", "p").get("ok") is False
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_add_auth()
    test_roles_permissions()
    test_mauvais_mdp_et_doublon()
    test_session_active()
    test_role_inconnu_refuse()
    print("OK — test_v176_multiuser standalone passed")