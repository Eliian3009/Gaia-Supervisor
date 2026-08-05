"""Task canvas — mémoire court terme agent (style TencentDB Agent Memory).

Squelette v2.1 — **désactivé par défaut** (`task_canvas_enabled: false`).

- Offload sorties outils volumineuses → `memory/refs/{session}/{node_id}.md`
- Carte Mermaid compacte dans le contexte agent
- Drill-down : `load_ref(node_id)` récupère la preuve brute

Inspiré par : https://github.com/TencentCloud/TencentDB-Agent-Memory
Doc Gaia : docs/AGENT-MEMORY-LAYERS.md
"""
from __future__ import annotations

import json
import re
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

try:
    import gaia_common as gc
except ImportError:  # pragma: no cover
    from core import gaia_common as gc

_NODE_RE = re.compile(r"^[a-zA-Z0-9_-]{1,32}$")


def enabled() -> bool:
    return bool(gc.cfg("task_canvas_enabled", False))


def _base_memory() -> Path:
    return Path(str(gc.cfg("base_memory", r"D:\Gaia\memory")))


def refs_dir(session_id: Optional[str] = None) -> Path:
    base = _base_memory() / "refs"
    if session_id:
        return base / _safe_id(session_id)
    return base


def canvas_dir() -> Path:
    return _base_memory() / "canvas"


def _safe_id(value: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9_-]", "_", (value or "default")[:48])
    return s or "default"


def _serialize_payload(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    try:
        return json.dumps(value, ensure_ascii=False, indent=2, default=str)
    except Exception:
        return str(value)


def _action_fields(action: Any) -> Dict[str, Any]:
    if isinstance(action, dict):
        return {
            "name": action.get("name", "tool"),
            "args": action.get("args") or {},
            "status": action.get("status", ""),
            "result": action.get("result"),
            "error": action.get("error", "") or "",
            "duration_ms": action.get("duration_ms", 0),
        }
    status = getattr(getattr(action, "status", None), "value", str(getattr(action, "status", "")))
    return {
        "name": getattr(action, "name", "tool"),
        "args": getattr(action, "args", {}) or {},
        "status": status,
        "result": getattr(action, "result", None),
        "error": getattr(action, "error", "") or "",
        "duration_ms": getattr(action, "duration_ms", 0),
    }


@dataclass
class TaskNode:
    node_id: str
    action: str
    status: str = "pending"
    summary: str = ""
    result_ref: Optional[str] = None
    error: str = ""
    duration_ms: int = 0
    timestamp: float = field(default_factory=time.time)


@dataclass
class TaskCanvasState:
    session_id: str
    goal: str = ""
    nodes: List[TaskNode] = field(default_factory=list)
    updated_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "session_id": self.session_id,
            "goal": self.goal,
            "nodes": [asdict(n) for n in self.nodes],
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TaskCanvasState":
        nodes = [TaskNode(**n) for n in (data.get("nodes") or [])]
        return cls(
            session_id=data.get("session_id", "default"),
            goal=data.get("goal", ""),
            nodes=nodes,
            updated_at=float(data.get("updated_at") or time.time()),
        )


def _canvas_path(session_id: str) -> Path:
    return canvas_dir() / f"{_safe_id(session_id)}.json"


def load_canvas(session_id: str) -> TaskCanvasState:
    path = _canvas_path(session_id)
    if not path.exists():
        return TaskCanvasState(session_id=session_id)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return TaskCanvasState.from_dict(data)
    except Exception:
        return TaskCanvasState(session_id=session_id)


def save_canvas(state: TaskCanvasState) -> None:
    canvas_dir().mkdir(parents=True, exist_ok=True)
    state.updated_at = time.time()
    _canvas_path(state.session_id).write_text(
        json.dumps(state.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def _should_offload(text: str) -> bool:
    min_chars = int(gc.cfg("task_canvas_offload_min_chars", 400))
    return len(text) >= min_chars


def _make_summary(action_name: str, status: str, error: str, payload: str) -> str:
    if error:
        return f"{action_name} → {status}: {error[:120]}"
    line = payload.replace("\n", " ").strip()
    if len(line) > 160:
        line = line[:157] + "..."
    return f"{action_name} → {status}: {line or '(vide)'}"


def offload_result(
    session_id: str,
    node_id: str,
    action_name: str,
    payload: Any,
    *,
    error: str = "",
    status: str = "success",
) -> Dict[str, Any]:
    """Écrit la sortie brute dans refs/ et retourne le chemin relatif."""
    if not enabled():
        return gc.err("Task canvas désactivé", code="task_canvas_disabled")
    nid = _safe_id(node_id)
    if not _NODE_RE.match(nid):
        return gc.err("node_id invalide", code="bad_args")
    text = _serialize_payload(payload)
    if error:
        text = f"# Erreur\n\n{error}\n\n# Payload\n\n{text}"
    out_dir = refs_dir(session_id)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{nid}.md"
    header = (
        f"# Gaia task ref — {nid}\n\n"
        f"- action: `{action_name}`\n"
        f"- status: `{status}`\n"
        f"- session: `{session_id}`\n\n"
        "---\n\n"
    )
    out_path.write_text(header + text, encoding="utf-8")
    rel = str(out_path.relative_to(_base_memory())).replace("\\", "/")
    return gc.ok(node_id=nid, result_ref=rel, path=str(out_path), bytes=len(text))


def record_action(
    session_id: str,
    goal: str,
    action: Any,
    *,
    node_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Enregistre une action dans le canvas ; offload si volumineuse."""
    if not enabled():
        return gc.err("Task canvas désactivé", code="task_canvas_disabled")
    fields = _action_fields(action)
    nid = node_id or f"n{len(load_canvas(session_id).nodes) + 1:03d}"
    state = load_canvas(session_id)
    if goal and not state.goal:
        state.goal = goal[:500]
    payload = _serialize_payload(fields["result"])
    if fields["error"]:
        payload = f"{fields['error']}\n{payload}"
    result_ref = None
    if _should_offload(payload):
        off = offload_result(
            session_id,
            nid,
            fields["name"],
            fields["result"],
            error=str(fields["error"] or ""),
            status=str(fields["status"] or "unknown"),
        )
        if off.get("ok"):
            result_ref = off.get("result_ref")
    node = TaskNode(
        node_id=nid,
        action=fields["name"],
        status=str(fields["status"] or "unknown"),
        summary=_make_summary(fields["name"], str(fields["status"]), str(fields["error"]), payload),
        result_ref=result_ref,
        error=str(fields["error"] or ""),
        duration_ms=int(fields["duration_ms"] or 0),
    )
    state.nodes.append(node)
    save_canvas(state)
    return gc.ok(
        node_id=nid,
        result_ref=result_ref,
        offloaded=bool(result_ref),
        mermaid=to_mermaid(state),
    )


def to_mermaid(state: Union[TaskCanvasState, str], *, goal: str = "") -> str:
    """Génère un flowchart Mermaid compact à partir du canvas."""
    if isinstance(state, str):
        state = load_canvas(state)
    if goal and not state.goal:
        state.goal = goal
    lines = ["flowchart TD"]
    g = (state.goal or "tâche").replace('"', "'")[:80]
    lines.append(f'  goal["🎯 {g}"]')
    prev = "goal"
    for node in state.nodes:
        nid = _safe_id(node.node_id)
        label = node.summary.replace('"', "'").replace("\n", " ")[:100]
        shape = f'{nid}["{label}"]'
        if node.status in ("failed", "revise") or node.error:
            shape = nid + '{{"' + label + '"}}'
        lines.append(f"  {shape}")
        lines.append(f"  {prev} --> {nid}")
        if node.result_ref:
            ref = node.result_ref.replace('"', "'")
            lines.append(f'  {nid} -.->|ref| ref_{nid}["📄 {ref}"]')
        prev = nid
    text = "\n".join(lines)
    max_chars = int(gc.cfg("task_canvas_mermaid_max_chars", 4000))
    if len(text) > max_chars:
        text = text[: max_chars - 20] + '\n  trunc["…"]'
    return text


def load_ref(session_id: str, node_id: str) -> Dict[str, Any]:
    """Drill-down : charge la preuve brute offloadée."""
    if not enabled():
        return gc.err("Task canvas désactivé", code="task_canvas_disabled")
    state = load_canvas(session_id)
    nid = _safe_id(node_id)
    node = next((n for n in state.nodes if _safe_id(n.node_id) == nid), None)
    if not node or not node.result_ref:
        return gc.err(f"ref introuvable pour {node_id}", code="not_found")
    path = _base_memory() / Path(node.result_ref.replace("\\", "/"))
    if not path.exists():
        return gc.err(f"fichier ref absent: {node.result_ref}", code="missing_file")
    return gc.ok(
        node_id=nid,
        result_ref=node.result_ref,
        content=path.read_text(encoding="utf-8")[:100000],
    )


def compress_for_context(session_id: str) -> Dict[str, Any]:
    """Résumé injectable dans le prompt agent (carte + métadonnées)."""
    if not enabled():
        return gc.err("Task canvas désactivé", code="task_canvas_disabled")
    state = load_canvas(session_id)
    mermaid = to_mermaid(state)
    offloaded = sum(1 for n in state.nodes if n.result_ref)
    return gc.ok(
        session_id=session_id,
        goal=state.goal,
        node_count=len(state.nodes),
        offloaded_count=offloaded,
        mermaid=mermaid,
        hint="Utiliser load_ref(session_id, node_id) pour le détail brut",
    )


def memory_layers() -> Dict[str, Any]:
    """Cartographie L0–L3 Gaia (long terme — complète memory_store v2.2)."""
    return gc.ok(
        layers={
            "L0": {"name": "Conversation", "gaia": "learning_log.jsonl + canvas JSON"},
            "L1": {"name": "Atom", "gaia": "memory_store.remember / recall"},
            "L2": {"name": "Scenario", "gaia": "memory_store.query + profiles (v2.2)"},
            "L3": {"name": "Persona", "gaia": "profiles.yaml + get_profile (M13)"},
        },
        short_term="task_canvas (Mermaid + refs/)",
        reference="TencentDB-Agent-Memory (MIT) — patterns natifs Python",
        doc="docs/AGENT-MEMORY-LAYERS.md",
    )


def status() -> Dict[str, Any]:
    return gc.ok(
        enabled=enabled(),
        phase="v2.1-skeleton",
        refs_root=str(refs_dir()),
        canvas_root=str(canvas_dir()),
        offload_min_chars=int(gc.cfg("task_canvas_offload_min_chars", 400)),
        doc="docs/AGENT-MEMORY-LAYERS.md",
    )
