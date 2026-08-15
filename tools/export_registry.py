#!/usr/bin/env python3
"""Exporte le ToolRegistry en JSON versionné (P1 #6).

Usage :
    python tools/export_registry.py            # -> registry/tools.registry.json
    python tools/export_registry.py --check    # CI gate : échoue si hash != committé

Sortie : total, categories, hash, generated_at, tools[] (trié, déterministe).
Le hash permet de détecter un drift du registre entre 2 commits (rollback / CI gate).
"""
import sys
import json
import argparse
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "registry" / "tools.registry.json"
REGISTRE = ROOT / "REGISTRE.md"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(ROOT / "modules"))

import os
os.environ.pop("GAIA_BASE", None)
import logging
logging.getLogger("gaia.tool").setLevel(logging.CRITICAL)

import kernel.tool as kt


def export_registre_md(data: dict) -> str:
    """Génère REGISTRE.md à partir du dump JSON du registre."""
    from datetime import datetime, timezone

    generated = data.get("generated_at") or datetime.now(timezone.utc).isoformat()
    total = data.get("total", 0)
    cats = data.get("categories", {})
    tools = data.get("tools", [])

    lines = [
        "# REGISTRE Gaia-Supervisor",
        "",
        "Inventaire des outils (ToolRegistry) — généré automatiquement.",
        f"Source : `kernel/tool.py` · `{generated}` · **{total}** outils.",
        "",
        "## Catégories",
        "",
        "| Catégorie | Nombre |",
        "|---|---:|",
    ]
    for cat, count in sorted(cats.items(), key=lambda x: (-x[1], x[0])):
        lines.append(f"| {cat} | {count} |")

    by_cat: dict[str, list[str]] = {}
    for t in tools:
        by_cat.setdefault(t.get("category", "general"), []).append(t["name"])
    lines.extend(["", "## Outils par catégorie", ""])
    for cat in sorted(by_cat.keys()):
        names = sorted(by_cat[cat])
        lines.append(f"### {cat} ({len(names)})")
        lines.append("")
        lines.append(", ".join(names))
        lines.append("")

    lines.extend(
        [
            "## Notes",
            "",
            "- `docs_query` : recherche RAG documents (`modules/rag_docs.py`).",
            "- `query` (image_rag) : recherche images — nom distinct pour éviter collision.",
            "- Régénérer : `python tools/export_registry.py`.",
            "",
        ]
    )
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="CI gate : compare au hash committé")
    args = ap.parse_args()

    reg = kt.ToolRegistry(lazy=False)
    reg.scan_all()
    data = reg.export_json()
    OUT.parent.mkdir(parents=True, exist_ok=True)

    if args.check:
        if not OUT.exists():
            print("FAIL: registry/tools.registry.json absent — lance tools/export_registry.py")
            sys.exit(1)
        prev = json.loads(OUT.read_text(encoding="utf-8"))
        if prev.get("hash") != data["hash"]:
            print(f"FAIL: registry drift detecte (prev={prev.get('hash')} now={data['hash']})")
            print("      Relance tools/export_registry.py puis commit le JSON.")
            sys.exit(1)
        print(f"OK: registry stable (hash={data['hash']}, {data['total']} outils)")
        sys.exit(0)

    reg.export_json(str(OUT))
    REGISTRE.write_text(export_registre_md(data), encoding="utf-8")
    print(f"OK: {OUT} écrit — {data['total']} outils, hash={data['hash']}")
    print(f"OK: {REGISTRE} régénéré")


if __name__ == "__main__":
    main()
