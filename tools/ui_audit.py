#!/usr/bin/env python3
"""Audit UI portable — boutons connectés, tooltips, signaux (Gaia-Opal)."""
from __future__ import annotations

import ast
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def audit_panels() -> int:
    panel_files = sorted((ROOT / "apps").glob("*/panel.py"))
    clicked: list[tuple[str, int, str]] = []
    tooltips: list[tuple[str, int]] = []
    issues: list[str] = []

    for pf in panel_files:
        app = pf.parent.name
        text = pf.read_text(encoding="utf-8")
        for i, line in enumerate(text.splitlines(), 1):
            if ".clicked.connect" in line:
                clicked.append((app, i, line.strip()[:100]))
            if "setToolTip(" in line:
                tooltips.append((app, i))

        try:
            tree = ast.parse(text)
        except SyntaxError as e:
            issues.append(f"{pf}:{e.lineno} SyntaxError {e.msg}")
            continue

        for node in ast.walk(tree):
            if not isinstance(node, ast.FunctionDef):
                continue
            assigned: set[str] = set()
            for stmt in ast.walk(node):
                if isinstance(stmt, ast.Assign):
                    for t in stmt.targets:
                        if isinstance(t, ast.Name):
                            assigned.add(t.id)
                if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
                    func = stmt.value.func
                    if isinstance(func, ast.Attribute) and func.attr == "setToolTip":
                        if isinstance(func.value, ast.Name) and func.value.id not in assigned:
                            if not func.value.id.startswith("self"):
                                issues.append(
                                    f"{pf.name}:{stmt.lineno} setToolTip sur `{func.value.id}` non assigné localement"
                                )

    apps_conn = {a for a, _, _ in clicked}
    apps_tt = {a for a, _ in tooltips}
    no_tt = apps_conn - apps_tt

    print(f"Boutons .clicked.connect: {len(clicked)}")
    print(f"setToolTip: {len(tooltips)}")
    print(f"Panneaux: {len(panel_files)}")
    if issues:
        print(f"ISSUES: {len(issues)}")
        for x in issues[:20]:
            print(f"  - {x}")
    if no_tt:
        print(f"Sans tooltip: {sorted(no_tt)}")
        return 1
    print("PASS audit UI boutons")
    return 0


if __name__ == "__main__":
    raise SystemExit(audit_panels())
