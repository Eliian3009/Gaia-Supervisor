"""Export sessions Gaia-Opal vers STS-Format (Hugging Face agent-traces / trace-commons).

Squelette v2.0 — anonymisation locale, Trust=0 (rien n'est uploadé sans action explicite).
Spec: https://huggingface.co/docs/hub/session-traces-format
"""
from __future__ import annotations

import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence

try:
    import gaia_common as gc
except ImportError:  # pragma: no cover
    from core import gaia_common as gc

HARNESS_ID = "gaia-opal"
_SCHEMA_VERSION = "gaia-trace-export/1.0"

# Patterns anonymisation (ordre important — tokens avant emails)
_REDACT_PATTERNS: List[tuple[re.Pattern[str], str]] = [
    (re.compile(r"(?i)(api[_-]?key|token|secret|password|bearer)\s*[:=]\s*\S+"), r"\1=<REDACTED>"),
    (re.compile(r"(?i)(confirm[_-]?token|hmac)\s*[:=]\s*[A-Za-z0-9._-]{8,}"), r"\1=<REDACTED>"),
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "<EMAIL>"),
    (re.compile(r"(?i)D:\\\\Gaia(?:\\\\[^\s\"']*)?"), r"D:\\Gaia<REDACTED>"),
    (re.compile(r"(?i)/(?:root|home|Users)/[^\s\"']+"), "<PATH>"),
    (re.compile(r"\b10\.0\.0\.\d+\b"), "<CLUSTER_IP>"),
    (re.compile(r"(?i)(client_id|tenant_id)\s*[:=]\s*[0-9a-f-]{8,}"), r"\1=<REDACTED>"),
]


def _gaia_base() -> str:
    try:
        return str(gc.cfg("base", str(gc.GAIA_BASE)))
    except Exception:
        return str(gc.GAIA_BASE)


def anonymize_text(text: str, extra_paths: Optional[Sequence[str]] = None) -> str:
    """Retire secrets, emails, chemins Gaia et IPs cluster."""
    if not text:
        return ""
    out = str(text)
    base = _gaia_base()
    if base and base != str(gc.GAIA_BASE):
        out = out.replace(base, str(gc.GAIA_BASE) + "<REDACTED>")
    for p in extra_paths or ():
        if p:
            out = out.replace(str(p), "<PATH>")
    for pat, repl in _REDACT_PATTERNS:
        out = pat.sub(repl, out)
    return out


def session_header(
    session_id: Optional[str] = None,
    name: str = "",
    *,
    goal: str = "",
    trust0: bool = True,
    version: Optional[str] = None,
) -> Dict[str, Any]:
    """Ligne d'en-tête STS-Format."""
    sid = session_id or str(uuid.uuid4())[:12]
    meta: Dict[str, Any] = {
        "type": "session",
        "harness": HARNESS_ID,
        "id": sid,
        "schema": _SCHEMA_VERSION,
        "gaia_version": version or getattr(gc, "GAIA_VERSION", "unknown"),
        "trust0": trust0,
        "exported_at": datetime.now(timezone.utc).isoformat(),
    }
    if name:
        meta["name"] = anonymize_text(name)[:200]
    if goal:
        meta["goal"] = anonymize_text(goal)[:500]
    return meta


def message_line(
    role: str,
    content: str,
    *,
    tool_calls: Optional[List[Dict[str, Any]]] = None,
    tool_call_id: Optional[str] = None,
    reasoning_content: Optional[str] = None,
    model: Optional[str] = None,
    timestamp_ms: Optional[int] = None,
) -> Dict[str, Any]:
    """Une ligne message STS-Format."""
    msg: Dict[str, Any] = {
        "role": role,
        "content": anonymize_text(content or ""),
    }
    if reasoning_content:
        msg["reasoningContent"] = anonymize_text(reasoning_content)
    if tool_calls:
        msg["toolCalls"] = [
            {
                "id": tc.get("id", f"call_{i}"),
                "function": {
                    "name": tc.get("name", tc.get("function", {}).get("name", "tool")),
                    "arguments": json.dumps(tc.get("arguments", tc.get("args", {})), ensure_ascii=False)
                    if not isinstance(tc.get("arguments"), str)
                    else anonymize_text(str(tc.get("arguments"))),
                },
            }
            for i, tc in enumerate(tool_calls)
        ]
    if tool_call_id:
        msg["toolCallId"] = tool_call_id
    if model:
        msg["model"] = model
    if timestamp_ms is not None:
        msg["timestamp"] = timestamp_ms
    return {"type": "message", "message": msg}


def _serialize_action(action: Any) -> Dict[str, Any]:
    """Normalise Action dataclass ou dict."""
    if isinstance(action, dict):
        return action
    return {
        "name": getattr(action, "name", "unknown"),
        "args": getattr(action, "args", {}) or {},
        "status": getattr(getattr(action, "status", None), "value", str(getattr(action, "status", ""))),
        "result": getattr(action, "result", None),
        "error": getattr(action, "error", "") or "",
        "duration_ms": getattr(action, "duration_ms", 0),
        "expected_outcome": getattr(action, "expected_outcome", "") or "",
    }


def actions_to_messages(
    actions: Iterable[Any],
    *,
    goal: str = "",
    reasoning: str = "",
    model: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Convertit l'historique agent_loop en lignes STS."""
    lines: List[Dict[str, Any]] = []
    if goal:
        lines.append(message_line("user", goal, model=model))
    if reasoning:
        lines.append(
            message_line(
                "assistant",
                "",
                reasoning_content=reasoning,
                model=model,
            )
        )
    for i, raw in enumerate(actions):
        act = _serialize_action(raw)
        call_id = f"gaia_call_{i}"
        args = act.get("args") or {}
        lines.append(
            message_line(
                "assistant",
                f"Appel outil: {act.get('name', 'tool')}",
                tool_calls=[{"id": call_id, "name": act["name"], "arguments": args}],
                model=model,
            )
        )
        result_payload = act.get("result")
        if isinstance(result_payload, (dict, list)):
            tool_content = json.dumps(result_payload, ensure_ascii=False, default=str)[:8000]
        else:
            tool_content = str(result_payload or act.get("error") or "")[:8000]
        lines.append(message_line("tool", tool_content, tool_call_id=call_id))
        status = act.get("status", "")
        if status in ("failed", "revise") or act.get("error"):
            lines.append(
                message_line(
                    "assistant",
                    f"Échec / révision: {act.get('error') or status}",
                    model=model,
                )
            )
    return lines


def export_cycle_result(
    result: Dict[str, Any],
    *,
    session_id: Optional[str] = None,
    model: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Exporte le retour de agent_loop.run_cycle() ou tick()."""
    goal = (result.get("goal") or "").strip()
    status = result.get("status", "unknown")
    name = f"Gaia Autopilot — {status}"
    if goal:
        name = f"{goal[:80]}… ({status})" if len(goal) > 80 else f"{goal} ({status})"

    header = session_header(session_id=session_id, name=name, goal=goal)
    history = result.get("history") or result.get("actions") or []
    reasoning = ""
    plan = result.get("plan")
    if plan is not None:
        reasoning = getattr(plan, "reasoning", "") or (plan.get("reasoning") if isinstance(plan, dict) else "")

    messages = actions_to_messages(history, goal=goal if not history else "", reasoning=reasoning, model=model)
    # Si history présent, goal déjà en user message via actions_to_messages seulement si pas history
    if history and goal:
        messages.insert(0, message_line("user", goal, model=model))
    elif not messages and goal:
        messages = [message_line("user", goal, model=model)]

    return [header] + messages


def export_agent_state(
    state: Any,
    *,
    goal: str = "",
    model: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Exporte AgentState (session_id + action_history)."""
    sid = getattr(state, "session_id", None)
    goal = goal or getattr(state, "goal", "") or ""
    header = session_header(session_id=sid, name=goal[:120] or "Gaia session", goal=goal)
    history = getattr(state, "action_history", []) or []
    return [header] + actions_to_messages(history, goal="", model=model)


def write_trace_jsonl(
    path: Path | str,
    lines: Sequence[Dict[str, Any]],
    *,
    mkdir: bool = True,
) -> Dict[str, Any]:
    """Écrit un fichier JSONL STS-Format."""
    p = Path(path)
    if mkdir:
        p.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with p.open("w", encoding="utf-8") as f:
        for line in lines:
            f.write(json.dumps(line, ensure_ascii=False, default=str) + "\n")
            count += 1
    return gc.ok(
        path=str(p),
        lines=count,
        harness=HARNESS_ID,
        format="sts-jsonl",
    )


def default_export_dir() -> Path:
    base = Path(_gaia_base())
    return base / "traces" / "export"


def export_cycle_to_file(
    result: Dict[str, Any],
    *,
    out_dir: Optional[Path | str] = None,
    session_id: Optional[str] = None,
    model: Optional[str] = None,
) -> Dict[str, Any]:
    """Export fichier prêt pour revue locale ou upload HF."""
    lines = export_cycle_result(result, session_id=session_id, model=model)
    sid = lines[0].get("id", "session")
    directory = Path(out_dir) if out_dir else default_export_dir()
    out_path = directory / f"{sid}.jsonl"
    write_res = write_trace_jsonl(out_path, lines)
    return gc.ok(
        **write_res,
        session_id=sid,
        message="Trace exportée localement — revue manuelle avant tout upload public",
    )


def load_filters() -> Dict[str, Any]:
    """Charge config/agent_trace_filters.json."""
    root = Path(__file__).resolve().parents[1]
    fp = root / "config" / "agent_trace_filters.json"
    if not fp.exists():
        return {}
    return json.loads(fp.read_text(encoding="utf-8"))


def status() -> Dict[str, Any]:
    return gc.ok(
        harness=HARNESS_ID,
        format="sts-jsonl",
        phase="v2.0-skeleton",
        filters_config="config/agent_trace_filters.json",
        doc="docs/AGENT-TRACES-DATASETS.md",
    )
