"""archive_manager.py - M11 : coffre-fort d'archivage des silos d'apprentissage.

Snapshot periodique des memoires de Gaia (identite visuelle + connaissance +
corpus RAG) vers gc.cfg("base", str(gc.GAIA_BASE)")\\<timestamp>\\, avec manifest d'integrite
(reutilise backup_integrity). 100% offline.

Les silos archives ne sont JAMAIS modifies par le fonctionnement courant :
c'est une sauvegarde froide, pas une base active.
"""
import os
import time
from datetime import datetime

import backup_integrity as bi
import gaia_common as gc  # NORME: tout chemin passe par gc.cfg (aucun en dur)

BASE_GAIA = gc.cfg("base", str(gc.GAIA_BASE)")
ARCHIVE_DIR = os.path.join(BASE_GAIA, "archive")

# silos d'apprentissage a preserver (identite, connaissance, corpus)
SILOS = [
    os.path.join(BASE_GAIA, "faces", "known"),
    os.path.join(BASE_GAIA, "memory"),
    os.path.join(BASE_GAIA, "logs"),
]


def snapshot(tag: str = "") -> dict:
    """Archive les silos dans archive/<ts>/. Retourne le resume manifest."""
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    dest = os.path.join(ARCHIVE_DIR, f"{ts}{('_'+tag) if tag else ''}")
    manifest = bi.backup(SILOS, dest)
    manifest["ts"] = ts
    manifest["dest"] = dest
    return manifest


def list_snapshots() -> list:
    """Liste les snapshots dispo (dossiers archive/<ts>_*)."""
    if not os.path.isdir(ARCHIVE_DIR):
        return []
    out = []
    for name in sorted(os.listdir(ARCHIVE_DIR)):
        full = os.path.join(ARCHIVE_DIR, name)
        if os.path.isdir(full) and os.path.isfile(os.path.join(full, "manifest.json")):
            try:
                with open(os.path.join(full, "manifest.json"), encoding="utf-8") as f:
                    m = __import__("json").load(f)
                out.append({"name": name, "count": m.get("count", 0),
                            "ts": m.get("ts", name)})
            except Exception:
                out.append({"name": name, "count": 0, "ts": name})
    return out


def verify_snapshot(name: str) -> dict:
    """Verifie l'integrite d'un snapshot (recalcule les hash)."""
    return bi.verify_backup(os.path.join(ARCHIVE_DIR, name))
