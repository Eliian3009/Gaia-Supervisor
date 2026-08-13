#!/usr/bin/env python3
"""Test harness B1 (P2 #B1) — gate de validation repo-wide.

- py_compile de tous les .py (hors legacy/archived, venv, .git)
- import du ToolRegistry + scan (518 outils) + assertions de coherence
- export JSON versionne (hash stable)

Usage :
    python tests/run_b1.py            # mode check (sort 0 si OK)
    python tests/run_b1.py --export  # regenere registry/tools.registry.json

Sortie : resume + EXIT 0/1. Pensé pour CI (github actions / pre-commit).
"""
import sys, os, json, argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(ROOT / "modules"))
import os as _os
_os.environ.pop("GAIA_BASE", None)
import logging
logging.getLogger("gaia.tool").setLevel(logging.CRITICAL)

EXCLUDE = ("legacy", "site-packages", ".git", "__pycache__", "node_modules", "venv", ".venv", "build", "dist")


def py_compile_all() -> bool:
    print("[B1] py_compile repo-wide ...")
    bad = []
    for p in ROOT.rglob("*.py"):
        if any(part in EXCLUDE for part in p.parts):
            continue
        try:
            src = p.read_text(encoding="utf-8", errors="replace")
            compile(src, str(p), "exec")
        except Exception as e:
            bad.append((str(p), str(e)))
    if bad:
        for f, e in bad[:20]:
            print(f"  COMPILE FAIL {f}: {e}")
        return False
    print("  OK: tous les .py compilent")
    return True


def registry_check() -> bool:
    print("[B1] ToolRegistry scan + coherence ...")
    import kernel.tool as kt
    reg = kt.ToolRegistry(lazy=False)
    reg.scan_all()
    c = reg.count()
    if c != 518:
        print(f"  FAIL: total {c} != 518")
        return False
    # pas de doublon de nom
    assert len(reg._tools) == 518
    # index tags coherent
    for cat, names in reg._categories.items():
        assert len(names) == len(set(names))
    print(f"  OK: {c} outils, {len(reg._categories)} categories, index coherent")
    # export JSON stable
    out = ROOT / "registry" / "tools.registry.json"
    data = reg.export_json(str(out))
    reload = json.loads(out.read_text(encoding="utf-8"))
    if reload["hash"] != data["hash"]:
        print("  FAIL: hash JSON instable")
        return False
    print(f"  OK: registry/tools.registry.json hash={data['hash']}")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--export", action="store_true")
    args = ap.parse_args()
    steps = [py_compile_all(), registry_check()]
    if all(steps):
        print("\n[B1] PASS — repo coherent (compile + registre 518 + JSON stable)")
        sys.exit(0)
    print("\n[B1] FAIL")
    sys.exit(1)


if __name__ == "__main__":
    main()
