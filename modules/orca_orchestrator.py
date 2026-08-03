"""
orca_orchestrator.py — Orca-style parallel goals / fleet (SIM worktrees).
"""
from __future__ import annotations

import json
import os
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

_BACKEND = os.environ.get("GAIA_ORCA_BACKEND", "sim").lower()


def _ok(**data: Any) -> dict:
    if gc and hasattr(gc, "ok"):
        return gc.ok(**data)
    return {"ok": True, **data}


def _err(msg: str, code: str | None = None) -> dict:
    if gc and hasattr(gc, "err"):
        return gc.err(msg, code=code)
    return {"ok": False, "error": msg, **({"code": code} if code else {})}


def _fleet_path() -> Path:
    if gc and hasattr(gc, "GAIA_BASE"):
        root = Path(gc.GAIA_BASE)
    else:
        root = Path(os.environ.get("GAIA_BASE", ".")).resolve()
    d = root / "data" / "orca"
    d.mkdir(parents=True, exist_ok=True)
    return d / "fleet.json"


def _load_fleet() -> dict:
    p = _fleet_path()
    if not p.exists():
        return {"runs": []}
    return json.loads(p.read_text(encoding="utf-8"))


def _save_fleet(data: dict) -> None:
    _fleet_path().write_text(json.dumps(data, indent=2), encoding="utf-8")


def _route_one(goal: str) -> dict:
    try:
        from modules import gaia_agents

        if hasattr(gaia_agents, "route"):
            return gaia_agents.route(goal)
        if hasattr(gaia_agents, "AgentCoordinator"):
            return gaia_agents.AgentCoordinator().route(goal)
    except Exception as e:
        return {"ok": False, "error": str(e), "goal": goal, "agent": "sim"}
    return {"ok": True, "goal": goal, "agent": "sim", "result": f"SIM handled: {goal[:80]}"}


def spawn_fleet(goals: list | None = None, max_workers: int = 3) -> dict:
    """Spawn parallel goals (SIM worktrees — Autopilot loop only)."""
    goals = goals or []
    if not goals:
        return _err("goals vide", code="bad_args")
    try:
        from core.autopilot import allow_mutation

        if not allow_mutation("orca_spawn"):
            return _err(
                "fleet bloqué: Autopilot OFF (trust manual). Active Autopilot loop.",
                code="trust_blocked",
            )
    except Exception as e:
        return _err(f"fleet bloqué: Autopilot indisponible ({e})", code="trust_blocked")

    run_id = str(uuid.uuid4())[:8]
    results = []
    with ThreadPoolExecutor(max_workers=min(max_workers, len(goals))) as ex:
        futs = {ex.submit(_route_one, g): g for g in goals}
        for fut in as_completed(futs):
            g = futs[fut]
            try:
                r = fut.result()
            except Exception as e:
                r = {"ok": False, "error": str(e)}
            results.append({
                "goal": g,
                "worktree": f"sim/{run_id}/{abs(hash(g)) % 10000}",
                "mutating_git": False,
                "result": r,
            })

    entry = {
        "id": run_id,
        "ts": time.time(),
        "goals": goals,
        "results": results,
        "backend": _BACKEND,
        "autopilot_mutating": True,
    }
    data = _load_fleet()
    data.setdefault("runs", []).append(entry)
    data["runs"] = data["runs"][-50:]
    _save_fleet(data)
    return _ok(run=entry)


def fleet_status() -> dict:
    """List recent fleet runs."""
    data = _load_fleet()
    runs = data.get("runs", [])
    return _ok(count=len(runs), latest=runs[-5:], backend=_BACKEND)


def status() -> dict:
    """Orca orchestrator status."""
    return _ok(backend=_BACKEND, module="orca_orchestrator", runs=len(_load_fleet().get("runs", [])))


def info() -> dict:
    return status()
