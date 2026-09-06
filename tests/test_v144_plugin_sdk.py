"""tests/test_v144_plugin_sdk.py — V144 : Plugin SDK — générateur.

Valide scripts/gaia_plugin_new.py (importé comme module) :
  1. generate() crée un plugin complet (module + __init__ + manifest) dans
     un dossier temp.
  2. Le plugin généré est DÉCOUVRABLE (plugin_loader.discover) et CHARGEABLE
     (load) avec ses outils *_tool enregistrés.
  3. Les permissions invalides et les noms invalides sont refusés.
  4. Permissions sensibles (net) -> manifest correct + approbation requise.

Sans réseau, sans Ollama. Dossier temp isolé.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import core.plugin_loader as pl

_ORIG_PLUGINS_DIR = pl._plugins_dir


def _gen(name, **kw):
    """Appelle le générateur (module scripts.gaia_plugin_new) dans un dossier temp."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "gaia_plugin_new_mod", str(ROOT / "scripts" / "gaia_plugin_new.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["gaia_plugin_new_mod"] = mod
    spec.loader.exec_module(mod)
    d = Path(tempfile.mkdtemp(prefix="hv_sdk_"))
    pl._plugins_dir = lambda: d
    return mod, d, mod.generate(name, dest=str(d), **kw)


def _restore():
    pl._plugins_dir = _ORIG_PLUGINS_DIR
    for n in list(pl.loaded()):
        pl.unload(n)


def test_generation_fichiers_complets():
    """generate() crée module + __init__ + manifest."""
    mod, d, r = _gen("salut", desc="Plugin de test")
    try:
        assert r.get("ok") is True, r
        target = Path(r["path"])
        assert (target / "salut_plugin.py").is_file()
        assert (target / "__init__.py").is_file()
        assert (target / "manifest.json").is_file()
        import json
        man = json.loads((target / "manifest.json").read_text(encoding="utf-8"))
        assert man["name"] == "salut"
        assert man["permissions"] == ["fs_read"]
        assert man["tools"] == ["salut_tool", "version_tool"]
    finally:
        import shutil; shutil.rmtree(d, ignore_errors=True)
        _restore()


def test_plugin_genere_decouvert_et_charge():
    """Le plugin généré est découvrable ET chargeable (outils enregistrés)."""
    mod, d, r = _gen("calcul", desc="Plugin calcul")
    try:
        assert r.get("ok") is True
        names = {p["name"] for p in pl.discover()}
        assert "calcul" in names, names
        lr = pl.load("calcul")
        assert lr.get("ok") is True, lr
        tools = [t["name"] for t in lr["tools"]]
        assert "calcul_tool" in tools and "version_tool" in tools, tools
        # appel réel via la sandbox V143 (sous-processus)
        sr = pl.execute_sandboxed("calcul", "calcul_tool", "Gaia")
        assert sr.get("ok") is True, sr
        assert "Bonjour Gaia" in str(sr.get("result", "")), sr
    finally:
        import shutil; shutil.rmtree(d, ignore_errors=True)
        _restore()


def test_permissions_personnalisees_et_sensibles():
    """--perms net -> manifest correct ; chargement exige approbation (V143)."""
    import json
    orig_allowed = pl.DEFAULT_ALLOWED_PERMISSIONS
    mod, d, r = _gen("netplug", perms=["fs_read", "net"])
    try:
        pl.DEFAULT_ALLOWED_PERMISSIONS = {"fs_read", "net"}
        assert r.get("ok") is True, r
        man = json.loads((Path(r["path"]) / "manifest.json").read_text(encoding="utf-8"))
        assert "net" in man["permissions"]
        # sans approbation -> refusé (sandbox V143)
        lr = pl.load("netplug")
        assert lr.get("ok") is False, lr
        assert "approbation" in lr.get("error", ""), lr
    finally:
        pl.DEFAULT_ALLOWED_PERMISSIONS = orig_allowed
        import shutil; shutil.rmtree(d, ignore_errors=True)
        _restore()


def test_noms_et_permissions_invalides_refuses():
    """Nom mal formé et permissions inconnues -> refus."""
    d = Path(tempfile.mkdtemp(prefix="hv_sdk3_"))
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "gaia_plugin_new_mod2", str(ROOT / "scripts" / "gaia_plugin_new.py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules["gaia_plugin_new_mod2"] = mod
        spec.loader.exec_module(mod)
        r1 = mod.generate("mauvais nom!", dest=str(d))
        assert r1.get("ok") is False, r1
        r2 = mod.generate("okplug", perms=["hack"], dest=str(d))
        assert r2.get("ok") is False, r2
        r3 = mod.generate("", dest=str(d))
        assert r3.get("ok") is False, r3
    finally:
        import shutil; shutil.rmtree(d, ignore_errors=True)
        _restore()


if __name__ == "__main__":
    test_generation_fichiers_complets()
    test_plugin_genere_decouvert_et_charge()
    test_permissions_personnalisees_et_sensibles()
    test_noms_et_permissions_invalides_refuses()
    print("OK — test_v144_plugin_sdk standalone passed")
