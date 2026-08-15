#!/usr/bin/env python3
"""Génère OUTILS-ET-PIPES.md — outils, emplacements, pipes d'enregistrement et apps liées."""
from __future__ import annotations

import ast
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "registry" / "tools.registry.json"
OUT = ROOT / "OUTILS-ET-PIPES.md"

# Alias scan_integrations (kernel/tool.py) — nom outil → (module, fonction)
INTEGRATION_ALIASES: dict[str, tuple[str, str]] = {
    "ruview_presence": ("modules.ruview_bridge", "presence"),
    "ruview_claim_check": ("modules.ruview_bridge", "claim_check"),
    "openship_status": ("modules.openship_deploy", "openship_status"),
    "openship_list": ("modules.openship_deploy", "openship_list"),
    "openship_deploy": ("modules.openship_deploy", "openship_deploy"),
    "crg_build": ("modules.code_review_graph_bridge", "build_or_update"),
    "crg_impact": ("modules.code_review_graph_bridge", "get_impact_radius"),
    "worldmonitor_brief": ("modules.worldmonitor_feed", "brief"),
    "orca_spawn": ("modules.orca_orchestrator", "spawn_fleet"),
    "omniroute": ("modules.omniroute_local", "route"),
    "unreal_status": ("modules.unreal_bridge", "unreal_status"),
    "unreal_project_info": ("modules.unreal_bridge", "unreal_project_info"),
    "unreal_list_source": ("modules.unreal_bridge", "unreal_list_source"),
    "unreal_read_source": ("modules.unreal_bridge", "unreal_read_source"),
    "unreal_generate_cpp": ("modules.unreal_bridge", "unreal_generate_cpp"),
    "hermes_review_unreal": ("modules.unreal_bridge", "hermes_review_unreal"),
    "hermes_unreal_workflow": ("modules.unreal_bridge", "hermes_unreal_workflow"),
    "unreal_write_source": ("modules.unreal_bridge", "unreal_write_source"),
    "unreal_remote_call": ("modules.unreal_bridge", "unreal_remote_call"),
    "unreal_import_asset": ("modules.unreal_bridge", "unreal_import_asset"),
    "unreal_list_assets": ("modules.unreal_bridge", "unreal_list_assets"),
    "unreal_spawn_actor": ("modules.unreal_bridge", "unreal_spawn_actor"),
    "unreal_remote_status": ("modules.unreal_bridge", "unreal_remote_status"),
    "integrations_status": ("core.integrations_registry", "status"),
    "autopilot_status": ("core.autopilot", "status"),
    "autopilot_enqueue": ("core.autopilot", "enqueue_goal"),
}

LLM_PIPELINES = {
    "litellm_pipeline": "LiteLLM (routage multi-modèles)",
    "dspy_pipeline": "DSPy (prompts structurés agent)",
    "dspy_pipelines": "DSPy (variante pipelines)",
    "instructor_pipeline": "Instructor (sorties typées Pydantic)",
    "outlines_pipeline": "Outlines (génération contrainte)",
    "litellm_router": "LiteLLM router (squelette v2)",
    "qdrant_index": "Qdrant RAG vectoriel",
}

SCAN_PIPE_LABELS = {
    "module": "scan_modules",
    "kernel": "scan_kernel",
    "skill": "scan_skills",
    "alias": "scan_integrations",
    "module:gaia_apps_manifest": "scan_gaia_manifest",
}


def source_to_path(source: str) -> str:
    if not source:
        return "?"
    if source.startswith("alias:"):
        mod = source.replace("alias:", "")
        short = mod.split(".")[-1]
        for rel in (f"modules/{short}.py", f"core/{short}.py"):
            if (ROOT / rel).is_file():
                return rel
        return mod.replace(".", "/") + ".py"
    if ":" not in source:
        return source
    kind, name = source.split(":", 1)
    if kind == "module":
        short = name.split(".")[-1] if "." in name else name
        for rel in (f"modules/{short}.py", f"modules/{name}.py"):
            if (ROOT / rel).is_file():
                return rel
        p = ROOT / "modules_transition" / f"{short}.py"
        if p.is_file():
            return f"modules_transition/{short}.py"
        if name == "skills":
            return "modules/skills.py"
        if name == "gaia_apps_manifest":
            return "kernel/gaia_apps_manifest (manifest)"
        return f"modules/{short}.py"
    if kind == "kernel":
        return f"kernel/{name}.py"
    return source


def resolve_function(tool_name: str, file_path: str) -> str:
    """Trouve la fonction Python liée à l'outil."""
    if tool_name in INTEGRATION_ALIASES:
        return INTEGRATION_ALIASES[tool_name][1]
    p = ROOT / file_path
    if not p.is_file():
        if "__" in tool_name:
            return tool_name.split("__", 1)[-1]
        return tool_name
    try:
        tree = ast.parse(p.read_text(encoding="utf-8"))
    except OSError:
        return tool_name
    names = {n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    if tool_name in names:
        return tool_name
    if "__" in tool_name:
        short = tool_name.split("__", 1)[-1]
        if short in names:
            return short
    return tool_name


def scan_pipe_label(source: str, tool_name: str) -> str:
    if tool_name in INTEGRATION_ALIASES or source.startswith("alias:"):
        return "scan_integrations"
    if not source or ":" not in source:
        return "scan_modules"
    kind, name = source.split(":", 1)
    if name == "gaia_apps_manifest":
        return "scan_gaia_manifest"
    if kind == "kernel":
        return "scan_kernel"
    if kind == "skill" or name == "skills":
        return "scan_skills"
    return "scan_modules"


def llm_pipeline_for(source: str, file_path: str) -> str:
    for key, label in LLM_PIPELINES.items():
        if key in source or key in file_path:
            return label
    return ""


def build_app_index() -> dict[str, list[str]]:
    """Outil → apps PyQt6 qui appellent call_tool("outil")."""
    idx: dict[str, set[str]] = defaultdict(set)
    pat = re.compile(r'call_tool\s*\(\s*["\']([a-zA-Z0-9_]+)["\']')
    for path in (ROOT / "apps").rglob("*.py"):
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        app_id = ""
        m = re.search(r'APP_ID\s*=\s*["\']([a-z_]+)["\']', text)
        if m:
            app_id = m.group(1)
        else:
            app_id = path.parent.name
        for tool in pat.findall(text):
            idx[tool].add(app_id)
    # AppSpec.tools explicites
    try:
        sys.path.insert(0, str(ROOT))
        from apps.registry import _APPS  # noqa: WPS433

        for spec in _APPS:
            for t in spec.tools:
                idx[t].add(spec.app_id)
    except Exception:
        pass
    return {k: sorted(v) for k, v in idx.items()}


def alias_target(tool_name: str, source: str) -> str:
    if tool_name in INTEGRATION_ALIASES:
        mod, fn = INTEGRATION_ALIASES[tool_name]
        return f"{mod}::{fn}()"
    if source.startswith("alias:"):
        return source.replace("alias:", "") + " (alias)"
    return ""


def main() -> int:
    if not REGISTRY.is_file():
        print("FAIL: registry absent", file=sys.stderr)
        return 1

    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    tools = data.get("tools", [])
    app_idx = build_app_index()

    by_cat: dict[str, list[dict]] = defaultdict(list)
    for t in tools:
        by_cat[t.get("category", "general")].append(t)

    lines = [
        "# OUTILS-ET-PIPES — Gaia-Supervisor",
        "",
        f"Inventaire complet depuis `main` · **{data.get('total', len(tools))}** outils · hash `{data.get('hash', '?')}`",
        "",
        "Pour chaque outil : emplacement fichier, fonction, **pipe d'enregistrement** (scan ToolRegistry),",
        "pipeline LLM le cas échéant, et **apps UI** qui l'appellent via `call_tool()`.",
        "",
        "Régénérer : `python scripts/generate_outils_pipes.py`",
        "",
        "## Pipes d'enregistrement (ToolRegistry)",
        "",
        "| Pipe | Rôle |",
        "|---|---|",
        "| `scan_modules` | Auto-scan `modules/*.py` — fonctions publiques `@tool` ou exportées |",
        "| `scan_kernel` | Stubs / outils noyau `kernel/*.py` |",
        "| `scan_skills` | Agent skills (`modules/skills.py`) |",
        "| `scan_gaia_manifest` | Manifest apps Gaia |",
        "| `scan_integrations` | Alias stables Autopilot / bridges (Unreal, RuView, Openship…) |",
        "",
        "## Pipelines LLM (modules `*_pipeline.py`)",
        "",
        "| Module | Pipeline |",
        "|---|---|",
    ]
    for mod, label in sorted(LLM_PIPELINES.items()):
        lines.append(f"| `modules/{mod}.py` | {label} |")

    lines.extend(["", "## Index par catégorie", ""])

    for cat in sorted(by_cat.keys()):
        items = sorted(by_cat[cat], key=lambda x: x["name"])
        lines.append(f"### {cat} ({len(items)})")
        lines.append("")
        lines.append(
            "| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |"
        )
        lines.append("|---|---|---|---|---|---|")
        for t in items:
            name = t["name"]
            src = t.get("source", "")
            path = source_to_path(src)
            fn = resolve_function(name, path)
            pipe = scan_pipe_label(src, name)
            pllm = llm_pipeline_for(src, path)
            alias = alias_target(name, src)
            if alias and pipe == "scan_integrations":
                fn = alias
            apps = ", ".join(app_idx.get(name, [])) or "—"
            pllm_cell = pllm or "—"
            lines.append(
                f"| `{name}` | `{path}` | `{fn}` | `{pipe}` | {pllm_cell} | {apps} |"
            )
        lines.append("")

    # Section détail par module fichier
    by_file: dict[str, list[dict]] = defaultdict(list)
    for t in tools:
        by_file[source_to_path(t.get("source", ""))].append(t)

    lines.extend(["## Détail par module (fichier source)", ""])
    for path in sorted(by_file.keys(), key=lambda p: (-len(by_file[p]), p)):
        items = by_file[path]
        pllm = llm_pipeline_for(items[0].get("source", ""), path)
        header = f"### `{path}` ({len(items)} outils)"
        if pllm:
            header += f" — *{pllm}*"
        lines.append(header)
        lines.append("")
        for t in sorted(items, key=lambda x: x["name"]):
            name = t["name"]
            desc = (t.get("description") or "").replace("|", "\\|")
            pipe = scan_pipe_label(t.get("source", ""), name)
            apps = ", ".join(app_idx.get(name, [])) or "aucune"
            tags = ", ".join(t.get("tags") or []) or "—"
            lines.append(f"- **`{name}`** — {desc}")
            lines.append(f"  - Pipe: `{pipe}` · Tags: {tags} · Apps: {apps}")
        lines.append("")

    lines.extend(
        [
            "## Notes",
            "",
            "- **Apps UI** : panneaux PyQt6 dans `apps/*/panel.py` utilisant `BaseAppPanel.call_tool()`.",
            "- **Alias** : `scan_integrations` expose un nom stable (ex. `unreal_status`) vers `modules.unreal_bridge.unreal_status`.",
            "- Outils sans app dédiée restent accessibles via Terminal (`apps/terminal`) ou le chat Ga-ia.",
            "- Aligner le registre : `python tools/export_registry.py` puis régénérer ce document.",
            "",
        ]
    )

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"OK: {OUT} — {len(tools)} outils, {len(by_file)} modules")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
