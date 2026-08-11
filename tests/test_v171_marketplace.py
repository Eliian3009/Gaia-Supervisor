"""tests/test_v171_marketplace.py — V171 : marketplace publique.

Valide core/marketplace.py (bac à sable GAIA_BASE temp, isolé) :
  1. publish() ajoute preset/plugin avec métadonnées (dédup refusé).
  2. search() retrouve par nom/description ; list_all() par catégorie.
  3. install_item() installe un preset via preset_market (V142).
  4. install_item() installe un plugin via plugin_install (V159).
  5. remove() retire du catalogue ; catégorie inconnue refusée.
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
    base = Path(tempfile.mkdtemp(prefix="hv_mk_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    (base / "plugins").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def test_publish_dedup():
    base = _sandbox()
    try:
        from core import marketplace as mk
        r = mk.publish("preset", "persona_calme", {"ton": "calme"},
                       description="Persona calme", author="julien")
        assert r.get("ok") is True, r
        r2 = mk.publish("preset", "persona_calme", {"ton": "calme"})
        assert r2.get("ok") is False  # dédup
        assert mk.status()["items"] == 1
        r3 = mk.publish("plugin", "meteo_extra", {"manifest": {"name": "meteo_extra",
                                                               "version": "1.0.0",
                                                               "permissions": ["fs_read"]},
                                                  "code": "def t(): return 1"})
        assert r3.get("ok") is True
        assert mk.status()["par_categorie"]["plugin"] == 1
    finally:
        _cleanup(base)


def test_search_et_list():
    base = _sandbox()
    try:
        from core import marketplace as mk
        mk.publish("preset", "persona_calme", {}, description="Tone doux")
        mk.publish("preset", "persona_energique", {}, description="Tone punchy")
        mk.publish("plugin", "calcul", {}, description="Calculatrice")
        hits = mk.search("calme")
        assert len(hits) == 1 and hits[0]["name"] == "persona_calme"
        assert len(mk.list_all("preset")) == 2
        assert len(mk.list_all("plugin")) == 1
    finally:
        _cleanup(base)


def test_install_preset_v142():
    base = _sandbox()
    try:
        from core import marketplace as mk
        from core import preset_market as pm
        preset = pm.export_preset("test_persona", {"ton": "calme"})
        r = mk.publish("preset", "test_persona", preset, description="p")
        assert r.get("ok") is True
        ir = mk.install_item(r["id"])
        # import_preset écrit dans presets/ ou retourne ok — vérifions le contrat
        assert ir.get("ok") is True or "presets" in str(ir.get("path", "")), ir
    finally:
        _cleanup(base)


def test_install_plugin_v159():
    base = _sandbox()
    try:
        from core import marketplace as mk
        artifact = {"manifest": {"name": "calc2", "version": "1.0.0",
                                 "permissions": ["fs_read"]},
                    "code": "def calc2_tool(a=1):\n    return a * 2\n"}
        r = mk.publish("plugin", "calc2", artifact, description="calcul")
        assert r.get("ok") is True
        ir = mk.install_item(r["id"])
        assert ir.get("ok") is True, ir
        assert (base / "plugins" / "calc2" / "manifest.json").is_file()
    finally:
        _cleanup(base)


def test_remove_et_categorie_inconnue():
    base = _sandbox()
    try:
        from core import marketplace as mk
        r = mk.publish("preset", "a_retirer", {})
        assert r.get("ok") is True
        rm = mk.remove(r["id"])
        assert rm.get("ok") is True
        assert mk.status()["items"] == 0
        # catégorie inconnue refusée
        bad = mk.publish("inconnue", "x", {})
        assert bad.get("ok") is False
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_publish_dedup()
    test_search_et_list()
    test_install_preset_v142()
    test_install_plugin_v159()
    test_remove_et_categorie_inconnue()
    print("OK — test_v171_marketplace standalone passed")