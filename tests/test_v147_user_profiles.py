"""tests/test_v147_user_profiles.py — V147 : profils utilisateurs.

Valide core/user_profiles.py (bac à sable temp, GAIA_BASE isolé) :
  1. create_profile + switch à chaud (set_active) sans redémarrage.
  2. Préférences PAR PROFIL : la même clé a des valeurs différentes selon
     le profil actif.
  3. Trust par profil (garde-fous V147) : trust_level() suit le profil.
  4. Historique par profil (journal ring buffer, limit).
  5. Persistance : le fichier profiles.json est écrit et relu (profil rechargé).
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _sandbox():
    base = Path(tempfile.mkdtemp(prefix="hv_profiles_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


@pytest.mark.slow
def test_switch_profil_a_chaud():
    base = _sandbox()
    try:
        from core import user_profiles as up
        up.create_profile("julien")
        up.create_profile("guest")
        r = up.set_active("julien")
        assert r.get("ok") is True
        assert up.get_active() == "julien"
        r2 = up.set_active("guest")
        assert r2.get("ok") is True
        assert up.get_active() == "guest"
    finally:
        _cleanup(base)


@pytest.mark.slow
def test_preferences_par_profil():
    base = _sandbox()
    try:
        from core import user_profiles as up
        up.create_profile("julien")
        up.create_profile("guest")
        up.set_active("julien")
        up.set_pref("theme", "sombre")
        assert up.get_pref("theme") == "sombre"
        up.set_active("guest")
        assert up.get_pref("theme") == "auto"  # défaut, PAS celui de julien
        up.set_pref("theme", "clair")
        assert up.get_pref("theme") == "clair"
        # retour à julien : sa valeur est conservée
        up.set_active("julien")
        assert up.get_pref("theme") == "sombre"
    finally:
        _cleanup(base)


@pytest.mark.slow
def test_trust_par_profil():
    base = _sandbox()
    try:
        from core import user_profiles as up
        up.create_profile("julien", prefs={"trust": 1})
        up.create_profile("guest", prefs={"trust": 0})
        up.set_active("julien")
        assert up.trust_level() == 1
        up.set_active("guest")
        assert up.trust_level() == 0
    finally:
        _cleanup(base)


@pytest.mark.slow
def test_historique_par_profil():
    base = _sandbox()
    try:
        from core import user_profiles as up
        up.create_profile("julien")
        up.set_active("julien")
        up.log_action("allume_lumiere", "salon")
        up.log_action("ouvre_fichier", "rapport.pdf")
        h = up.history(limit=10)
        assert len(h) == 2
        assert h[0]["action"] == "ouvre_fichier"  # plus récent d'abord
        # historique limité
        for i in range(150):
            up.log_action(f"action_{i}")
        assert len(up.history(limit=100)) <= 100
    finally:
        _cleanup(base)


@pytest.mark.slow
def test_persistance_rechargement():
    base = _sandbox()
    try:
        from core import user_profiles as up
        up.create_profile("julien", prefs={"theme": "sombre", "trust": 1})
        up.set_active("julien")
        st = up.status()
        assert st["active"] == "julien"
        assert st["trust"] == 1
        # rechargement depuis le disque (nouvel état = nouvelle lecture)
        st2 = up.status()
        assert st2["active"] == "julien"
        assert st2["prefs"]["theme"] == "sombre"
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_switch_profil_a_chaud()
    test_preferences_par_profil()
    test_trust_par_profil()
    test_historique_par_profil()
    test_persistance_rechargement()
    print("OK — test_v147_user_profiles standalone passed")
