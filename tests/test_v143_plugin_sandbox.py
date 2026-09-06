"""tests/test_v143_plugin_sandbox.py — V143 : sandbox plugins durcie.

Valide core/plugin_loader.py (extensions V143) :
  1. execute_sandboxed() exécute une fonction plugin dans un SOUS-PROCESSUS
     isolé (cwd=plugins_dir, timeout) — résultat JSON propre.
  2. Un plugin en boucle infinie est interrompu par le timeout (pas de blocage).
  3. approve() enregistre le checksum ; un plugin modifié APRÈS approbation
     est REFUSÉ au load (Trust=0 : code figé).
  4. Les permissions sensibles (fs_write/net/exec) exigent l'approbation.

Sans réseau, sans Ollama. Dossiers temp isolés (aucun chemin en dur).
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import core.plugin_loader as pl

_ORIG_PLUGINS_DIR = pl._plugins_dir


def _tmp_plugins():
    d = Path(tempfile.mkdtemp(prefix="hv_sandbox_"))
    pl._plugins_dir = lambda: d
    return d


def _restore():
    pl._plugins_dir = _ORIG_PLUGINS_DIR
    for name in list(pl.loaded()):
        pl.unload(name)


def test_execute_sandboxed_sous_processus():
    """La fonction plugin tourne dans un subprocess isolé, résultat JSON."""
    d = _tmp_plugins()
    try:
        (d / "calc_plugin.py").write_text(
            "def add_tool(a: int = 0, b: int = 0):\n    return a + b\n",
            encoding="utf-8")
        (d / "manifest.json").write_text(
            '{"name": "calc_plugin", "version": "1.0.0", "permissions": ["fs_read"]}',
            encoding="utf-8")
        r = pl.execute_sandboxed("calc_plugin", "add_tool", 2, 5)
        assert r.get("ok") is True, r
        assert r.get("result") == 7, r
        # avec kwargs
        r2 = pl.execute_sandboxed("calc_plugin", "add_tool", a=10, b=32)
        assert r2.get("ok") is True and r2["result"] == 42, r2
    finally:
        import shutil; shutil.rmtree(d, ignore_errors=True)
        _restore()


def test_sandbox_timeout_bloque():
    """Boucle infinie dans le plugin -> timeout, jamais de blocage."""
    d = _tmp_plugins()
    try:
        (d / "loop_plugin.py").write_text(
            "def hang_tool():\n    while True:\n        pass\n",
            encoding="utf-8")
        (d / "manifest.json").write_text(
            '{"name": "loop_plugin", "version": "1.0.0", "permissions": ["fs_read"]}',
            encoding="utf-8")
        r = pl.execute_sandboxed("loop_plugin", "hang_tool", timeout=2.0)
        assert r.get("ok") is False, r
        assert "timeout" in r.get("error", ""), r
    finally:
        import shutil; shutil.rmtree(d, ignore_errors=True)
        _restore()


def test_sandbox_erreur_captee():
    """Exception dans le plugin -> {ok: False, error}, pas de crash."""
    d = _tmp_plugins()
    try:
        (d / "err_plugin.py").write_text(
            "def boom_tool():\n    raise ValueError('explose')\n",
            encoding="utf-8")
        (d / "manifest.json").write_text(
            '{"name": "err_plugin", "version": "1.0.0", "permissions": ["fs_read"]}',
            encoding="utf-8")
        r = pl.execute_sandboxed("err_plugin", "boom_tool")
        assert r.get("ok") is False, r
        assert "explose" in r.get("error", ""), r
    finally:
        import shutil; shutil.rmtree(d, ignore_errors=True)
        _restore()


def test_approbation_fige_le_code():
    """Plugin approuvé puis MODIFIÉ -> load refusé (checksum changé)."""
    d = _tmp_plugins()
    try:
        (d / "frozen_plugin.py").write_text(
            "def ok_tool():\n    return 'v1'\n",
            encoding="utf-8")
        (d / "manifest.json").write_text(
            '{"name": "frozen_plugin", "version": "1.0.0", "permissions": ["fs_read"]}',
            encoding="utf-8")
        # approbation (permissions non sensibles mais on fige le code quand même)
        ap = pl.approve("frozen_plugin")
        assert ap.get("ok") is True, ap
        # load OK avec le code d'origine
        r1 = pl.load("frozen_plugin")
        assert r1.get("ok") is True, r1
        pl.unload("frozen_plugin")  # pour forcer un re-load frais
        # modification du code APRÈS approbation
        (d / "frozen_plugin.py").write_text(
            "def ok_tool():\n    return 'v2'  # modifié après approbation\n",
            encoding="utf-8")
        r2 = pl.load("frozen_plugin")
        assert r2.get("ok") is False, r2
        assert "modifié" in r2.get("error", ""), r2
        # ré-approbation explicite -> rechargé OK
        ap2 = pl.approve("frozen_plugin")
        assert ap2.get("ok") is True
        r3 = pl.load("frozen_plugin")
        assert r3.get("ok") is True, r3
    finally:
        import shutil; shutil.rmtree(d, ignore_errors=True)
        _restore()


def test_permission_sensible_requiert_approbation():
    """fs_write/net/exec sans approbation -> load refusé."""
    d = _tmp_plugins()
    orig_allowed = pl.DEFAULT_ALLOWED_PERMISSIONS
    try:
        # autorise net globalement (sinon bloqué AVANT l'approbation)
        pl.DEFAULT_ALLOWED_PERMISSIONS = {"fs_read", "net"}
        (d / "net_plugin.py").write_text(
            "def fetch_tool():\n    return 'données'\n",
            encoding="utf-8")
        (d / "manifest.json").write_text(
            '{"name": "net_plugin", "version": "1.0.0", "permissions": ["fs_read", "net"]}',
            encoding="utf-8")
        r = pl.load("net_plugin")
        assert r.get("ok") is False, r
        assert "approbation" in r.get("error", ""), r
        # après approve() -> load OK
        ap = pl.approve("net_plugin")
        assert ap.get("ok") is True
        assert "net" in ap.get("sandbox", []), ap
        r2 = pl.load("net_plugin")
        assert r2.get("ok") is True, r2
    finally:
        pl.DEFAULT_ALLOWED_PERMISSIONS = orig_allowed
        import shutil; shutil.rmtree(d, ignore_errors=True)
        _restore()


if __name__ == "__main__":
    test_execute_sandboxed_sous_processus()
    test_sandbox_timeout_bloque()
    test_sandbox_erreur_captee()
    test_approbation_fige_le_code()
    test_permission_sensible_requiert_approbation()
    print("OK — test_v143_plugin_sandbox standalone passed")
