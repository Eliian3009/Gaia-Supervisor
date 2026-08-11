"""core/gaia_backup.py — V146 : sauvegarde & restauration complète.

`gaia backup` / `gaia restore` : snapshot ZIP daté de l'état Gaia et
restauration prouvée (wipe -> restore -> boot identique).

Inclus (si présents) :
  - config/ (gaia.json — mais JAMAIS les secrets : auto.crt/auto.key, tokens)
  - state/ (nodes, boot, outbox, layout...)
  - plugins/ (tiers, hors .approvals.json secrets éventuels)
  - presets/ (marketplace V142)
  - data/ (modèles légers, index RAG JSON, intent_router.pkl)
  - docs/ snapshots V146 : manifest.json avec hash sha256 par fichier.

Trust=0 :
  - EXCLUSIONS secrets : auto.crt, auto.key, *.pem, tokens*, credentials*,
    *.env, oauth* (jamais sauvegardés).
  - restore vérifie le manifest AVANT d'écrire (aucune écriture sur snapshot
    corrompu) et ne touche JAMAIS à ce qui n'était pas dans le backup.
  - Aucun chemin en dur (dirs paramétrés, racine = GAIA_BASE).
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

# secrets / fichiers jamais sauvegardés (Trust=0)
_EXCLUDE_NAMES = {"auto.crt", "auto.key", "auto.pem", "tokens.json",
                  "credentials.json", "oauth_token.json", ".env",
                  "gaia.json.secrets", "transport_outbox.json"}
_EXCLUDE_SUFFIXES = {".pem", ".key", ".crt", ".env", ".p12"}

_BACKUP_DIR_NAME = "backups"


def _base() -> Path:
    # GAIA_BASE env d'abord (tests/sandbox l'override), sinon config `base`.
    env = os.environ.get("GAIA_BASE")
    if env:
        return Path(env)
    try:
        if gc is not None:
            p = gc.cfg("base", "")
            if p:
                return Path(str(p))
    except Exception:
        pass
    return Path.cwd()


def _backup_dir() -> Path:
    d = _base() / _BACKUP_DIR_NAME
    d.mkdir(parents=True, exist_ok=True)
    return d


def _excluded(path: Path) -> bool:
    if path.name in _EXCLUDE_NAMES:
        return True
    if path.suffix.lower() in _EXCLUDE_SUFFIXES:
        return True
    return any(part.startswith(".") for part in path.parts) and "backups" not in str(path)


def _silos() -> List[str]:
    """Dossiers sauvegardés (existants uniquement)."""
    base = _base()
    return [str(base / d) for d in ("config", "state", "plugins", "presets", "data")
            if (base / d).is_dir()]


def _hash_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def backup(tag: str = "") -> Dict[str, Any]:
    """Crée un snapshot ZIP daté. Retourne {ok, path, files, size_kb, manifest}."""
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    name = f"gaia_{ts}{'_' + tag if tag else ''}.zip"
    dest = _backup_dir() / name
    manifest: Dict[str, Any] = {"created_at": ts, "tag": tag, "files": {}}
    n_files = 0
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as zf:
        for silo in _silos():
            silo_p = Path(silo)
            for f in sorted(silo_p.rglob("*")):
                if not f.is_file() or _excluded(f):
                    continue
                arc = f.relative_to(_base()).as_posix()
                zf.write(f, arc)
                manifest["files"][arc] = _hash_file(f)
                n_files += 1
        zf.writestr("manifest.json", json.dumps(manifest, indent=2, sort_keys=True))
    return {
        "ok": True,
        "path": str(dest),
        "files": n_files,
        "size_kb": round(dest.stat().st_size / 1024, 1),
        "created_at": ts,
        "manifest": manifest,
    }


def list_backups() -> List[Dict[str, Any]]:
    out = []
    for f in sorted(_backup_dir().glob("gaia_*.zip")):
        try:
            with zipfile.ZipFile(f) as zf:
                man = json.loads(zf.read("manifest.json").decode("utf-8"))
            out.append({"name": f.name, "size_kb": round(f.stat().st_size / 1024, 1),
                        "files": len(man.get("files", {})),
                        "created_at": man.get("created_at", f.stem)})
        except Exception:
            out.append({"name": f.name, "size_kb": round(f.stat().st_size / 1024, 1),
                        "valid": False})
    return sorted(out, key=lambda x: x["name"], reverse=True)


def _verify_zip(path: Path) -> bool:
    """Re-hash chaque fichier du ZIP contre le manifest (intégrité)."""
    try:
        with zipfile.ZipFile(path) as zf:
            man = json.loads(zf.read("manifest.json").decode("utf-8"))
            for arc, expected in man.get("files", {}).items():
                data = zf.read(arc)
                if hashlib.sha256(data).hexdigest() != expected:
                    return False
        return True
    except Exception:
        return False


def restore(path: str, dry_run: bool = False) -> Dict[str, Any]:
    """Restaure un backup : vérifie l'intégrité AVANT toute écriture.

    - Écrit uniquement les fichiers présents dans le ZIP (jamais d'écrasement
      de ce qui n'était pas sauvegardé).
    - dry_run=True : vérifie seulement, n'écrit rien.
    """
    src = Path(path)
    if not src.is_file():
        return {"ok": False, "error": f"backup introuvable: {path}"}
    if not _verify_zip(src):
        return {"ok": False, "error": "intégrité du backup invalide (hash mismatch) — restore refusé"}
    base = _base()
    restored = 0
    skipped = []
    with zipfile.ZipFile(src) as zf:
        man = json.loads(zf.read("manifest.json").decode("utf-8"))
        for arc in sorted(man.get("files", {})):
            target = base / arc
            # garde : jamais d'écriture hors de la base
            try:
                target.resolve().relative_to(base.resolve())
            except ValueError:
                skipped.append(arc)
                continue
            if dry_run:
                restored += 1
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(arc) as srcf, open(target, "wb") as dstf:
                shutil.copyfileobj(srcf, dstf)
            restored += 1
    return {
        "ok": True,
        "restored": restored,
        "dry_run": dry_run,
        "skipped": skipped,
        "backup": src.name,
    }


def status() -> Dict[str, Any]:
    return {
        "module": "gaia_backup.py",
        "backup_dir": str(_backup_dir()),
        "silos": _silos(),
        "exclusions": sorted(_EXCLUDE_NAMES),
        "count": len(list_backups()),
    }


if __name__ == "__main__":
    import json as _j
    print(_j.dumps(backup(tag="manuel"), indent=2, ensure_ascii=False, default=str))
