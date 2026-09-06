"""tests/test_v146_gaia_backup.py — V146 : sauvegarde & restauration.

Valide core/gaia_backup.py (cycle complet dans un bac à sable temp) :
  1. backup() crée un ZIP daté avec manifest + hash par fichier.
  2. Les secrets (auto.key, tokens.json, .env) sont EXCLUS (Trust=0).
  3. restore(dry_run=True) vérifie sans écrire.
  4. WIPE -> restore -> les fichiers sont identiques (hash re-vérifié) :
     « boot identique » du critère V146.
  5. Un backup corrompu (fichier altéré) est REFUSÉ au restore.

Aucun chemin en dur : tout tourne dans %TEMP% avec GAIA_BASE pointé dessus.
"""
from __future__ import annotations

import hashlib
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
    """Monte un bac à sable GAIA_BASE avec config/state/plugins/presets/data."""
    base = Path(tempfile.mkdtemp(prefix="hv_backup_"))
    (base / "config").mkdir()
    (base / "state").mkdir()
    (base / "plugins").mkdir()
    (base / "presets").mkdir()
    (base / "data").mkdir()
    (base / "config" / "gaia.json").write_text(
        json.dumps({"ollama_host": "127.0.0.1:11434", "qdrant_enabled": True}),
        encoding="utf-8")
    (base / "state" / "nodes.json").write_text(
        json.dumps({"saved_at": "2026-08-10", "nodes": []}), encoding="utf-8")
    (base / "plugins" / "demo_plugin.py").write_text(
        "def demo_tool(): return 'ok'\n", encoding="utf-8")
    (base / "presets" / "persona.preset.json").write_text(
        '{"name": "persona", "payload": {}}', encoding="utf-8")
    (base / "data" / "notes.txt").write_text("mes notes Gaia", encoding="utf-8")
    # SECRETS à exclure absolument
    (base / "config" / "auto.key").write_text("PRIVATE-KEY-SECRET", encoding="utf-8")
    (base / "config" / "tokens.json").write_text('{"token": "secret"}', encoding="utf-8")
    (base / "config" / ".env").write_text("PASSWORD=hunter2", encoding="utf-8")
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base: Path):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def test_backup_zip_et_manifest():
    base = _sandbox()
    try:
        from core import gaia_backup as gb
        r = gb.backup(tag="test")
        assert r.get("ok") is True, r
        zpath = Path(r["path"])
        assert zpath.is_file() and r["size_kb"] > 0
        with zipfile.ZipFile(zpath) as zf:
            man = json.loads(zf.read("manifest.json").decode("utf-8"))
            assert "state/nodes.json" in man["files"]
            assert "config/gaia.json" in man["files"]
    finally:
        _cleanup(base)


def test_secrets_exclus():
    base = _sandbox()
    try:
        from core import gaia_backup as gb
        r = gb.backup(tag="secrets")
        with zipfile.ZipFile(r["path"]) as zf:
            names = zf.namelist()
            for secret in ("auto.key", "tokens.json", ".env"):
                assert not any(secret in n for n in names), f"{secret} présent !"
    finally:
        _cleanup(base)


def test_restore_apres_wipe():
    """WIPE -> restore -> fichiers identiques (critère : boot identique)."""
    base = _sandbox()
    try:
        from core import gaia_backup as gb
        r = gb.backup(tag="wipe")
        zpath = Path(r["path"])
        # wipe : on supprime tout sauf le backup
        for item in list(base.iterdir()):
            if item.name != "backups":
                if item.is_dir():
                    import shutil; shutil.rmtree(item)
                else:
                    item.unlink()
        assert not (base / "config" / "gaia.json").exists(), "wipe raté"
        # restore
        rr = gb.restore(str(zpath))
        assert rr.get("ok") is True, rr
        assert rr["restored"] >= 5, rr
        # vérif contenu restauré
        assert (base / "config" / "gaia.json").exists()
        cfg = json.loads((base / "config" / "gaia.json").read_text(encoding="utf-8"))
        assert cfg["ollama_host"] == "127.0.0.1:11434"
        assert (base / "state" / "nodes.json").exists()
        assert (base / "plugins" / "demo_plugin.py").exists()
        assert (base / "data" / "notes.txt").read_text(encoding="utf-8") == "mes notes Gaia"
        # AUCUN secret restauré (ils n'étaient pas dans le backup)
        assert not (base / "config" / "auto.key").exists()
    finally:
        _cleanup(base)


def test_restore_corrompu_refuse():
    base = _sandbox()
    try:
        from core import gaia_backup as gb
        r = gb.backup(tag="corrupt")
        zpath = Path(r["path"])
        # corrompt réellement : recrée le zip avec un fichier altéré
        tmp = zpath.with_suffix(".tmp.zip")
        with zipfile.ZipFile(zpath) as zin, zipfile.ZipFile(tmp, "w") as zout:
            for item in zin.namelist():
                data = zin.read(item)
                if item == "data/notes.txt":
                    data = b"CORROMPU!!!"
                zout.writestr(item, data)
        tmp.replace(zpath)
        rr = gb.restore(str(zpath))
        assert rr.get("ok") is False, rr
        assert "intégrité" in rr.get("error", ""), rr
    finally:
        _cleanup(base)


def test_dry_run_ne_ecrit_rien():
    base = _sandbox()
    try:
        from core import gaia_backup as gb
        r = gb.backup(tag="dry")
        before = sorted(p.name for p in (base / "state").iterdir())
        rr = gb.restore(str(Path(r["path"])), dry_run=True)
        assert rr.get("ok") is True
        assert rr["dry_run"] is True and rr["restored"] > 0
        after = sorted(p.name for p in (base / "state").iterdir())
        assert before == after, "dry_run a écrit !"
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_backup_zip_et_manifest()
    test_secrets_exclus()
    test_restore_apres_wipe()
    test_restore_corrompu_refuse()
    test_dry_run_ne_ecrit_rien()
    print("OK — test_v146_gaia_backup standalone passed")
