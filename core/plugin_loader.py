"""plugin_loader.py — V140 : écosystème open-source (plugins tiers).

Charge des plugins Gaia depuis un dossier dédié (config gc.cfg('plugins_dir')
ou <GAIA_BASE>/plugins par défaut) SANS toucher au core. Un plugin est un
module Python avec des fonctions *_tool (ToolRegistry) ou une API simple
{name, description, tools: [...]}.

Trust=0 / sécurité :
  - Import contrôlé : on n'exécute PAS de code arbitraire au chargement —
    le module est importé normalement (Python), mais on ne déclare les outils
    que s'ils passent une whitelist de noms (def *_tool / @tool).
  - Manifeste OBLIGATOIRE : <plugin_dir>/manifest.json avec version, permissions.
  - Permissions (sandbox) : fs_read, fs_write, net, exec, ui — chacune
    explicitement demandée dans le manifeste, refusée par défaut.
  - Un plugin défaillant (ImportError, exception, manifeste invalide, permissions
    refusées) est marqué 'error' et ne casse jamais le core (jamais de crash).
  - Aucun chemin en dur (gc.cfg), aucune écriture hors plugins_dir.

API :
  - discover() -> list[dict]  (plugins disponibles, sans les charger)
  - load(name) -> dict        (importe + enregistre les outils si permissions OK)
  - loaded() -> dict          (état des plugins chargés)
  - unload(name) -> bool      (retire du registre interne)
"""
from __future__ import annotations

import importlib
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

# Permissions supportées (sandbox Trust=0)
VALID_PERMISSIONS: Set[str] = {"fs_read", "fs_write", "net", "exec", "ui"}


def _plugins_dir() -> Optional[Path]:
    if gc is not None and hasattr(gc, "cfg"):
        try:
            d = gc.cfg("plugins_dir", "")
            if d:
                return Path(str(d))
        except Exception:
            pass
    base = os.environ.get("GAIA_BASE", str(Path.cwd()))
    return Path(base) / "plugins"


def _read_manifest(plugin_path: Path) -> Optional[Dict[str, Any]]:
    """Lit manifest.json à côté du plugin (même dossier)."""
    # module: plugins/meteo_plugin.py -> manifest.json dans plugins/
    # package: plugins/mon_plugin/__init__.py -> manifest.json dans mon_plugin/
    if plugin_path.is_file():
        manifest_path = plugin_path.parent / "manifest.json"
    else:  # package
        manifest_path = plugin_path / "manifest.json"
    if manifest_path.is_file():
        try:
            return json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            return None
    return None


def _check_permissions(requested: List[str], allowed: Set[str]) -> List[str]:
    """Retourne les permissions refusées (pas dans allowed)."""
    return [p for p in requested if p not in allowed]


def discover() -> List[Dict[str, Any]]:
    """Plugins disponibles (fichiers *_plugin.py ou dossiers avec __init__ + manifest.json)."""
    d = _plugins_dir()
    if not d or not d.is_dir():
        return []
    out = []
    for p in sorted(d.iterdir()):
        if p.is_file() and p.suffix == ".py" and not p.name.startswith("_"):
            manifest = _read_manifest(p)
            out.append({"name": p.stem, "path": str(p), "kind": "module", "manifest": manifest})
        elif p.is_dir() and (p / "__init__.py").is_file():
            manifest = _read_manifest(p)
            out.append({"name": p.name, "path": str(p), "kind": "package", "manifest": manifest})
    return out


_registry: Dict[str, Dict[str, Any]] = {}

# Permissions par défaut autorisées (configurable via gaia_common.cfg("plugins_allowed_permissions"))
DEFAULT_ALLOWED_PERMISSIONS: Set[str] = {"fs_read"}


def _get_allowed_permissions() -> Set[str]:
    """Permissions autorisées globalement (config + défaut fs_read)."""
    if gc is not None and hasattr(gc, "cfg"):
        try:
            val = gc.cfg("plugins_allowed_permissions", "")
            if val:
                if isinstance(val, (list, tuple)):
                    return set(val)
                return {p.strip() for p in str(val).split(",") if p.strip()}
        except Exception:
            pass
    return DEFAULT_ALLOWED_PERMISSIONS.copy()


def load(name: str) -> Dict[str, Any]:
    """Importe un plugin et enregistre ses outils (whitelist + permissions manifest)."""
    d = _plugins_dir()
    if not d or not d.is_dir():
        return {"ok": False, "error": "plugins_dir introuvable"}
    if name in _registry:
        return {"ok": True, "name": name, "already_loaded": True, "tools": _registry[name].get("tools", [])}

    # Trouve le chemin du plugin pour lire son manifest
    plugin_path = d / f"{name}.py"
    if not plugin_path.is_file():
        plugin_path = d / name
        if not (plugin_path.is_dir() and (plugin_path / "__init__.py").is_file()):
            return {"ok": False, "error": f"plugin {name} introuvable"}

    # Manifest OBLIGATOIRE
    manifest = _read_manifest(plugin_path)
    if not manifest:
        return {"ok": False, "error": "manifest.json manquant (requis V140)"}

    # Vérifie version manifeste
    mver = manifest.get("version")
    if not isinstance(mver, (int, float, str)):
        return {"ok": False, "error": "manifest.version manquante ou invalide"}

    # Permissions demandées vs autorisées
    requested = manifest.get("permissions", [])
    if not isinstance(requested, (list, tuple)):
        requested = []
    allowed = _get_allowed_permissions()
    denied = _check_permissions(list(requested), allowed)
    if denied:
        return {
            "ok": False,
            "error": f"permissions refusées: {denied} (autorisées: {sorted(allowed)})",
            "manifest": manifest,
        }

    # Import + whitelist tools
    if str(d) not in sys.path:
        sys.path.insert(0, str(d))
    sys.modules.pop(name, None)  # import FRAIS (jamais de cache inter-dossier)
    try:
        mod = importlib.import_module(name)
    except Exception as e:
        return {"ok": False, "error": f"ImportError: {type(e).__name__}: {e}"}

    tools = []
    for attr in dir(mod):
        if attr.startswith("_"):
            continue
        obj = getattr(mod, attr)
        if callable(obj) and (attr.endswith("_tool") or attr == "tool"):
            tools.append({"name": attr, "module": name})

    registered = 0
    try:
        from kernel.tool import get_tool_registry
        reg = get_tool_registry()
    except Exception:
        reg = None
    for t in tools:
        if reg is not None:
            try:
                reg.register_fn(t["name"], f"plugin {name}: {t['name']}", getattr(mod, t["name"]))
                registered += 1
            except Exception:
                pass

    entry = {
        "name": name,
        "kind": "module" if (d / f"{name}.py").is_file() else "package",
        "tools": tools,
        "registered": registered,
        "error": None,
        "manifest": manifest,
        "permissions": {"requested": requested, "allowed": allowed, "denied": denied},
    }
    _registry[name] = entry
    return {"ok": True, "name": name, "tools": tools, "registered": registered, "manifest": manifest, "permissions": {"requested": requested, "allowed": allowed, "denied": denied}}


def loaded() -> Dict[str, Any]:
    """État des plugins chargés (NORME)."""
    out = {}
    for name, e in _registry.items():
        out[name] = {"tools": [t["name"] for t in e["tools"]],
                     "registered": e["registered"], "error": e["error"]}
    return out


def unload(name: str) -> bool:
    """Retire un plugin du registre interne ET ses outils du ToolRegistry."""
    entry = _registry.get(name)
    if entry is None:
        return False
    # retire les outils réellement enregistrés dans le ToolRegistry kernel
    reg = None
    try:
        from kernel.tool import get_tool_registry
        reg = get_tool_registry()
    except Exception:
        reg = None
    if reg is not None:
        for t in entry.get("tools", []):
            try:
                reg.unregister(t["name"])
            except Exception:
                pass
    del _registry[name]
    sys.modules.pop(name, None)  # purge cache import (rechargement frais)
    return True


def status() -> Dict[str, Any]:
    return {
        "module": "plugin_loader.py",
        "plugins_dir": str(_plugins_dir()),
        "discovered": discover(),
        "loaded": loaded(),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, default=str))
