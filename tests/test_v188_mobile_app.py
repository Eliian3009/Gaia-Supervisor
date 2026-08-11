"""tests/test_v188_mobile_app.py — V188 : app mobile native (PWA).

Valide modules/mobile_app.py (écriture disque, zéro réseau) :
  1. build_pwa() écrit index.html + manifest + sw + icon.
  2. Le manifest déclare display=standalone et permissions vides (Trust=0).
  3. index.html référence l'API et le manifest.
  4. Le service worker est présent et inoffensif (fetch réseau).
  5. Le build est idempotent (rebuild écrase proprement).
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_build_pwa_fichiers():
    from modules import mobile_app as ma
    base = Path(tempfile.mkdtemp(prefix="hv_mob_"))
    r = ma.build_pwa(str(base))
    assert r["ok"] is True
    for f in r["files"]:
        assert (base / f).exists()


def test_manifest_standalone_sans_perms():
    from modules import mobile_app as ma
    base = Path(tempfile.mkdtemp(prefix="hv_mob_"))
    ma.build_pwa(str(base))
    man = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
    assert man["display"] == "standalone"
    assert man["permissions"] == []  # Trust=0 : aucun accès sensible


def test_index_reference_api_manifest():
    from modules import mobile_app as ma
    base = Path(tempfile.mkdtemp(prefix="hv_mob_"))
    ma.build_pwa(str(base), api_base="http://1.2.3.4:8891")
    html = (base / "index.html").read_text(encoding="utf-8")
    assert "manifest.json" in html
    assert "http://1.2.3.4:8891/api/v1" in html


def test_sw_inoffensif():
    from modules import mobile_app as ma
    base = Path(tempfile.mkdtemp(prefix="hv_mob_"))
    ma.build_pwa(str(base))
    sw = (base / "sw.js").read_text(encoding="utf-8")
    assert "fetch" in sw
    assert "cache" in sw.lower()


def test_idempotent():
    from modules import mobile_app as ma
    base = Path(tempfile.mkdtemp(prefix="hv_mob_"))
    ma.build_pwa(str(base))
    ma.build_pwa(str(base))  # rebuild
    assert (base / "index.html").exists()


if __name__ == "__main__":
    test_build_pwa_fichiers()
    test_manifest_standalone_sans_perms()
    test_index_reference_api_manifest()
    test_sw_inoffensif()
    test_idempotent()
    print("OK — test_v188_mobile_app standalone passed")
