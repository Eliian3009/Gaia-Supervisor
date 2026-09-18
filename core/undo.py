"""core/undo.py — Fenetre d'annulation Trust=1 (5 minutes).

Chaque action ambre peut enregistrer un snapshot dans state/undo/.
Au-dela de la fenetre, les snapshots sont purges au boot suivant.
"""
from __future__ import annotations

import os
import shutil
import time
from pathlib import Path
from typing import Any, Optional

_UNDO_TTL_S = 300  # 5 minutes


def _base() -> Path:
    try:
        import gaia_common as gc
        return Path(str(gc.GAIA_BASE))
    except Exception:
        return Path(os.environ.get("GAIA_BASE", ".")).resolve()


def _undo_dir() -> Path:
    d = _base() / "state" / "undo"
    d.mkdir(parents=True, exist_ok=True)
    return d


def snapshot_file(token: str, path: Path) -> Optional[str]:
    """Sauvegarde l'ancien contenu d'un fichier avant ecrasement."""
    if not path.exists():
        return None
    dest = _undo_dir() / f"{token}_{path.name}.bak"
    try:
        shutil.copy2(path, dest)
        return str(dest)
    except Exception:
        return None


def snapshot_config(token: str) -> Optional[str]:
    """Sauvegarde gaia.json avant modification."""
    cfg = _base() / "config" / "gaia.json"
    if not cfg.exists():
        return None
    dest = _undo_dir() / f"{token}_gaia.json.bak"
    try:
        shutil.copy2(cfg, dest)
        return str(dest)
    except Exception:
        return None


def restore(token: str) -> dict[str, Any]:
    """Restaure les fichiers sauvegardes pour un token donne."""
    restored = []
    for bak in _undo_dir().glob(f"{token}_*.bak"):
        try:
            target_name = bak.name[len(token) + 1 : -4]
            if target_name == "gaia.json":
                target = _base() / "config" / "gaia.json"
            else:
                target = _base() / "output" / target_name
            shutil.copy2(bak, target)
            bak.unlink(missing_ok=True)
            restored.append(str(target))
        except Exception:
            continue
    return {"ok": True, "restored": restored, "count": len(restored)}


def purge_old() -> int:
    """Supprime les snapshots expires (appele au boot)."""
    now = time.time()
    removed = 0
    for bak in _undo_dir().glob("*.bak"):
        try:
            if now - bak.stat().st_mtime > _UNDO_TTL_S:
                bak.unlink()
                removed += 1
        except Exception:
            continue
    return removed
