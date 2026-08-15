"""
backup_integrity.py - Sauvegarde locale avec vérification d'intégrité (Gaia).

Inspiré de Projet-JARVIS (MIT), même ADN 100% offline / privacy.
Sauvegarde les dossiers sensibles de gc.cfg("base", str(gc.GAIA_BASE)") (faces / models / voix) vers un
dossier de destination local, en calculant un hash SHA256 par fichier et en
consignant un manifest JSON. verify_backup() recalcule les hash et compare au
manifest pour détecter toute corruption / altération.

Aucune dépendance réseau. Tout reste sur disque local.
"""
import os
import json
import shutil
import hashlib


MANIFEST_NAME = "manifest.json"


def _sha256(path: str, chunk: int = 65536) -> str:
    """Retourne le hash SHA256 hexadécimal d'un fichier (lecture par blocs)."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def backup(src_dirs, dest: str) -> dict:
    """Sauvegarde une liste de dossiers sources vers `dest` avec manifest.

    Args:
        src_dirs: liste de chemins de dossiers à sauvegarder (ex: faces/models/voix).
        dest: dossier de destination local.

    Returns:
        dict manifest {"files": {rel_path: {"sha256":..., "size":...}}, "count": n}.
    """
    if isinstance(src_dirs, str):
        src_dirs = [src_dirs]
    os.makedirs(dest, exist_ok=True)
    manifest = {"files": {}, "count": 0}
    for src in src_dirs:
        if not os.path.isdir(src):
            continue
        label = os.path.basename(os.path.normpath(src))
        for root, _dirs, files in os.walk(src):
            for name in files:
                abs_src = os.path.join(root, name)
                rel = os.path.join(label, os.path.relpath(abs_src, src))
                rel = rel.replace("\\", "/")
                abs_dest = os.path.join(dest, rel)
                os.makedirs(os.path.dirname(abs_dest), exist_ok=True)
                shutil.copy2(abs_src, abs_dest)
                digest = _sha256(abs_dest)
                manifest["files"][rel] = {
                    "sha256": digest,
                    "size": os.path.getsize(abs_dest),
                }
    manifest["count"] = len(manifest["files"])
    with open(os.path.join(dest, MANIFEST_NAME), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    return manifest


def verify_backup(dest: str) -> dict:
    """Vérifie l'intégrité d'une sauvegarde en recalculant les hash SHA256.

    Returns:
        dict {"ok": bool, "checked": n, "missing": [...], "corrupted": [...]}.
    """
    manifest_path = os.path.join(dest, MANIFEST_NAME)
    if not os.path.isfile(manifest_path):
        return {"ok": False, "checked": 0, "missing": [], "corrupted": [],
                "error": "manifest introuvable"}
    with open(manifest_path, encoding="utf-8") as f:
        manifest = json.load(f)
    missing, corrupted, checked = [], [], 0
    for rel, meta in manifest.get("files", {}).items():
        abs_path = os.path.join(dest, rel)
        if not os.path.isfile(abs_path):
            missing.append(rel)
            continue
        checked += 1
        if _sha256(abs_path) != meta.get("sha256"):
            corrupted.append(rel)
    return {
        "ok": not missing and not corrupted,
        "checked": checked,
        "missing": missing,
        "corrupted": corrupted,
    }
