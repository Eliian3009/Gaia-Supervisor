"""
openship_deploy.py — oblien/openship self-host deploy bridge (SIM by default).

Mutative deploy is Autopilot-only unless caller sets force_manual_confirm path.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

_BACKEND = os.environ.get("GAIA_OPENSHIP_BACKEND", "sim").lower()


def _base() -> Path:
    if gc and hasattr(gc, "GAIA_BASE"):
        return Path(gc.GAIA_BASE)
    return Path(os.environ.get("GAIA_BASE", ".")).resolve()


def _data_dir() -> Path:
    d = _base() / "data" / "openship"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _state_path() -> Path:
    return _data_dir() / "projects.json"


def _load() -> dict:
    p = _state_path()
    if not p.exists():
        data = {
            "projects": [
                {"id": "gaia-opal", "name": "Gaia-Opal", "status": "ready", "url": "native://gaia-opal"},
                {"id": "gaia-supervisor", "name": "Gaia-Supervisor", "status": "idle", "url": "sim://supervisor"},
            ]
        }
        p.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return data
    return json.loads(p.read_text(encoding="utf-8"))


def _save(data: dict) -> None:
    _state_path().write_text(json.dumps(data, indent=2), encoding="utf-8")


def _ok(**data: Any) -> dict:
    if gc and hasattr(gc, "ok"):
        return gc.ok(**data)
    return {"ok": True, **data}


def _err(msg: str, code: str | None = None) -> dict:
    if gc and hasattr(gc, "err"):
        return gc.err(msg, code=code)
    return {"ok": False, "error": msg, **({"code": code} if code else {})}


def openship_list() -> dict:
    """List Openship projects (SIM)."""
    data = _load()
    return _ok(projects=data.get("projects", []), backend=_BACKEND)


def openship_status(project_id: str = "gaia-opal") -> dict:
    """Status of one project."""
    data = _load()
    for p in data.get("projects", []):
        if p.get("id") == project_id:
            return _ok(project=p, backend=_BACKEND)
    return _err(f"project inconnu: {project_id}", code="not_found")


def openship_deploy(project_id: str = "gaia-opal", note: str = "") -> dict:
    """Simulate deploy. Callers must respect Autopilot policy for mutation."""
    try:
        from core.autopilot import allow_mutation

        if not allow_mutation("openship_deploy"):
            return _err(
                "deploy bloqué: Autopilot OFF (trust manual). Active Autopilot ou confirme manuellement.",
                code="trust_blocked",
            )
    except Exception as e:
        # Fail closed: never mutate if Autopilot policy cannot be verified.
        return _err(
            f"deploy bloqué: Autopilot indisponible ({e})",
            code="trust_blocked",
        )

    data = _load()
    found = None
    for p in data.get("projects", []):
        if p.get("id") == project_id:
            p["status"] = "deployed"
            p["last_deploy"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            p["note"] = note or "sim deploy"
            found = p
            break
    if not found:
        return _err(f"project inconnu: {project_id}", code="not_found")
    _save(data)
    log = _data_dir() / "deploy.log"
    with log.open("a", encoding="utf-8") as f:
        f.write(f"{found['last_deploy']} deploy {project_id} ok\n")
    return _ok(project=found, backend=_BACKEND, mutated=True)


def status() -> dict:
    """Openship bridge status."""
    return _ok(backend=_BACKEND, module="openship_deploy", projects=len(_load().get("projects", [])))


def info() -> dict:
    return status()
