"""tests/test_v195_i18n_ext.py — V195 : L10n AR/ZH.

Valide core/i18n_ext.py (extension i18n V187) :
  1. register() ajoute ar/zh au catalogue i18n.
  2. t() traduit en arabe et chinois après enregistrement.
  3. set_lang('ar')/'zh' accepté par i18n après register.
  4. RTL : l'arabe est marqué RTL.
  5. Fallback fr si clé manque (comportement préservé).
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def setup_module():
    from core import i18n_ext as ext
    ext.register()


def teardown_module():
    from core import i18n as i18n
    i18n.reset_lang()


def test_register_ajoute():
    from core import i18n as i18n
    assert "ar" in i18n._CATALOG
    assert "zh" in i18n._CATALOG


def test_traduit_ar_zh():
    from core import i18n as i18n
    i18n.set_lang("ar")
    assert i18n.t("ui.refresh") == "تحديث"
    i18n.set_lang("zh")
    assert i18n.t("ui.refresh") == "刷新"
    i18n.reset_lang()


def test_set_lang_accepte():
    from core import i18n as i18n
    assert i18n.set_lang("ar")["ok"] is True
    assert i18n.set_lang("zh")["ok"] is True
    i18n.reset_lang()


def test_rtl_arabe():
    from core import i18n_ext as ext
    ext.register()
    from core import i18n as i18n
    assert "ar" in getattr(i18n, "_RTL", set())


def test_fallback_fr():
    from core import i18n as i18n
    i18n.set_lang("zh")
    # clé absente en zh -> fr via fallback
    import core.i18n as I
    saved = I._CATALOG["zh"].pop("ui.help", None)
    try:
        assert i18n.t("ui.help") == "Aide"
    finally:
        if saved:
            I._CATALOG["zh"]["ui.help"] = saved
    i18n.reset_lang()


if __name__ == "__main__":
    test_register_ajoute()
    test_traduit_ar_zh()
    test_set_lang_accepte()
    test_rtl_arabe()
    test_fallback_fr()
    print("OK — test_v195_i18n_ext standalone passed")
