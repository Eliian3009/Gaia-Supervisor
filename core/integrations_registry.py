"""
integrations_registry.py — Catalogue des intégrations Gaia (offline adapters).

Chaque entrée: id, kind (skill|module|bridge), status (stub|wired|sim),
trust (safe|autopilot_only|manual_trust0), source GitHub, module/skill path.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    try:
        from core import gaia_common as gc
    except Exception:
        gc = None


@dataclass(frozen=True)
class Integration:
    id: str
    title: str
    source: str
    kind: str  # skill | module | bridge
    status: str  # stub | wired | sim
    trust: str  # safe | autopilot_only | manual_trust0
    skill: Optional[str] = None
    module: Optional[str] = None
    notes: str = ""
    tags: tuple[str, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["tags"] = list(self.tags)
        return d


_INTEGRATIONS: tuple[Integration, ...] = (
    Integration(
        id="pi",
        title="Pi coding harness",
        source="https://github.com/badlogic/pi-mono",
        kind="skill",
        status="wired",
        trust="manual_trust0",
        skill="pi-harness",
        notes="Patterns read/write/edit via ToolRegistry allowlist",
        tags=("coding", "skills"),
    ),
    Integration(
        id="ruview",
        title="RuView WiFi sensing",
        source="https://github.com/ruvnet/RuView",
        kind="bridge",
        status="sim",
        trust="safe",
        skill="ruview-sense",
        module="ruview_bridge",
        notes="Presence/CSI SIM; claim-check honesty guardrail",
        tags=("sensing", "wifi"),
    ),
    Integration(
        id="openship",
        title="Openship deploy (oblien)",
        source="https://github.com/oblien/openship",
        kind="bridge",
        status="sim",
        trust="autopilot_only",
        skill="openship-deploy",
        module="openship_deploy",
        notes="Self-host deploy MCP/API; mutatif Autopilot-only",
        tags=("deploy", "mcp"),
    ),
    Integration(
        id="code-review-graph",
        title="Code Review Graph",
        source="https://github.com/tirth8205/code-review-graph",
        kind="bridge",
        status="sim",
        trust="safe",
        skill="code-review-graph",
        module="code_review_graph_bridge",
        notes="Local SQLite AST graph; optional pip dep",
        tags=("code", "graph"),
    ),
    Integration(
        id="i-have-adhd",
        title="ADHD-friendly output",
        source="https://github.com/ayghri/i-have-adhd",
        kind="skill",
        status="wired",
        trust="safe",
        skill="i-have-adhd",
        notes="Session toggle in gaia_chat",
        tags=("ux", "skills"),
    ),
    Integration(
        id="orca",
        title="Orca fleet / worktrees",
        source="https://github.com/stablyai/orca",
        kind="bridge",
        status="sim",
        trust="autopilot_only",
        skill="orca-fleet",
        module="orca_orchestrator",
        notes="Parallel goals via gaia_agents + worktree sim",
        tags=("fleet", "orchestration"),
    ),
    Integration(
        id="omniroute",
        title="OmniRoute local gateway",
        source="https://github.com/diegosouzapw/OmniRoute",
        kind="bridge",
        status="wired",
        trust="safe",
        skill="omniroute-local",
        module="omniroute_local",
        notes="Ollama + mesh RJ45 only; no cloud providers",
        tags=("llm", "routing"),
    ),
    Integration(
        id="mattpocock-skills",
        title="Matt Pocock engineering skills",
        source="https://github.com/mattpocock/skills",
        kind="skill",
        status="wired",
        trust="safe",
        skill="ask-matt",
        notes="ask-matt, tdd, code-review, diagnose, implement + docs/agents",
        tags=("engineering", "skills"),
    ),
    Integration(
        id="worldmonitor",
        title="WorldMonitor feeds",
        source="https://github.com/koala73/worldmonitor",
        kind="bridge",
        status="sim",
        trust="safe",
        skill="worldmonitor",
        module="worldmonitor_feed",
        notes="Briefs cache/SIM; no Tauri/web dashboard clone",
        tags=("intel", "feeds"),
    ),
    Integration(
        id="unreal-hermes",
        title="Unreal Engine 5 × Hermes",
        source="https://docs.unrealengine.com/5.0/en-US/remote-control-for-unreal-engine/",
        kind="bridge",
        status="wired",
        trust="manual_trust0",
        skill="unreal-hermes",
        module="unreal_bridge",
        notes="Remote Control + codegen Ollama + revue Hermes cloud; write confirm=True",
        tags=("unreal", "gamedev", "hermes"),
    ),
    Integration(
        id="ai-agent-book",
        title="AI Agent Book formula",
        source="https://github.com/bojieli/ai-agent-book",
        kind="skill",
        status="wired",
        trust="safe",
        skill="agent-formula",
        notes="Agent=LLM+Context+Tools wired to O-R-A-V budgets",
        tags=("theory", "orav"),
    ),
)


def list_integrations() -> dict:
    items = [i.to_dict() for i in _INTEGRATIONS]
    if gc and hasattr(gc, "ok"):
        return gc.ok(integrations=items, count=len(items))
    return {"ok": True, "integrations": items, "count": len(items)}


def get_integration(integ_id: str) -> dict:
    for i in _INTEGRATIONS:
        if i.id == integ_id:
            if gc and hasattr(gc, "ok"):
                return gc.ok(**i.to_dict())
            return {"ok": True, **i.to_dict()}
    if gc and hasattr(gc, "err"):
        return gc.err(f"integration inconnue: {integ_id}", code="not_found")
    return {"ok": False, "error": f"integration inconnue: {integ_id}"}


def status() -> dict:
    by_status: dict[str, int] = {}
    for i in _INTEGRATIONS:
        by_status[i.status] = by_status.get(i.status, 0) + 1
    payload = {
        "count": len(_INTEGRATIONS),
        "by_status": by_status,
        "ids": [i.id for i in _INTEGRATIONS],
    }
    if gc and hasattr(gc, "ok"):
        return gc.ok(**payload)
    return {"ok": True, **payload}


def info() -> dict:
    return status()
