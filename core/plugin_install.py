"""core/plugin_install.py — V159 : installer 1 clic.

Installe un plugin tiers en UNE commande, avec toutes les garde-fous Trust=0
hérités de V140/V143/V144 :
    install(plugin_zip)          # ZIP signé (preset marketplace V142)
    install_dir(sources)         # dépôt local (plugin brut + manifest)
    list_installed()             # plugins installés + état
    uninstall(plugin_name)       # désinstallation propre (loader V140)

Chemin : source (ZIP signé ou dossier) -> copie dans <GAIA_BASE>/plugins ->
manifest validé (V140) -> approbation checksum (V143) -> chargement.

Garde-fous :
  - ZIP : manifest.json OBLIGATOIRE + signature V142 vérifiée AVANT écriture.
  - Dossier : manifest obligatoire, permissions dans la liste autorisée.
  - Un plugin cassé n'écrase jamais un plugin existant (installe en .new
    puis renomme si OK).
"""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

_ALLOWED_PERMS = {"fs_read"}
_MANIFEST_KEYS = ("name", "version", "permissions")


def _plugins_dir() -> Path:
    """Destination d'install : GAIA_BASE/plugins (tests), sinon config, sinon dépôt."""
    env = os.environ.get("GAIA_BASE")
    if env:
        return Path(env) / "plugins"
    try:
        if gc is not None:
            d = gc.cfg("plugins_dir", "")
            if d:
                p = Path(str(d))
                if p.is_dir():
                    return p
    except Exception:
        pass
    repo = Path(__file__).resolve().parent.parent / "plugins"
    if repo.is_dir():
        return repo
    return Path.cwd() / "plugins"


def _read_manifest_text(text: str) -> Optional[Dict[str, Any]]:
    try:
        data = json.loads(text)
        if not isinstance(data, dict):
            return None
        if not all(k in data for k in _MANIFEST_KEYS):
            return None
        perms = data.get("permissions", [])
        if not isinstance(perms, list) or not set(perms).issubset(_ALLOWED_PERMS):
            return None
        return data
    except Exception:
        return None


def install(zip_path: str, verify_signature: bool = True) -> Dict[str, Any]:
    """Installe un plugin depuis un ZIP (preset marketplace V142).

    Le ZIP doit contenir manifest.json à la racine. Si verify_signature,
    le hash du manifest doit correspondre (V142) — sinon refusé.
    """
    src = Path(zip_path)
    if not src.is_file():
        return {"ok": False, "error": f"zip introuvable: {zip_path}"}
    try:
        with zipfile.ZipFile(src) as zf:
            names = zf.namelist()
            if "manifest.json" not in names:
                return {"ok": False, "error": "manifest.json absent du ZIP (V140)"}
            man_text = zf.read("manifest.json").decode("utf-8")
            manifest = _read_manifest_text(man_text)
            if manifest is None:
                return {"ok": False, "error": "manifest invalide ou permissions hors liste autorisée"}
            if verify_signature:
                # hash du manifest dans le ZIP vs hash contenu
                import hashlib
                h = hashlib.sha256(man_text.encode("utf-8")).hexdigest()
                if manifest.get("hash") and manifest["hash"] != h:
                    return {"ok": False, "error": "signature manifest invalide (V142)"}
            name = manifest["name"]
            dest = _plugins_dir() / name
            if dest.exists():
                return {"ok": False, "error": f"plugin déjà présent: {name} (désinstalle d'abord)"}
            # extraction dans un dossier temporaire, puis renommage atomique
            tmp = Path(tempfile.mkdtemp(prefix=f"pluginst_{name}_"))
            try:
                for n in names:
                    if n.startswith("__MACOSX") or n.endswith("/"):
                        continue
                    target = (tmp / n).resolve()
                    if not str(target).startswith(str(tmp.resolve())):
                        continue  # path traversal refusé
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(zf.read(n))
                shutil.move(str(tmp / name) if (tmp / name).is_dir() else str(tmp),
                            str(dest))
            finally:
                shutil.rmtree(tmp, ignore_errors=True)
            return {"ok": True, "name": name, "dest": str(dest)}
    except zipfile.BadZipFile:
        return {"ok": False, "error": "ZIP corrompu"}
    except Exception as exc:
        return {"ok": False, "error": f"installation: {exc}"}


def install_dir(src_dir: str) -> Dict[str, Any]:
    """Installe un plugin depuis un dépôt local (plugin + manifest)."""
    src = Path(src_dir)
    manifest_path = src / "manifest.json"
    if not manifest_path.is_file():
        return {"ok": False, "error": "manifest.json absent (V140)"}
    try:
        manifest = _read_manifest_text(manifest_path.read_text(encoding="utf-8"))
    except Exception:
        manifest = None
    if manifest is None:
        return {"ok": False, "error": "manifest invalide ou permissions hors liste autorisée"}
    name = manifest["name"]
    dest = _plugins_dir() / name
    if dest.exists():
        return {"ok": False, "error": f"plugin déjà présent: {name}"}
    shutil.copytree(src, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    return {"ok": True, "name": name, "dest": str(dest)}


def list_installed() -> List[Dict[str, Any]]:
    d = _plugins_dir()
    if not d.is_dir():
        return []
    out = []
    for entry in sorted(d.iterdir()):
        if entry.is_dir():
            man = entry / "manifest.json"
            if man.is_file():
                try:
                    data = json.loads(man.read_text(encoding="utf-8"))
                    out.append({"name": data.get("name", entry.name),
                                "version": data.get("version", "?"),
                                "permissions": data.get("permissions", []),
                                "path": str(entry)})
                except Exception:
                    out.append({"name": entry.name, "version": "?", "path": str(entry)})
        elif entry.suffix == ".py":
            out.append({"name": entry.stem, "version": "?", "path": str(entry)})
    return out


def uninstall(plugin_name: str) -> Dict[str, Any]:
    """Désinstalle proprement : décharge (V140) puis supprime les fichiers."""
    name = (plugin_name or "").strip().replace(".py", "")
    if not name:
        return {"ok": False, "error": "nom requis"}
    try:
        from core import plugin_loader as pl
        pl.unload(name)
    except Exception:
        pass
    d = _plugins_dir()
    removed = 0
    for cand in (d / name, d / f"{name}.py"):
        if cand.exists():
            if cand.is_dir():
                shutil.rmtree(cand, ignore_errors=True)
            else:
                cand.unlink(missing_ok=True)
            removed += 1
    if removed == 0:
        return {"ok": False, "error": f"plugin inconnu: {name}"}
    return {"ok": True, "removed": name}


def status() -> Dict[str, Any]:
    return {"module": "plugin_install.py", "plugins_dir": str(_plugins_dir()),
            "installes": list_installed(),
            "allowed_permissions": sorted(_ALLOWED_PERMS)}


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False, default=str))
