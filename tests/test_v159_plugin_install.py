"""tests/test_v159_plugin_install.py — V159 : installer 1 clic plugins.

Valide core/plugin_install.py (bac à sable GAIA_BASE temp, isolé) :
  1. install_dir() copie un plugin (météo + manifest) dans plugins/.
  2. install() depuis un ZIP : manifest obligatoire, refus si absent.
  3. ZIP avec manifest invalide (permissions larges) refusé.
  4. Signature V142 : ZIP avec hash altéré refusé.
  5. uninstall() retire le plugin (décharge + suppression).
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _sandbox():
    base = Path(tempfile.mkdtemp(prefix="hv_pi_"))
    (base / "plugins").mkdir(parents=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def _mk_plugin_dir(base, name="meteo2", perms=None):
    d = base / "src"
    d.mkdir(exist_ok=True)
    (d / "manifest.json").write_text(json.dumps({
        "name": name, "version": "1.0.0", "permissions": perms or ["fs_read"],
    }), encoding="utf-8")
    (d / f"{name}_plugin.py").write_text("def t():\n    return 'ok'\n", encoding="utf-8")
    return d


def test_install_dir():
    base = _sandbox()
    try:
        from core import plugin_install as pi
        src = _mk_plugin_dir(base)
        r = pi.install_dir(str(src))
        assert r.get("ok") is True, r
        assert r["name"] == "meteo2"
        assert (base / "plugins" / "meteo2" / "manifest.json").is_file()
        assert len(pi.list_installed()) == 1
    finally:
        _cleanup(base)


def test_install_dir_manifest_absent():
    base = _sandbox()
    try:
        from core import plugin_install as pi
        d = base / "src"
        d.mkdir(exist_ok=True)
        (d / "rogue.py").write_text("x=1", encoding="utf-8")
        r = pi.install_dir(str(d))
        assert r.get("ok") is False
        assert "manifest" in r.get("error", "")
    finally:
        _cleanup(base)


def test_zip_manifest_invalide_refuse():
    base = _sandbox()
    try:
        from core import plugin_install as pi
        z = base / "bad.zip"
        with zipfile.ZipFile(z, "w") as zf:
            zf.writestr("manifest.json", json.dumps({
                "name": "bad", "version": "1.0.0", "permissions": ["net", "exec"],
            }))
            zf.writestr("bad_plugin.py", "x=1")
        r = pi.install(str(z))
        assert r.get("ok") is False
        assert "permissions" in r.get("error", "")
    finally:
        _cleanup(base)


def test_zip_signature_alteree_refuse():
    base = _sandbox()
    try:
        from core import plugin_install as pi
        import hashlib
        man = {"name": "signe", "version": "1.0.0", "permissions": ["fs_read"]}
        man["hash"] = "fauxhash"
        z = base / "signe.zip"
        with zipfile.ZipFile(z, "w") as zf:
            zf.writestr("manifest.json", json.dumps(man))
            zf.writestr("signe_plugin.py", "def t(): return 1")
        r = pi.install(str(z), verify_signature=True)
        assert r.get("ok") is False
        assert "signature" in r.get("error", "")
    finally:
        _cleanup(base)


def test_uninstall():
    base = _sandbox()
    try:
        from core import plugin_install as pi
        src = _mk_plugin_dir(base)
        r = pi.install_dir(str(src))
        assert r.get("ok") is True
        u = pi.uninstall("meteo2")
        assert u.get("ok") is True, u
        assert not (base / "plugins" / "meteo2").exists()
        assert pi.list_installed() == []
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_install_dir()
    test_install_dir_manifest_absent()
    test_zip_manifest_invalide_refuse()
    test_zip_signature_alteree_refuse()
    test_uninstall()
    print("OK — test_v159_plugin_install standalone passed")