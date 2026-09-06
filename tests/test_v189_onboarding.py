"""tests/test_v189_onboarding.py — V189 : onboarding.

Valide core/onboarding.py (bac à sable GAIA_BASE temp, isolé) :
  1. needs_onboarding() True sur une base vierge.
  2. steps() retourne les 3 étapes.
  3. complete() enregistre une étape (langue/nom/rôle).
  4. finish() crée profil défaut + admin hashé (V176), marque fait.
  5. Après finish(), needs_onboarding() False + reset() réinitialise.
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
    base = Path(tempfile.mkdtemp(prefix="hv_onb_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    (base / "config").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def test_needs_on_vierge():
    base = _sandbox()
    try:
        from core import onboarding as ob
        assert ob.needs_onboarding() is True
    finally:
        _cleanup(base)


def test_steps():
    from core import onboarding as ob
    assert ob.steps() == ["langue", "nom", "role"]


def test_complete():
    base = _sandbox()
    try:
        from core import onboarding as ob
        r = ob.complete("langue", "es")
        assert r["ok"] is True
        assert r["progress"]["langue"] == "es"
    finally:
        _cleanup(base)


def test_finish_cree_profil_admin():
    base = _sandbox()
    try:
        from core import onboarding as ob
        ob.complete("langue", "de")
        ob.complete("nom", "Julien")
        ob.complete("role", "admin")
        r = ob.finish(admin_password="secret123")
        assert r["ok"] is True
        # profil défaut créé
        from core import user_profiles as up
        assert "default" in up.list_profiles()
        # admin créé (hashé, jamais en clair)
        from core import multiuser as mu
        u = mu.get_user("admin")
        assert u.get("ok") is True
        assert "secret123" not in str(u)  # pas de clair
        # needs_onboarding False
        assert ob.needs_onboarding() is False
    finally:
        _cleanup(base)


def test_reset():
    base = _sandbox()
    try:
        from core import onboarding as ob
        import importlib
        import core.user_profiles as up
        import core.multiuser as mu
        ob.complete("langue", "en")
        ob.finish()
        assert ob.needs_onboarding() is False
        ob.reset()
        # purge les caches en mémoire des modules cibles
        importlib.reload(up)
        importlib.reload(mu)
        assert ob.needs_onboarding() is True
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_needs_on_vierge()
    test_steps()
    test_complete()
    test_finish_cree_profil_admin()
    test_reset()
    print("OK — test_v189_onboarding standalone passed")
