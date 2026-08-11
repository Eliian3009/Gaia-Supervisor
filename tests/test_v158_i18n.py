"""tests/test_v158_i18n.py — V158 : multilingue FR/EN.

Valide core/i18n.py :
  1. t() retourne la traduction FR par défaut.
  2. set_lang("en") -> t() retourne l'anglais ; reset -> retour au FR.
  3. Langue inconnue refusée ; clé manquante -> la clé (jamais de crash).
  4. Interpolation {placeholders} fonctionne.
  5. La langue du profil V147 est respectée (si profil actif).
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_fr_par_defaut():
    from core import i18n
    i18n.reset_lang()
    os.environ.pop("GAIA_LANG", None)
    assert i18n.t("ui.refresh") == "Actualiser"
    assert i18n.t("state.nominal") == "Nominal"


def test_set_lang_en_et_reset():
    from core import i18n
    i18n.reset_lang()
    assert i18n.set_lang("en").get("ok") is True
    assert i18n.t("ui.refresh") == "Refresh"
    assert i18n.t("state.critical") == "Critical"
    i18n.reset_lang()
    assert i18n.t("ui.refresh") == "Actualiser"


def test_langue_inconnue_et_cle_manquante():
    from core import i18n
    i18n.reset_lang()
    assert i18n.set_lang("xx").get("ok") is False
    # clé inconnue : retourne la clé (jamais de KeyError)
    assert i18n.t("cle.inexistante") == "cle.inexistante"


def test_interpolation():
    from core import i18n
    i18n.reset_lang()
    assert i18n.t("msg.backup_ok", n=12) == "Sauvegarde terminée (12 fichiers)"
    i18n.set_lang("en")
    assert i18n.t("msg.backup_ok", n=3) == "Backup done (3 files)"


def test_langue_depuis_profil_v147():
    from core import i18n
    base = Path(tempfile.mkdtemp(prefix="hv_i18n_"))
    (base / "state").mkdir(parents=True)
    os.environ["GAIA_BASE"] = str(base)
    i18n.reset_lang()
    try:
        from core import user_profiles as up
        up.create_profile("en_user", prefs={"lang": "en"})
        up.set_active("en_user")
        assert i18n.lang() == "en"
        assert i18n.t("ui.close") == "Close"
        # profil FR -> retour au français
        up.set_active("principal")
        assert i18n.lang() == "fr"
    finally:
        import shutil
        shutil.rmtree(base, ignore_errors=True)
        os.environ.pop("GAIA_BASE", None)


if __name__ == "__main__":
    test_fr_par_defaut()
    test_set_lang_en_et_reset()
    test_langue_inconnue_et_cle_manquante()
    test_interpolation()
    test_langue_depuis_profil_v147()
    print("OK — test_v158_i18n standalone passed")
