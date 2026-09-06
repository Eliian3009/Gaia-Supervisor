"""tests/test_v178_data_export.py — V178 : export de données.

Valide core/data_export.py (bac à sable GAIA_BASE temp, isolé) :
  1. export_bundle() écrit un fichier .gaia (JSON) avec méta no_secrets.
  2. Le bundle contient les données (profils/règles) sans secrets.
  3. import_bundle() fusionne non-destructivement (ajout règle absente).
  4. Schéma inconnu refusé ; bundle inexistant refusé.
  5. list_exports() liste les bundles présents.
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
    base = Path(tempfile.mkdtemp(prefix="hv_export_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    (base / "config").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def test_export_ecrit_gafia():
    base = _sandbox()
    try:
        from core import data_export as de
        r = de.export_bundle(str(base / "mon.gaia"))
        assert r.get("ok") is True, r
        assert Path(r["path"]).is_file()
        import json
        bundle = json.loads(Path(r["path"]).read_text(encoding="utf-8"))
        assert bundle["meta"]["no_secrets"] is True
        assert bundle["meta"]["schema"] == "gaia-data-export"
    finally:
        _cleanup(base)


def test_export_sans_secrets():
    base = _sandbox()
    try:
        from core import data_export as de
        r = de.export_bundle(str(base / "s.gaia"))
        import json
        bundle = json.loads(Path(r["path"]).read_text(encoding="utf-8"))
        # aucun champ sensible dans le bundle
        txt = json.dumps(bundle)
        assert "password" not in txt.lower()
        assert "hash" not in txt.lower()
    finally:
        _cleanup(base)


def test_import_fusion_non_destructive():
    base = _sandbox()
    try:
        from core import data_export as de
        from core import automation_rules as ar
        # règle exportée dans le bundle (instance 1)
        ar.create_rule("r_exist", "camera_personne", "notify")
        r = de.export_bundle(str(base / "exp.gaia"))
        # 2e instance (nouveau GAIA_BASE vierge) : import fusionne camera_personne
        base2 = _sandbox()
        try:
            os.environ["GAIA_BASE"] = str(base2)
            # recharge le module pour pointer l'état sur base2
            import importlib
            ar2 = importlib.reload(ar)
            imp = de.import_bundle(r["path"])
            assert imp.get("ok") is True
            # base2 était vierge -> la règle du bundle est créée (merged>=1)
            assert imp.get("merged", 0) >= 1
            # et elle est bien lisible depuis la nouvelle instance
            triggers = {x.get("trigger") for x in ar2.list_rules()}
            assert "camera_personne" in triggers
        finally:
            _cleanup(base2)
    finally:
        _cleanup(base)


def test_refus_schema_inconnu_et_absent():
    base = _sandbox()
    try:
        from core import data_export as de
        (base / "fake.gaia").write_text('{"meta": {"schema": "autre"}}', encoding="utf-8")
        assert de.import_bundle(str(base / "fake.gaia")).get("ok") is False
        assert de.import_bundle(str(base / "inexistant.gaia")).get("ok") is False
    finally:
        _cleanup(base)


def test_list_exports():
    base = _sandbox()
    try:
        from core import data_export as de
        de.export_bundle(str(base / "exports" / "a.gaia"))
        de.export_bundle(str(base / "exports" / "b.gaia"))
        r = de.list_exports(str(base / "exports"))
        assert r["count"] == 2
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_export_ecrit_gafia()
    test_export_sans_secrets()
    test_import_fusion_non_destructive()
    test_refus_schema_inconnu_et_absent()
    test_list_exports()
    print("OK — test_v178_data_export standalone passed")