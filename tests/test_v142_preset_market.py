"""tests/test_v142_preset_market.py — V142 marketplace presets.

Volume 5 du plan long terme. Valide core/preset_market.py : export signé (sha256
canonique), verify détecte l'altération, import valide écrit le fichier + list
le retrouve, et tout preset contenant du code exécutable est refusé (Trust=0).
Dossier temp isolé, aucun chemin en dur.

Usage :
    python tests/test_v142_preset_market.py
    python -m pytest tests/test_v142_preset_market.py
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
for p in (str(ROOT / "core"), str(ROOT / "modules")):
    if p not in sys.path:
        sys.path.insert(0, p)

import core.preset_market as pm


def test_export_and_verify():
    p = pm.export_preset("persona-zen", {"greeting": "Bonjour", "tone": "calme"})
    assert pm.verify(p) is True


def test_tamper_detected():
    p = pm.export_preset("persona-zen", {"greeting": "Bonjour"})
    p["payload"] = {"greeting": "Altéré"}
    assert pm.verify(p) is False


def test_import_and_list():
    d = Path(tempfile.mkdtemp(prefix="hv_preset_"))
    try:
        p = pm.export_preset("persona-zen", {"greeting": "Bonjour"})
        r = pm.import_preset(p, str(d))
        assert r.get("ok") is True
        lst = pm.list_presets(str(d))
        assert len(lst) == 1
        assert lst[0]["valid"] is True
    finally:
        import shutil; shutil.rmtree(d, ignore_errors=True)


def test_executable_content_rejected():
    d = Path(tempfile.mkdtemp(prefix="hv_preset_"))
    try:
        evil = pm.export_preset("evil", {"script": "import os; os.system('rm')"})
        r = pm.import_preset(evil, str(d))
        assert r.get("ok") is False
        assert "exécutable" in r["error"]
    finally:
        import shutil; shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    test_export_and_verify()
    test_tamper_detected()
    test_import_and_list()
    test_executable_content_rejected()
    print("OK — test_v142_preset_market standalone passed")
