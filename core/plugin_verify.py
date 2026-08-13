"""core/plugin_verify.py — V197 : plugins vérifiés.

Étend le système de plugins (V140/V159) avec une vérification d'intégrité
et une quarantaine : chaque plugin installé doit porter une signature
(HMAC du manifest + SHA256 des fichiers). Un plugin non signé ou dont
l'intégrité échoue est mis en quarantaine (jamais chargé).

  - sign_plugin(dir, key)        : calcule HMAC + hashes, écrit .sig
  - verify_plugin(dir, key)      : valide signature + intégrité
  - quarantine(path)             : met en quarantaine (déplace)
  - status(path)                 : verified / quarantined / unsigned

Trust=0 : un plugin non vérifié N'EST JAMAIS chargé. La clé de signature
est fournie par l'appelant (jamais stockée en clair dans le repo).
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import shutil
import threading
from pathlib import Path
from typing import Any, Dict

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

_LOCK = threading.RLock()
_SIG_NAME = ".gaia_plugin.sig"
_QUARANTINE_DIR = "quarantine"


def _hash_file(p: Path) -> str:
    h = hashlib.sha256()
    h.update(p.read_bytes())
    return h.hexdigest()


def _files_hash(dir: Path) -> Dict[str, str]:
    out = {}
    for f in sorted(dir.rglob("*")):
        if f.is_file() and f.name != _SIG_NAME:
            out[str(f.relative_to(dir))] = _hash_file(f)
    return out


def sign_plugin(dir: str, key: str) -> Dict[str, Any]:
    d = Path(dir)
    if not d.is_dir():
        return {"ok": False, "error": "dossier introuvable"}
    files = _files_hash(d)
    payload = json.dumps(files, sort_keys=True, ensure_ascii=False)
    sig = hmac.new(key.encode("utf-8"), payload.encode("utf-8"),
                   hashlib.sha256).hexdigest()
    sig_data = {"files": files, "hmac": sig}
    (d / _SIG_NAME).write_text(json.dumps(sig_data, indent=2), encoding="utf-8")
    return {"ok": True, "signed": str(d / _SIG_NAME), "files": len(files)}


def verify_plugin(dir: str, key: str) -> Dict[str, Any]:
    d = Path(dir)
    sig_file = d / _SIG_NAME
    if not sig_file.exists():
        return {"ok": False, "verified": False, "status": "unsigned",
                "error": "pas de signature"}
    try:
        sig_data = json.loads(sig_file.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"ok": False, "verified": False, "status": "corrupt",
                "error": f"sig illisible: {exc}"}
    current = _files_hash(d)
    if current != sig_data.get("files", {}):
        return {"ok": False, "verified": False, "status": "tampered",
                "error": "fichiers modifiés depuis la signature"}
    payload = json.dumps(sig_data["files"], sort_keys=True, ensure_ascii=False)
    expected = hmac.new(key.encode("utf-8"), payload.encode("utf-8"),
                        hashlib.sha256).hexdigest()
    if hmac.compare_digest(expected, sig_data.get("hmac", "")):
        return {"ok": True, "verified": True, "status": "verified"}
    return {"ok": False, "verified": False, "status": "bad_signature",
            "error": "HMAC invalide (mauvaise clé ?)"}


def quarantine(path: str, base: str | None = None) -> Dict[str, Any]:
    p = Path(path)
    if not p.exists():
        return {"ok": False, "error": "chemin introuvable"}
    qdir = Path(base) / _QUARANTINE_DIR if base else (p.parent / _QUARANTINE_DIR)
    qdir.mkdir(parents=True, exist_ok=True)
    dest = qdir / p.name
    if dest.exists():
        shutil.rmtree(dest) if dest.is_dir() else dest.unlink()
    shutil.move(str(p), str(dest))
    return {"ok": True, "quarantined": str(dest)}


def status(dir: str, key: str) -> Dict[str, Any]:
    v = verify_plugin(dir, key)
    return {"ok": True, "dir": dir, "status": v.get("status", "unsigned"),
            "verified": v.get("verified", False)}


if __name__ == "__main__":
    import json
    print(json.dumps(status(".", "test"), indent=2, ensure_ascii=False))
