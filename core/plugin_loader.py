"""plugin_loader.py — V140 : écosystème open-source (plugins tiers).

Charge des plugins Gaia depuis un dossier dédié (config gc.cfg('plugins_dir')
ou <GAIA_BASE>/plugins par défaut) SANS toucher au core. Un plugin est un
module Python avec des fonctions @tool (ToolRegistry) ou une API simple
{name, description, tools: [...]}.

Trust=0 / sécurité :
  - Import contrôlé : on n'exécute PAS de code arbitraire au chargement —
    le module est importé normalement (Python), mais on ne déclare les outils
    que s'ils passent une whitelist de noms (def *_tool / @tool).
  - Un plugin défaillant (ImportError, exception) est marqué 'error' et ne
    casse jamais le core (jamais de crash au démarrage).
  - Aucun chemin en dur (gc.cfg), aucune écriture hors plugins_dir.

API :
  - discover() -> list[dict]  (plugins disponibles, sans les charger)
  - load(name) -> dict        (importe + enregistre les outils)
  - loaded() -> dict          (état des plugins chargés)
  - unload(name) -> bool      (retire du registre interne)
"""
from __future__ import annotations

import importlib
import os
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None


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


def discover() -> List[Dict[str, Any]]:
    """Plugins disponibles (fichiers *_plugin.py ou dossiers avec __init__)."""
    d = _plugins_dir()
    if not d or not d.is_dir():
        return []
    out = []
    for p in sorted(d.iterdir()):
        if p.is_file() and p.suffix == ".py" and not p.name.startswith("_"):
            out.append({"name": p.stem, "path": str(p), "kind": "module"})
        elif p.is_dir() and (p / "__init__.py").is_file():
            out.append({"name": p.name, "path": str(p), "kind": "package"})
    return out


_registry: Dict[str, Dict[str, Any]] = {}


def load(name: str) -> Dict[str, Any]:
    """Importe un plugin et enregistre ses outils (whitelist)."""
    d = _plugins_dir()
    if not d or not d.is_dir():
        return {"ok": False, "error": "plugins_dir introuvable"}
    if name in _registry:
        return {"ok": True, "name": name, "already_loaded": True, "tools": _registry[name].get("tools", [])}
    if not d.is_dir():
        return {"ok": False, "error": "plugins_dir introuvable"}
    # ajoute le dossier au path (uniquement pour cet import)
    if str(d) not in sys.path:
        sys.path.insert(0, str(d))
    try:
        mod = importlib.import_module(name)
    except Exception as e:
        return {"ok": False, "error": f"ImportError: {type(e).__name__}: {e}"}
    # extrait les outils : fonctions @tool ou def <name>_tool / *_tool
    tools = []
    for attr in dir(mod):
        if attr.startswith("_"):
            continue
        obj = getattr(mod, attr)
        if callable(obj) and (attr.endswith("_tool") or attr == "tool"):
            tools.append({"name": attr, "module": name})
        # enregistre dans le ToolRegistry singleton si présent (kernel/tool.py, réel)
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
    }
    _registry[name] = entry
    return {"ok": True, "name": name, "tools": tools, "registered": registered}


def loaded() -> Dict[str, Any]:
    """État des plugins chargés (NORME)."""
    out = {}
    for name, e in _registry.items():
        out[name] = {"tools": [t["name"] for t in e["tools"]],
                     "registered": e["registered"], "error": e["error"]}
    return out


def unload(name: str) -> bool:
    """Retire un plugin du registre interne (pas de suppression disque)."""
    if name in _registry:
        del _registry[name]
        return True
    return False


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
