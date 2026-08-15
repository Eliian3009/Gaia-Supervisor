#!/usr/bin/env python3
"""Génère INVENTAIRE-OUTILS.md — liste complète des outils et emplacements fichier."""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "registry" / "tools.registry.json"
OUT = ROOT / "INVENTAIRE-OUTILS.md"


def source_to_path(source: str) -> str:
    """Convertit source ToolRegistry → chemin relatif projet."""
    if not source:
        return "?"
    if source.startswith("alias:"):
        source = source.replace("alias:", "module:", 1)
    if ":" not in source:
        return source
    kind, name = source.split(":", 1)
    if kind == "module":
        # alias peut être modules.foo → foo
        short = name.split(".")[-1] if "." in name else name
        for rel in (f"modules/{short}.py", f"modules/{name}.py"):
            if (ROOT / rel).is_file():
                return rel
        p = ROOT / "modules_transition" / f"{short}.py"
        if p.is_file():
            return f"modules_transition/{short}.py"
        return f"modules/{short}.py"
    if kind == "kernel":
        p = ROOT / "kernel" / f"{name}.py"
        if p.is_file():
            return f"kernel/{name}.py"
        return f"kernel/{name}.py"
    if kind == "skill":
        for base in (ROOT / "skills", ROOT / ".cursor" / "skills"):
            cand = base / name / "SKILL.md"
            if cand.is_file():
                return str(cand.relative_to(ROOT))
        return f"skills/{name}/"
    if kind == "app":
        return f"apps/{name}/panel.py"
    return source


def main() -> int:
    if not REGISTRY.is_file():
        print(f"FAIL: {REGISTRY} absent — lance tools/export_registry.py", file=sys.stderr)
        return 1

    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    tools = data.get("tools", [])
    by_file: dict[str, list[dict]] = defaultdict(list)

    for t in sorted(tools, key=lambda x: (x.get("category", ""), x["name"])):
        path = source_to_path(t.get("source", ""))
        by_file[path].append(t)

    lines = [
        "# INVENTAIRE-OUTILS — Gaia-Supervisor",
        "",
        f"Généré depuis `main` · **{data.get('total', len(tools))}** outils · hash `{data.get('hash', '?')}`",
        "",
        "Source : `registry/tools.registry.json` · Régénérer : `python scripts/generate_tools_inventory.py`",
        "",
        "## Résumé par emplacement",
        "",
        "| Fichier | Outils | Catégories |",
        "|---|---:|---|",
    ]

    for path in sorted(by_file.keys(), key=lambda p: (-len(by_file[p]), p)):
        items = by_file[path]
        cats = ", ".join(sorted({i.get("category", "?") for i in items})[:4])
        if len({i.get("category") for i in items}) > 4:
            cats += ", …"
        lines.append(f"| `{path}` | {len(items)} | {cats} |")

    lines.extend(["", "## Détail par fichier", ""])

    for path in sorted(by_file.keys()):
        items = by_file[path]
        lines.append(f"### `{path}` ({len(items)})")
        lines.append("")
        lines.append("| Outil | Catégorie | Description |")
        lines.append("|---|---|---|")
        for t in sorted(items, key=lambda x: x["name"]):
            desc = (t.get("description") or "").replace("|", "\\|")[:80]
            lines.append(f"| `{t['name']}` | {t.get('category', '?')} | {desc} |")
        lines.append("")

    lines.extend(
        [
            "## Notes",
            "",
            "- `source` format : `module:nom` → `modules/nom.py`, `kernel:nom` → `kernel/nom.py`.",
            "- Collisions de noms : suffixe `module__fonction` dans le registre.",
            "- Aligner le registre : `python tools/export_registry.py` puis régénérer cet inventaire.",
            "",
        ]
    )

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"OK: {OUT} — {len(tools)} outils, {len(by_file)} fichiers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
