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
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(ROOT / "modules"))

import os
os.environ.pop("GAIA_BASE", None)
import logging
logging.getLogger("gaia.tool").setLevel(logging.CRITICAL)

import kernel.tool as kt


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
    print(f"OK: {OUT} écrit — {data['total']} outils, hash={data['hash']}")


if __name__ == "__main__":
    main()
