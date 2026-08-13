"""tests/test_v197_plugin_verify.py — V197 : plugins vérifiés.

Valide core/plugin_verify.py (bac à sable temp, zéro réseau) :
  1. sign_plugin() écrit une signature + répertorie les fichiers.
  2. verify_plugin() valide un plugin signé (status 'verified').
  3. verify_plugin() détecte un plugin non signé (status 'unsigned').
  4. tamper (modif fichier après sign) -> status 'tampered'.
  5. quarantine() déplace le dossier en quarantaine.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

KEY = "cle_signatoire_secrete_123"


def _make_plugin(base: Path, name: str) -> Path:
    d = base / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "manifest.json").write_text(json.dumps({"name": name, "version": "1.0"}),
                                     encoding="utf-8")
    (d / "plugin.py").write_text("def run():\n    return 1\n", encoding="utf-8")
    return d


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)


def test_sign():
    base = Path(tempfile.mkdtemp(prefix="hv_pv_"))
    try:
        from core import plugin_verify as pv
        d = _make_plugin(base, "p1")
        r = pv.sign_plugin(str(d), KEY)
        assert r["ok"] is True
        assert (d / ".gaia_plugin.sig").exists()
    finally:
        _cleanup(base)


def test_verify_ok():
    base = Path(tempfile.mkdtemp(prefix="hv_pv_"))
    try:
        from core import plugin_verify as pv
        d = _make_plugin(base, "p1")
        pv.sign_plugin(str(d), KEY)
        v = pv.verify_plugin(str(d), KEY)
        assert v["verified"] is True
        assert v["status"] == "verified"
    finally:
        _cleanup(base)


def test_verify_unsigned():
    base = Path(tempfile.mkdtemp(prefix="hv_pv_"))
    try:
        from core import plugin_verify as pv
        d = _make_plugin(base, "p1")
        v = pv.verify_plugin(str(d), KEY)
        assert v["verified"] is False
        assert v["status"] == "unsigned"
    finally:
        _cleanup(base)


def test_tampered():
    base = Path(tempfile.mkdtemp(prefix="hv_pv_"))
    try:
        from core import plugin_verify as pv
        d = _make_plugin(base, "p1")
        pv.sign_plugin(str(d), KEY)
        # modifie un fichier après signature
        (d / "plugin.py").write_text("def run():\n    return 999\n", encoding="utf-8")
        v = pv.verify_plugin(str(d), KEY)
        assert v["status"] == "tampered"
    finally:
        _cleanup(base)


def test_quarantine():
    base = Path(tempfile.mkdtemp(prefix="hv_pv_"))
    try:
        from core import plugin_verify as pv
        d = _make_plugin(base, "p1")
        r = pv.quarantine(str(d), str(base))
        assert r["ok"] is True
        assert not d.exists()
        assert (base / "quarantine" / "p1").exists()
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_sign()
    test_verify_ok()
    test_verify_unsigned()
    test_tampered()
    test_quarantine()
    print("OK — test_v197_plugin_verify standalone passed")
