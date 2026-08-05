#!/usr/bin/env python3
"""Affiche la matrice fonctionnelle Gaia-OS × HF Spaces."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "modules"))

import bootstrap  # noqa: F401

from hf_spaces_tools import gaia_os_stack, status  # noqa: E402


def _print_table() -> None:
    data = gaia_os_stack()
    apps = data.get("apps") or []
    print("\n=== Gaia-OS × HF Spaces — stack fonctionnelle ===\n")
    print(f"HF Spaces enabled: {data.get('enabled')}")
    print(f"Résumé: {data.get('summary')}\n")
    hdr = f"{'App':<12} {'Statut':<8} {'Space HF':<35} {'Outil':<18} Gap"
    print(hdr)
    print("-" * len(hdr))
    for a in apps:
        spaces = a.get("hf_spaces") or []
        space_str = spaces[0].get("space", "—") if spaces else "—"
        tool_str = spaces[0].get("tool", "—") if spaces else "—"
        gap = (a.get("gap") or a.get("note") or "")[:40]
        print(f"{a.get('app_id',''):<12} {a.get('status',''):<8} {space_str:<35} {str(tool_str):<18} {gap}")
    print("\nDoc: docs/GAIA-OS-SPACES-STACK.md")
    print("Activer: hf_spaces_enabled + hf_token dans gaia.json\n")


def main() -> int:
    if "--json" in sys.argv:
        print(json.dumps(gaia_os_stack(), indent=2, ensure_ascii=False))
        return 0
    if "--status" in sys.argv:
        print(json.dumps(status(), indent=2, ensure_ascii=False))
        return 0
    _print_table()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
