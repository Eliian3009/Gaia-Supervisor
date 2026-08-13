"""tests/test_v187_i18n_ext.py — V187 : multi-langues étendu.

Valide l'extension de core/i18n.py (FR/EN/ES/DE + fallback) :
  1. set_lang('es')/('de') accepte les nouvelles langues.
  2. t() traduit correctement en es et de.
  3. Fallback fr si une clé manque en es (jamais de KeyError).
  4. Langue inconnue -> 'fr' (comportement d'origine préservé).
  5. available() liste les 4 langues.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def setup_module():
    pass


def teardown_module():
    from core import i18n as i18n
    i18n.reset_lang()


def test_set_lang_es_de():
    from core import i18n as i18n
    assert i18n.set_lang("es")["ok"] is True
    assert i18n.set_lang("de")["ok"] is True
    i18n.reset_lang()


def test_traduit_es_de():
    from core import i18n as i18n
    i18n.set_lang("es")
    assert i18n.t("ui.refresh") == "Actualizar"
    i18n.set_lang("de")
    assert i18n.t("ui.refresh") == "Aktualisieren"
    i18n.reset_lang()


def test_fallback_fr_si_manquant():
    from core import i18n as i18n
    # clé présente en fr mais absente en es au besoin -> fr via fallback
    i18n.set_lang("es")
    # 'msg.mem_recorded' existe en es ; on teste plutôt une clé fr-only
    # en simulant : on retire temporairement la clé es (via monkeypatch catalogue)
    import core.i18n as I
    saved = I._CATALOG["es"].pop("ui.help", None)
    try:
        # fr possède 'ui.help' -> fallback doit retourner la VF
        assert i18n.t("ui.help") == "Aide"
    finally:
        if saved is not None:
            I._CATALOG["es"]["ui.help"] = saved
    i18n.reset_lang()


def test_langue_inconnue_fr():
    from core import i18n as i18n
    # set_lang refuse l'inconnu ; lang() retombe sur fr
    assert i18n.set_lang("xx")["ok"] is False
    i18n.reset_lang()
    assert i18n.lang() == "fr"


def test_available_quatre_langues():
    from core import i18n as i18n
    av = i18n.available()
    assert set(av["langues"]) >= {"fr", "en", "es", "de"}


if __name__ == "__main__":
    test_set_lang_es_de()
    test_traduit_es_de()
    test_fallback_fr_si_manquant()
    test_langue_inconnue_fr()
    test_available_quatre_langues()
    print("OK — test_v187_i18n_ext standalone passed")
