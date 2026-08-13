"""tests/test_v140_plugin_loader.py — V140 écosystème (plugins tiers).

Volume 5 du plan long terme. Valide core.plugin_loader.py : discover() liste
les plugins, load() importe + enregistre les outils (*_tool whitelist, helper
exclu), un plugin cassé produit une erreur propre (jamais de crash core),
loaded()/unload() fonctionnent. Trust=0 : dossier plugins temp isolé, aucune
exécution de code distant, aucun chemin en dur.

Usage :
    python tests/test_v140_plugin_loader.py
    python -m pytest tests/test_v140_plugin_loader.py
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

import core.plugin_loader as pl

_ORIG_PLUGINS_DIR = pl._plugins_dir  # restauration systématique (session-safe)


def _temp_plugins():
    d = Path(tempfile.mkdtemp(prefix="hv_plugins_"))
    # Plugin valide avec manifest
    (d / "meteo_plugin.py").write_text(
        "def meteo_tool(ville: str):\n    return f'meteo {ville}: 20C'\n"
        "def helper(): return 'pas un outil'\n",
        encoding="utf-8",
    )
    (d / "manifest.json").write_text(
        '{"name": "meteo_plugin", "version": "1.0.0", "permissions": ["fs_read"]}',
        encoding="utf-8",
    )
    # Plugin cassé sans manifest (pour test graceful error)
    (d / "broken_plugin.py").write_text("raise RuntimeError('casse')\n", encoding="utf-8")
    # Pas de manifest pour broken_plugin -> load doit échouer proprement
    pl._plugins_dir = lambda: d
    return d


def _restore_plugins_dir():
    """Restaure _plugins_dir original pour ne pas polluer les autres tests."""
    pl._plugins_dir = _ORIG_PLUGINS_DIR


def test_discover_finds_plugins():
    d = _temp_plugins()
    try:
        names = {x["name"] for x in pl.discover()}
        assert "meteo_plugin" in names
        assert "broken_plugin" in names
    finally:
        import shutil; shutil.rmtree(d, ignore_errors=True)
        _restore_plugins_dir()


def test_load_registers_tools_only():
    d = _temp_plugins()
    try:
        r = pl.load("meteo_plugin")
        assert r.get("ok") is True
        tool_names = [t["name"] for t in r["tools"]]
        assert "meteo_tool" in tool_names
        assert "helper" not in tool_names  # whitelist *_tool
        assert pl.unload("meteo_plugin") is True
    finally:
        import shutil; shutil.rmtree(d, ignore_errors=True)
        _restore_plugins_dir()


def test_broken_plugin_graceful():
    d = _temp_plugins()
    try:
        r = pl.load("broken_plugin")
        assert r.get("ok") is False
        assert "error" in r
    finally:
        import shutil; shutil.rmtree(d, ignore_errors=True)
        _restore_plugins_dir()


def test_loaded_and_unload():
    d = _temp_plugins()
    try:
        pl.load("meteo_plugin")
        assert "meteo_plugin" in pl.loaded()
        assert pl.unload("meteo_plugin") is True
        assert "meteo_plugin" not in pl.loaded()
    finally:
        import shutil; shutil.rmtree(d, ignore_errors=True)
        _restore_plugins_dir()


if __name__ == "__main__":
    test_discover_finds_plugins()
    test_load_registers_tools_only()
    test_broken_plugin_graceful()
    test_loaded_and_unload()
    print("OK — test_v140_plugin_loader standalone passed")
