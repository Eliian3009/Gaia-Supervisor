"""
gaia_apps_manifest.py — Registre unifié apps × agents × intégrations.

Source de vérité dérivée (pas dupliquée) :
  - apps/registry.py (UI)
  - config/hf_spaces_filters.json → gaia_os_stack
  - core/integrations_registry.py
  - modules/agent_loop.py (bridges)

Usage agent :
  python scripts/agent_reorg_audit.py
  python -c "from core.gaia_apps_manifest import status; print(status())"
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    try:
        from core import gaia_common as gc
    except Exception:
        gc = None

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "config" / "gaia_apps_manifest.json"
HF_STACK_PATH = ROOT / "config" / "hf_spaces_filters.json"

# Mapping app_id → intégrations / skills primaires
_APP_INTEGRATIONS: Dict[str, List[str]] = {
    "autopilot": ["ai-agent-book"],
    "skills": ["pi", "mattpocock-skills", "ai-agent-book"],
    "codegraph": ["code-review-graph"],
    "deploy": ["openship"],
    "sense": ["ruview"],
    "world": ["worldmonitor"],
    "fleet": ["orca"],
    "chat": ["omniroute", "i-have-adhd", "ai-agent-book"],
    "terminal": ["pi"],
    "files": [],
    "knowledge": [],
    "network": [],
    "mail": [],
    "agenda": [],
    "cube": [],
    "gaia_hub": ["omniroute", "ai-agent-book"],
    "creation_hub": [],
    "connection_hub": [],
    "settings": [],
    "notes": [],
    "contacts": [],
    "studio3d": ["unreal-hermes"],
    "unreal": ["unreal-hermes"],
    "dreams": [],
    "imagegen": [],
    "health": [],
    "github": [],
    "vision": [],
    "voice": [],
    "home": [],
}

_AGENT_LAYERS: Dict[str, Any] = {
    "autopilot": {
        "module": "core/autopilot.py",
        "role": "Policy + file goals + Trust=0 bypass agent_loop",
        "data": "data/autopilot/goal_queue.json",
    },
    "agent_loop": {
        "module": "modules/agent_loop.py",
        "role": "Boucle O-R-A-V (Observer → Reason → Act → Verify)",
        "bridges": [
            "ruview_presence", "ruview_claim_check",
            "openship_status", "openship_list", "openship_deploy",
            "crg_impact", "crg_build",
            "worldmonitor_brief", "orca_spawn",
            "omniroute", "integrations_status",
            "unreal_status", "unreal_generate_cpp", "hermes_review_unreal",
            "hermes_unreal_workflow", "unreal_build",
        ],
    },
    "gaia_agents": {
        "module": "modules/gaia_agents.py",
        "role": "Routeur intent → cyber/vision/domotic/agenda/voice",
    },
    "specialist_ui": {
        "module": "core/agents/",
        "role": "7 agents UI par domaine — routage chat (detect_agent, APP_AGENT_MAP)",
    },
    "orca": {
        "module": "modules/orca_orchestrator.py",
        "role": "Fan-out parallèle goals (Fleet)",
    },
    "skills": {
        "module": "core/skills.py",
        "role": "Catalogue SKILL.md offline (skills natifs)",
    },
    "task_canvas": {
        "module": "modules/task_canvas.py",
        "role": "Mémoire court terme agent (v2.1)",
        "flag": "task_canvas_enabled",
    },
    "tool_registry": {
        "module": "kernel/tool.py",
        "role": "~151 outils modules — fallback agent_loop",
    },
}


def _ok(**data: Any) -> dict:
    if gc is not None and hasattr(gc, "ok"):
        return gc.ok(**data)
    return {"ok": True, **data}


def _err(message: Any, code: str | None = None) -> dict:
    if gc is not None and hasattr(gc, "err"):
        return gc.err(message, code=code)
    return {"ok": False, "error": str(message)[:160], **({"code": code} if code else {})}


def _load_hf_stack() -> List[Dict[str, Any]]:
    if not HF_STACK_PATH.is_file():
        return []
    data = json.loads(HF_STACK_PATH.read_text(encoding="utf-8"))
    return list(data.get("gaia_os_stack") or [])


def _load_registry_specs() -> List[Any]:
    try:
        from apps.registry import list_apps
        return list_apps()
    except Exception:
        return []


def _load_integrations() -> Dict[str, Dict[str, Any]]:
    try:
        from core.integrations_registry import list_integrations
        res = list_integrations()
        items = res.get("integrations") or []
        return {i["id"]: i for i in items}
    except Exception:
        return {}


def build_manifest() -> Dict[str, Any]:
    """Assemble le manifest depuis registres existants (pas de duplication manuelle)."""
    stack_by_id = {row["app_id"]: dict(row) for row in _load_hf_stack()}
    integrations = _load_integrations()
    apps_out: List[Dict[str, Any]] = []

    for spec in _load_registry_specs():
        row = stack_by_id.get(spec.app_id, {})
        integ_ids = _APP_INTEGRATIONS.get(spec.app_id, [])
        integ_details = [integrations[i] for i in integ_ids if i in integrations]
        apps_out.append({
            "app_id": spec.app_id,
            "title": spec.title,
            "description": spec.description,
            "icon": spec.icon,
            "factory_path": spec.factory_path,
            "class_name": spec.class_name,
            "status": row.get("status", "unknown"),
            "local_modules": row.get("local", []),
            "hf_spaces": row.get("hf_spaces", []),
            "integrations": integ_ids,
            "integration_details": integ_details,
            "note": row.get("note") or row.get("functional_when") or "",
            "gap": row.get("gap"),
        })

    # Apps dans stack mais pas registry (ne devrait pas arriver)
    reg_ids = {a.app_id for a in _load_registry_specs()}
    for app_id, row in stack_by_id.items():
        if app_id not in reg_ids:
            apps_out.append({
                "app_id": app_id,
                "title": row.get("title", app_id),
                "status": row.get("status"),
                "orphan_stack": True,
                "local_modules": row.get("local", []),
                "hf_spaces": row.get("hf_spaces", []),
            })

    return {
        "version": "1.0",
        "schema": "gaia-apps-manifest",
        "agent_layers": _AGENT_LAYERS,
        "reorg_workflow": {
            "audit": "scripts/agent_reorg_audit.py",
            "review_extended": "scripts/review_loop.py --extended",
            "benchmark": "scripts/benchmark_loop.py",
            "skill": "skills/gaia-reorg/SKILL.md",
            "doc": "docs/AGENT-STACK.md",
        },
        "apps": sorted(apps_out, key=lambda x: x.get("app_id", "")),
        "counts": {
            "apps": len(apps_out),
            "registry": len(reg_ids),
            "stack": len(stack_by_id),
            "integrations": len(integrations),
        },
    }


def save_manifest(path: Optional[Path] = None) -> Path:
    """Écrit config/gaia_apps_manifest.json (régénération agent)."""
    target = path or MANIFEST_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    data = build_manifest()
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return target


def load_manifest(*, rebuild: bool = False) -> Dict[str, Any]:
    if rebuild or not MANIFEST_PATH.is_file():
        return build_manifest()
    try:
        return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    except Exception:
        return build_manifest()


def validate_alignment() -> Dict[str, Any]:
    """Vérifie cohérence registry ↔ stack HF ↔ manifest."""
    built = build_manifest()
    reg_ids = {a.app_id for a in _load_registry_specs()}
    stack_ids = {r["app_id"] for r in _load_hf_stack()}
    built_ids = {a["app_id"] for a in built.get("apps", []) if not a.get("orphan_stack")}

    missing_stack = sorted(reg_ids - stack_ids)
    missing_registry = sorted(stack_ids - reg_ids)
    try:
        from apps.registry import APP_COUNT as expected_apps
    except Exception:
        expected_apps = len(reg_ids)
    ok = (
        not missing_stack
        and not missing_registry
        and len(reg_ids) == expected_apps
        and len(built_ids) == expected_apps
    )

    return _ok(
        aligned=ok,
        app_count=len(reg_ids),
        registry_ids=sorted(reg_ids),
        stack_ids=sorted(stack_ids),
        missing_in_stack=missing_stack,
        missing_in_registry=missing_registry,
        built_app_ids=sorted(built_ids),
    )


def app_for_id(app_id: str) -> Dict[str, Any]:
    manifest = load_manifest()
    for app in manifest.get("apps") or []:
        if app.get("app_id") == app_id:
            return _ok(app=app)
    return _err(f"app inconnue: {app_id}", code="unknown_app")


def agent_layers() -> Dict[str, Any]:
    return _ok(layers=load_manifest().get("agent_layers") or _AGENT_LAYERS)


def bridges_in_code() -> set[str]:
    """Ponts déclarés dans modules/agent_loop.py (source runtime)."""
    path = ROOT / "modules" / "agent_loop.py"
    if not path.is_file():
        return set()
    import re
    text = path.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"bridges\s*=\s*\{([^}]+)\}", text, re.DOTALL)
    if not m:
        return set()
    return set(re.findall(r'"([a-z_]+)":\s*\(', m.group(1)))


def bridge_alignment() -> Dict[str, Any]:
    """Compare ponts manifest vs agent_loop."""
    manifest_bridges = set(_AGENT_LAYERS["agent_loop"]["bridges"])
    code_bridges = bridges_in_code()
    return {
        "manifest": sorted(manifest_bridges),
        "code": sorted(code_bridges),
        "missing_in_manifest": sorted(code_bridges - manifest_bridges),
        "missing_in_code": sorted(manifest_bridges - code_bridges),
        "synced": code_bridges == manifest_bridges,
    }


def reorg_audit(*, rebuild: bool = True) -> Dict[str, Any]:
    """Audit réorg — régénère manifest, valide apps registry, compare ponts agent_loop."""
    if rebuild:
        save_manifest()
    alignment = validate_alignment()
    bridges = bridge_alignment()
    return _ok(
        aligned=alignment.get("aligned"),
        app_count=alignment.get("app_count"),
        alignment=alignment,
        bridges=bridges,
        manifest_path=str(MANIFEST_PATH),
        report="AGENT-REORG-latest.md",
        next_cmd="python scripts/agent_reorg_audit.py",
    )


def status() -> Dict[str, Any]:
    manifest = load_manifest()
    val = validate_alignment()
    bridges = bridge_alignment()
    return _ok(
        manifest_path=str(MANIFEST_PATH),
        manifest_exists=MANIFEST_PATH.is_file(),
        counts=manifest.get("counts"),
        aligned=val.get("aligned"),
        bridges_synced=bridges.get("synced"),
        agent_layer_ids=list((manifest.get("agent_layers") or {}).keys()),
        reorg=manifest.get("reorg_workflow"),
    )


def info() -> Dict[str, Any]:
    return status()
