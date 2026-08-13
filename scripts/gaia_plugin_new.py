"""scripts/gaia_plugin_new.py — V144 : Plugin SDK — générateur de plugins.

Crée un squelette de plugin Gaia fonctionnel en 2 min :
    python scripts/gaia_plugin_new.py mon_plugin \
        --desc "Ma description" --perms fs_read

Génère dans <plugins_dir> (config `plugins_dir`, défaut <base>/plugins) :
    mon_plugin/
      __init__.py          (docstring)
      mon_plugin.py        (module principal, 2 outils *_tool)
      manifest.json        (V140 : version + permissions)

Le plugin généré est immédiatement découvrable (discover) et chargeable
(load) — et son manifest respecte la sandbox V143 (permissions déclarées,
approbation requise pour fs_write/net/exec).

Usage :
    python scripts/gaia_plugin_new.py <nom> [--desc "..."] [--perms p1,p2]
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

# Permissions valides (sandbox V140/V143)
VALID_PERMS = {"fs_read", "fs_write", "net", "exec", "ui"}
DEFAULT_PERMS = ["fs_read"]

TEMPLATE_PLUGIN = '''"""{name}_plugin.py — plugin Gaia généré par scripts/gaia_plugin_new.py.

{desc}
Exposé au ToolRegistry via la whitelist *_tool (V140). Permissions déclarées
dans manifest.json — les permissions sensibles (fs_write/net/exec) exigent
une approbation explicite (V143, plugin_loader.approve()).
"""


def {name}_tool(param: str = "monde") -> str:
    """Action de démonstration : retourne un message.

    Args:
        param: texte libre.
    """
    return f"Bonjour {{param}} — plugin {name} opérationnel."


def version_tool() -> str:
    """Version du plugin (lue du manifest au chargement)."""
    return "1.0.0"
'''

TEMPLATE_INIT = '''"""Plugin {name} — {desc}"""
from .{name}_plugin import {name}_tool, version_tool

__all__ = ["{name}_tool", "version_tool"]
'''

TEMPLATE_MANIFEST = {
    "name": "{name}",
    "version": "1.0.0",
    "description": "{desc}",
    "author": "Gaia-Opal",
    "license": "MIT",
    "permissions": ["fs_read"],
    "entry": "{name}_plugin.py",
    "tools": ["{name}_tool", "version_tool"],
}


def plugins_dir() -> Path:
    """Dossier plugins (config `plugins_dir`, sinon <base>/plugins)."""
    try:
        sys.path.insert(0, str(Path.cwd()))
        import gaia_common as gc
        d = gc.cfg("plugins_dir", "")
        if d:
            return Path(str(d))
        base = Path(str(gc.cfg("base", "")) or str(gc.GAIA_BASE))
        return base / "plugins"
    except Exception:
        return Path.cwd() / "plugins"


def generate(name: str, desc: str = "", perms: list | None = None,
             dest: str | None = None) -> dict:
    """Génère un plugin complet dans le dossier plugins. Retourne un dict NORME."""
    name = (name or "").strip().lower().replace("-", "_")
    if not name or not name.replace("_", "").isalnum():
        return {"ok": False, "error": "nom invalide (alnum + _)"}
    perms = [p for p in (perms or DEFAULT_PERMS) if p in VALID_PERMS]
    if not perms:
        return {"ok": False, "error": f"permissions invalides (valides: {sorted(VALID_PERMS)})"}
    d = Path(dest) if dest else plugins_dir()
    target = d / name
    if target.exists():
        return {"ok": False, "error": f"plugin {name} déjà présent"}
    target.mkdir(parents=True, exist_ok=True)

    desc_clean = (desc or f"Plugin Gaia {name}").strip()
    # manifest (avec description échappée pour JSON)
    manifest = json.loads(
        json.dumps(TEMPLATE_MANIFEST).replace("{name}", name)
        .replace("{desc}", desc_clean).replace("{name}_plugin.py", f"{name}_plugin.py"))
    manifest["permissions"] = perms
    manifest["created_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")

    (target / f"{name}_plugin.py").write_text(
        TEMPLATE_PLUGIN.format(name=name, desc=desc_clean), encoding="utf-8")
    (target / "__init__.py").write_text(
        TEMPLATE_INIT.format(name=name, desc=desc_clean), encoding="utf-8")
    (target / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    return {
        "ok": True,
        "name": name,
        "path": str(target),
        "files": [f.name for f in sorted(target.iterdir())],
        "permissions": perms,
        "next": f"python -m pytest tests/test_v144_plugin_sdk.py  # puis load via UI Plugins",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Générateur de plugins Gaia (V144)")
    ap.add_argument("name", help="nom du plugin (alnum + _)")
    ap.add_argument("--desc", default="", help="description courte")
    ap.add_argument("--perms", default=",".join(DEFAULT_PERMS),
                    help=f"permissions séparées par virgules (valides: {','.join(sorted(VALID_PERMS))})")
    ap.add_argument("--dest", default=None, help="dossier de destination (défaut: plugins_dir)")
    args = ap.parse_args()
    perms = [p.strip() for p in args.perms.split(",") if p.strip()]
    r = generate(args.name, desc=args.desc, perms=perms, dest=args.dest)
    import json as _json
    print(_json.dumps(r, indent=2, ensure_ascii=False))
    return 0 if r.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
