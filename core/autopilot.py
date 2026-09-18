"""
autopilot.py — Gaia Autopilot policy (mode B: autonomous when ON).

When enabled + not kill-switched:
  - agent_loop path may mutate without HMAC/UI confirm (rupture Trust=0 on loop only)
  - audit every mutation to data/autopilot_audit.jsonl

Env kill-switch: GAIA_AUTOPILOT=0 forces OFF.
"""
from __future__ import annotations

import contextvars
import json
import os
import threading
import time
from pathlib import Path
from typing import Any, Optional

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    try:
        from core import gaia_common as gc
    except Exception:
        gc = None

_LOCK = threading.RLock()
# Thread/task-scoped: never leak agent_loop trust into other threads/UI.
_CALLER_CTX: contextvars.ContextVar[str] = contextvars.ContextVar(
    "gaia_autopilot_caller", default="manual"
)
_STATE: dict[str, Any] = {
    "enabled": False,
    "policy": "autonomous",
    "kill_switch": False,
    "interval_sec": 15.0,
    "allowed_tools": [
        "openship_deploy",
        "orca_spawn",
        "wifi_force",
        "bt_force",
        "confirm_send",
        "network_force_connect",
        "mail_confirm_send",
    ],
}


_BASE_CACHE: Path | None = None


def _base() -> Path:
    global _BASE_CACHE
    if _BASE_CACHE is not None:
        return _BASE_CACHE
    if gc and hasattr(gc, "GAIA_BASE"):
        _BASE_CACHE = Path(gc.GAIA_BASE)
    else:
        _BASE_CACHE = Path(os.environ.get("GAIA_BASE", ".")).resolve()
    return _BASE_CACHE


def _queue_path() -> Path:
    d = _base() / "data" / "autopilot"
    d.mkdir(parents=True, exist_ok=True)
    return d / "goal_queue.json"


def _audit_path() -> Path:
    d = _base() / "data" / "autopilot"
    d.mkdir(parents=True, exist_ok=True)
    return d / "audit.jsonl"


def _ok(**data: Any) -> dict:
    if gc and hasattr(gc, "ok"):
        return gc.ok(**data)
    return {"ok": True, **data}


def _err(msg: str, code: str | None = None) -> dict:
    if gc and hasattr(gc, "err"):
        return gc.err(msg, code=code)
    return {"ok": False, "error": msg, **({"code": code} if code else {})}


def _env_kill() -> bool:
    return os.environ.get("GAIA_AUTOPILOT", "1").strip() == "0"


def is_enabled() -> bool:
    with _LOCK:
        if _env_kill() or _STATE["kill_switch"]:
            return False
        return bool(_STATE["enabled"])


def set_caller_context(ctx: str) -> contextvars.Token:
    """Set caller context; returns token for reset_caller_context()."""
    return _CALLER_CTX.set(ctx if ctx in ("manual", "agent_loop") else "manual")


def enter_agent_loop_context() -> contextvars.Token:
    """Enter Autopilot agent_loop trust context; always reset with token."""
    return _CALLER_CTX.set("agent_loop")


def reset_caller_context(token: contextvars.Token | None = None) -> None:
    """Restore previous caller context (or fall back to manual)."""
    if token is not None:
        try:
            _CALLER_CTX.reset(token)
            return
        except Exception:
            pass
    _CALLER_CTX.set("manual")


def get_caller_context() -> str:
    return _CALLER_CTX.get() or "manual"


def allow_mutation(tool: str) -> bool:
    """True if tool may mutate without Trust=0 confirm (Autopilot loop path)."""
    if _env_kill():
        return False
    with _LOCK:
        if _STATE["kill_switch"] or not _STATE["enabled"]:
            return False
        if _STATE["policy"] != "autonomous":
            return False
        allowed = list(_STATE["allowed_tools"])
    if get_caller_context() != "agent_loop":
        return False
    # Exact allowlist only — no prefix grants (openship_*, orca_*).
    return tool in allowed


def enable(interval_sec: float = 15.0) -> dict:
    """Enable Autopilot autonomous policy."""
    with _LOCK:
        if _env_kill():
            return _err("GAIA_AUTOPILOT=0 kill-switch", code="kill_switch")
        _STATE["enabled"] = True
        _STATE["kill_switch"] = False
        _STATE["policy"] = "autonomous"
        _STATE["interval_sec"] = float(interval_sec)
    audit("autopilot_enable", {"interval_sec": interval_sec}, {"ok": True})
    return status()


def disable() -> dict:
    """Disable Autopilot (Trust=0 interactive resumes fully)."""
    with _LOCK:
        _STATE["enabled"] = False
    audit("autopilot_disable", {}, {"ok": True})
    return status()


def kill_switch(on: bool = True) -> dict:
    """Immediate kill-switch (also honor GAIA_AUTOPILOT=0)."""
    with _LOCK:
        _STATE["kill_switch"] = bool(on)
        if on:
            _STATE["enabled"] = False
    audit("kill_switch", {"on": on}, {"ok": True})
    return status()


def status() -> dict:
    """Autopilot status."""
    with _LOCK:
        st = dict(_STATE)
    configured = bool(st.get("enabled"))
    st["configured_enabled"] = configured
    st["caller_context"] = get_caller_context()
    st["env_kill"] = _env_kill()
    st["effective_enabled"] = is_enabled()
    # Prefer effective for consumers that still read `enabled`
    st["enabled"] = st["effective_enabled"]
    st["queue_len"] = len(list_goals().get("goals", []))
    return _ok(**st)


def info() -> dict:
    return status()


def enqueue_goal(goal: str, priority: int = 5, meta: Optional[dict] = None) -> dict:
    """Append a goal to the Autopilot queue."""
    goal = (goal or "").strip()
    if not goal:
        return _err("goal vide", code="bad_args")
    item = {
        "id": f"g{int(time.time()*1000)%100000000}",
        "goal": goal,
        "priority": int(priority),
        "meta": meta or {},
        "status": "pending",
        "created": time.time(),
    }
    with _LOCK:
        data = _load_queue()
        data.setdefault("goals", []).append(item)
        _save_queue(data)
    audit("enqueue", item, {"ok": True})
    return _ok(goal=item)


def list_goals() -> dict:
    """List queued goals."""
    with _LOCK:
        data = _load_queue()
    return _ok(goals=data.get("goals", []))


def pop_goal() -> dict:
    """Pop highest-priority pending goal."""
    with _LOCK:
        data = _load_queue()
        goals = data.get("goals", [])
        pending = [g for g in goals if g.get("status") == "pending"]
        if not pending:
            return _err("queue vide", code="empty")
        pending.sort(key=lambda g: (-int(g.get("priority", 5)), float(g.get("created", 0))))
        item = pending[0]
        for g in goals:
            if g.get("id") == item["id"]:
                g["status"] = "running"
                break
        _save_queue(data)
    return _ok(goal=item)


def complete_goal(goal_id: str, result: Any = None, ok: bool = True) -> dict:
    """Mark goal completed/failed."""
    safe = _json_safe(result)
    with _LOCK:
        data = _load_queue()
        for g in data.get("goals", []):
            if g.get("id") == goal_id:
                g["status"] = "done" if ok else "failed"
                g["result"] = safe
                g["finished"] = time.time()
                _save_queue(data)
                audit("complete", {"id": goal_id}, {"ok": ok, "result": safe})
                return _ok(goal=g)
    return _err(f"goal inconnu: {goal_id}", code="not_found")


def _json_safe(obj: Any) -> Any:
    if obj is None or isinstance(obj, (str, int, float, bool)):
        return obj
    if isinstance(obj, dict):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(x) for x in obj]
    # Enum / dataclass-ish
    try:
        from enum import Enum
        if isinstance(obj, Enum):
            return obj.value
    except Exception:
        pass
    if hasattr(obj, "__dict__"):
        try:
            return {k: _json_safe(v) for k, v in vars(obj).items() if not k.startswith("_")}
        except Exception:
            return str(obj)
    return str(obj)


def _save_queue(data: dict) -> None:
    safe = _json_safe(data)
    _queue_path().write_text(json.dumps(safe, indent=2, ensure_ascii=False), encoding="utf-8")


def clear_done() -> dict:
    """Remove done/failed goals from queue."""
    with _LOCK:
        data = _load_queue()
        kept = [g for g in data.get("goals", []) if g.get("status") == "pending"]
        data["goals"] = kept
        _save_queue(data)
    return _ok(goals=kept)


def audit(action: str, args: Any, result: Any) -> None:
    """Append audit line."""
    line = {
        "ts": time.time(),
        "action": action,
        "args": args,
        "result": result if not isinstance(result, dict) else {k: result[k] for k in list(result)[:12]},
        "enabled": is_enabled(),
        "caller": get_caller_context(),
    }
    try:
        with _audit_path().open("a", encoding="utf-8") as f:
            f.write(json.dumps(line, ensure_ascii=False, default=str) + "\n")
    except OSError:
        pass


def read_audit(limit: int = 50) -> dict:
    """Read last audit lines."""
    path = _audit_path()
    if not path.exists():
        return _ok(lines=[])
    lines = path.read_text(encoding="utf-8").splitlines()
    parsed = []
    for ln in lines[-limit:]:
        try:
            parsed.append(json.loads(ln))
        except json.JSONDecodeError:
            parsed.append({"raw": ln})
    return _ok(lines=parsed)


def _load_queue() -> dict:
    p = _queue_path()
    if not p.exists():
        return {"goals": []}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {"goals": []}
