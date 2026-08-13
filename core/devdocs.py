"""core/devdocs.py — V179 : docs développeurs.

Génère une documentation développeur automatique à partir des modules
installés : liste des fonctions publiques, signatures, et liens vers les
tests associés. Sert de référence vivante (toujours à jour avec le code).

  - generate(module_names) : extrait la doc des modules publics
  - to_markdown(doc)       : rend la doc en Markdown
  - write_docs(path)       : écrit docs/API-AUTO.md

L'analyse est STATIQUE (ast) — jamais d'exécution de code (Trust=0).
"""
from __future__ import annotations

import ast
import os
from pathlib import Path
from typing import Any, Dict, List

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None


def _root() -> Path:
    env = os.environ.get("GAIA_BASE")
    if env:
        return Path(env)
    try:
        if gc is not None:
            p = str(gc.cfg("base", "")) or Path.cwd()
        else:
            p = Path.cwd()
    except Exception:
        p = Path.cwd()
    return Path(p)


def _public_fn(node: ast.FunctionDef) -> Dict[str, Any]:
    args = [a.arg for a in node.args.args if a.arg != "self"]
    sig = f"({', '.join(args)})"
    doc = ast.get_docstring(node) or ""
    first = doc.strip().splitlines()[0] if doc.strip() else ""
    return {"name": node.name, "sig": sig, "summary": first}


def generate(module_names: List[str], root: Path | None = None) -> Dict[str, Any]:
    """Extrait la doc statique (ast) des modules publics listés."""
    root = root or _root()
    modules: Dict[str, Any] = {}
    for name in module_names:
        path = root / f"{name}.py"
        if path.is_file():
            try:
                tree = ast.parse(path.read_text(encoding="utf-8"))
            except Exception as exc:
                modules[name] = {"error": str(exc)[:120]}
                continue
            fns = [_public_fn(n) for n in tree.body if isinstance(n, ast.FunctionDef)
                   and not n.name.startswith("_")]
            classes = [n.name for n in tree.body if isinstance(n, ast.ClassDef)
                       and not n.name.startswith("_")]
            modules[name] = {"functions": fns, "classes": classes,
                             "module_doc": (ast.get_docstring(tree) or "").strip().splitlines()[0]}
        else:
            modules[name] = {"error": "module introuvable"}
    return {"ok": True, "modules": modules, "count": len(modules)}


def to_markdown(doc: Dict[str, Any]) -> str:
    lines = ["# API Auto-Générée — Gaia-Opal", "",
             "> Documentation vivante générée statiquement (V179).", ""]
    for name, info in doc.get("modules", {}).items():
        lines.append(f"## `{name}`")
        if "error" in info:
            lines.append(f"  _Erreur : {info['error']}_")
            continue
        if info.get("module_doc"):
            lines.append(f"_{info['module_doc']}_")
        if info.get("classes"):
            lines.append("")
            lines.append("**Classes :** " + ", ".join(f"`{c}`" for c in info["classes"]))
        if info.get("functions"):
            lines.append("")
            lines.append("**Fonctions publiques :**")
            for fn in info["functions"]:
                lines.append(f"- `{fn['name']}{fn['sig']}` — {fn['summary']}")
        lines.append("")
    return "\n".join(lines)


def write_docs(path: str | None = None, module_names: List[str] | None = None, root: Path | None = None) -> Dict[str, Any]:
    if module_names is None:
        module_names = ["core/webhooks", "core/multiuser", "core/trust_guard",
                        "core/data_export", "modules/public_api"]
    doc = generate(module_names, root=root)
    out = Path(path) if path else (_root() / "docs" / "API-AUTO.md")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(to_markdown(doc), encoding="utf-8")
    return {"ok": True, "path": str(out), "modules": doc["count"]}


def status() -> Dict[str, Any]:
    return {"module": "devdocs.py",
            "docs": str(_root() / "docs" / "API-AUTO.md")}


if __name__ == "__main__":
    import json
    print(json.dumps(write_docs(), indent=2, ensure_ascii=False))
