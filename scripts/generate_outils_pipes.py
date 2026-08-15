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

# I/O au niveau module pipeline (entrée → sortie du pipe LLM)
LLM_PIPELINE_IO: dict[str, tuple[str, str]] = {
    "litellm_pipeline": ("messages[] · prompt · model?", "texte LLM (str)"),
    "dspy_pipeline": ("prompt · contexte agent", "réponse structurée DSPy"),
    "dspy_pipelines": ("prompt · module DSPy", "réponse pipeline"),
    "instructor_pipeline": ("prompt · schema Pydantic", "objet typé validé"),
    "outlines_pipeline": ("prompt · grammaire JSON/regex", "texte contraint"),
    "litellm_router": ("route_key · messages", "backend LLM sélectionné"),
    "qdrant_index": ("query str · limit", "vecteurs + scores"),
}

DEFAULT_OUTPUT = "`{ok: bool, result?: any, error?: str}`"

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


def _ast_signature(file_path: str, fn_name: str) -> str:
    """Infère entrée depuis la signature Python si params registry vide."""
    p = ROOT / file_path
    if not p.is_file():
        return ""
    try:
        tree = ast.parse(p.read_text(encoding="utf-8"))
    except OSError:
        return ""
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == fn_name:
            parts = []
            for arg in node.args.args:
                if arg.arg == "self":
                    continue
                parts.append(f"{arg.arg}")
            if node.args.vararg:
                parts.append(f"*{node.args.vararg.arg}")
            if node.args.kwarg:
                parts.append(f"**{node.args.kwarg.arg}")
            return ", ".join(parts) if parts else "—"
    return ""


def format_entree(tool: dict, file_path: str, fn_name: str) -> str:
    params = tool.get("params") or {}
    if params:
        req = [f"`{k}`:{v.get('type', '?')}" for k, v in params.items() if v.get("required")]
        opt = [f"`{k}`?" for k, v in params.items() if not v.get("required")]
        bits = req + opt
        return ", ".join(bits) if bits else "—"
    sig = _ast_signature(file_path, fn_name.split("::")[-1].replace("()", ""))
    if sig and sig != "—":
        return sig
    return "—"


def format_sortie(tool: dict) -> str:
    ret = (tool.get("returns") or "").strip()
    if ret:
        return f"`{ret}`"
    return DEFAULT_OUTPUT


def format_direction(
    tool_name: str,
    pipe: str,
    apps: list[str],
    fn_label: str,
    entree: str,
) -> str:
    """Direction du flux : qui appelle → quoi → où."""
    if apps:
        src = f"`apps/{apps[0]}`"
        if len(apps) > 1:
            src = f"`apps/[{','.join(apps[:2])}{'…' if len(apps) > 2 else ''}]`"
    elif pipe == "scan_integrations":
        src = "`Autopilot/Chat`"
    else:
        src = "`Terminal/Chat`"
    if pipe == "scan_integrations":
        mid = f"`{tool_name}` → `{fn_label}`"
    else:
        mid = f"`{tool_name}({entree[:40]}{'…' if len(entree) > 40 else ''})`"
    return f"{src} → ToolRegistry → {mid} → UI"


def pipe_scan_direction(pipe: str) -> tuple[str, str, str]:
    """Direction du pipe d'enregistrement (boot), entrée/sortie du scan."""
    table = {
        "scan_modules": (
            "boot → `modules/*.py` → registre",
            "fonctions publiques `@tool` / exportées",
            "entrée `Tool` dans `ToolRegistry._tools`",
        ),
        "scan_kernel": (
            "boot → `kernel/*.py` → registre",
            "stubs noyau déclarés",
            "entrée `Tool` (catégorie kernel)",
        ),
        "scan_skills": (
            "boot → `modules/skills.py` → registre",
            "skills agent déclarés",
            "entrée `Tool` (catégorie skills)",
        ),
        "scan_gaia_manifest": (
            "boot → manifest Gaia → registre",
            "apps manifest",
            "entrée `Tool` (catégorie system)",
        ),
        "scan_integrations": (
            "boot → alias → module cible → registre",
            "nom alias stable (`unreal_status`…)",
            "pointe vers `modules.*::fn` réel",
        ),
    }
    return table.get(pipe, ("boot → scan → registre", "module source", "entrée Tool"))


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
        "Pour chaque outil : **direction du flux**, **entrée**, **sortie**, emplacement, pipe d'enregistrement,",
        "pipeline LLM le cas échéant, et apps UI qui l'appellent via `call_tool()`.",
        "",
        "Régénérer : `python scripts/generate_outils_pipes.py`",
        "",
        "## Schéma global du pipe runtime",
        "",
        "```mermaid",
        "flowchart LR",
        "  subgraph entree [Entrée]",
        "    A[App PyQt6 / Chat / Terminal]",
        "    K[\"call_tool(nom, **kwargs)\"]",
        "  end",
        "  subgraph noyau [ToolRegistry]",
        "    R[get / call]",
        "    P{Pipe}",
        "  end",
        "  subgraph execution [Exécution]",
        "    M[\"modules/*.py :: fn(**kwargs)\"]",
        "    AL[scan_integrations alias]",
        "  end",
        "  subgraph sortie [Sortie]",
        "    O[\"{ok: bool, result?, error?}\"]",
        "    U[UI preview / statusBar]",
        "  end",
        "  A --> K --> R --> P",
        "  P -->|scan_modules| M",
        "  P -->|scan_integrations| AL --> M",
        "  M --> O --> U",
        "```",
        "",
        "**Convention sortie** : toute réponse UI passe par `{ok: true, result: …}` ou `{ok: false, error: …}`",
        "(norme `CONVENTIONS.md`, méthode `Tool.call()` dans `kernel/tool.py`).",
        "",
        "## Pipes d'enregistrement (boot → registre)",
        "",
        "| Pipe | Direction | Entrée du pipe | Sortie du pipe |",
        "|---|---|---|---|",
        "| `scan_modules` | boot → `modules/*.py` → registre | fonctions publiques `@tool` / exportées | entrée `Tool` dans `_tools` |",
        "| `scan_kernel` | boot → `kernel/*.py` → registre | stubs noyau déclarés | entrée `Tool` (catégorie kernel) |",
        "| `scan_skills` | boot → `modules/skills.py` → registre | skills agent | entrée `Tool` (catégorie skills) |",
        "| `scan_gaia_manifest` | boot → manifest → registre | apps manifest | entrée `Tool` (catégorie system) |",
        "| `scan_integrations` | boot → alias → module cible → registre | nom alias (`unreal_status`…) | pointe vers `modules.*::fn` |",
        "",
        "## Pipelines LLM — direction entrée → sortie",
        "",
        "| Module | Pipeline | Entrée | Sortie |",
        "|---|---|---|---|",
    ]
    for mod, label in sorted(LLM_PIPELINES.items()):
        ent, sort = LLM_PIPELINE_IO.get(mod, ("prompt / messages", "texte / JSON"))
        lines.append(f"| `modules/{mod}.py` | {label} | {ent} | {sort} |")

    lines.extend(["", "## Index par catégorie", ""])

    for cat in sorted(by_cat.keys()):
        items = sorted(by_cat[cat], key=lambda x: x["name"])
        lines.append(f"### {cat} ({len(items)})")
        lines.append("")
        lines.append(
            "| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |"
        )
        lines.append("|---|---|---|---|---|---|---|")
        for t in items:
            name = t["name"]
            src = t.get("source", "")
            path = source_to_path(src)
            fn = resolve_function(name, path)
            pipe = scan_pipe_label(src, name)
            alias = alias_target(name, src)
            if alias and pipe == "scan_integrations":
                fn = alias
            apps_list = app_idx.get(name, [])
            apps = ", ".join(apps_list) or "—"
            entree = format_entree(t, path, fn)
            sortie = format_sortie(t)
            direction = format_direction(name, pipe, apps_list, fn, entree)
            # échapper | dans cellules
            entree_cell = entree.replace("|", "\\|")
            direction_cell = direction.replace("|", "\\|")
            lines.append(
                f"| `{name}` | {direction_cell} | {entree_cell} | {sortie} | `{path}` | `{pipe}` | {apps} |"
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
            apps_list = app_idx.get(name, [])
            apps = ", ".join(apps_list) or "aucune"
            tags = ", ".join(t.get("tags") or []) or "—"
            path = source_to_path(t.get("source", ""))
            fn = resolve_function(name, path)
            entree = format_entree(t, path, fn)
            sortie = format_sortie(t)
            direction = format_direction(name, pipe, apps_list, fn, entree)
            lines.append(f"- **`{name}`** — {desc}")
            lines.append(f"  - **Direction** : {direction}")
            lines.append(f"  - **Entrée** : {entree} → **Sortie** : {sortie}")
            lines.append(f"  - Pipe: `{pipe}` · Tags: {tags} · Apps: {apps}")
        lines.append("")

    lines.extend(
        [
            "## Notes",
            "",
            "- **Direction runtime** : `App → call_tool(nom, kwargs) → ToolRegistry.call → module.fn → {ok, result} → UI`.",
            "- **Entrée** : paramètres du registre (`params`) ou signature AST si absent.",
            "- **Sortie** : champ `returns` du registre, sinon enveloppe normée `{ok, result?, error?}`.",
            "- **Alias** : `scan_integrations` — entrée = nom alias, exécution = fonction cible du module bridge.",
            "- Outils sans app dédiée : Terminal (`apps/terminal`) ou chat Ga-ia.",
            "- Aligner le registre : `python tools/export_registry.py` puis régénérer ce document.",
            "",
        ]
    )

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"OK: {OUT} — {len(tools)} outils, {len(by_file)} modules")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
