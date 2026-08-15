#!/usr/bin/env python3
"""AST scan apps/*/panel.py for setToolTip, clicked.connect, NameError risks."""
from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def scan_panel(pf: Path) -> list[str]:
    issues: list[str] = []
    text = pf.read_text(encoding="utf-8")
    app = pf.parent.name

    try:
        tree = ast.parse(text)
    except SyntaxError as e:
        return [f"{pf}:{e.lineno} SyntaxError: {e.msg}"]

    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef):
            continue
        assigned: set[str] = set()
        params = {a.arg for a in node.args.args}
        assigned |= params
        if node.args.vararg:
            assigned.add(node.args.vararg.arg)
        if node.args.kwarg:
            assigned.add(node.args.kwarg.arg)

        for stmt in ast.walk(node):
            if isinstance(stmt, ast.Assign):
                for t in stmt.targets:
                    if isinstance(t, ast.Name):
                        assigned.add(t.id)
                    elif isinstance(t, ast.Tuple):
                        for elt in t.elts:
                            if isinstance(elt, ast.Name):
                                assigned.add(elt.id)
            if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
                assigned.add(stmt.target.id)
            if isinstance(stmt, ast.For) and isinstance(stmt.target, ast.Name):
                assigned.add(stmt.target.id)
            if isinstance(stmt, ast.With):
                for item in stmt.items:
                    if item.optional_vars and isinstance(item.optional_vars, ast.Name):
                        assigned.add(item.optional_vars.id)

        for stmt in ast.walk(node):
            if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
                func = stmt.value.func
                if isinstance(func, ast.Attribute):
                    if func.attr == "setToolTip":
                        if isinstance(func.value, ast.Name) and func.value.id not in assigned:
                            if not func.value.id.startswith("self"):
                                issues.append(
                                    f"{app}/panel.py:{stmt.lineno} setToolTip on undefined `{func.value.id}`"
                                )
                    if func.attr == "connect" and isinstance(func.value, ast.Attribute):
                        if func.value.attr == "clicked":
                            recv = func.value.value
                            if isinstance(recv, ast.Name) and recv.id not in assigned:
                                if not recv.id.startswith("self"):
                                    issues.append(
                                        f"{app}/panel.py:{stmt.lineno} clicked.connect on undefined `{recv.id}`"
                                    )

    return issues


def main() -> int:
    panel_files = sorted((ROOT / "apps").glob("*/panel.py"))
    all_issues: list[str] = []
    for pf in panel_files:
        all_issues.extend(scan_panel(pf))

    unique = sorted(set(all_issues))
    print(f"Scanned {len(panel_files)} panels")
    print(f"Issues found: {len(unique)}")
    for issue in unique:
        print(f"  {issue}")
    return 1 if unique else 0


if __name__ == "__main__":
    raise SystemExit(main())
