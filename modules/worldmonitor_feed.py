"""
worldmonitor_feed.py — WorldMonitor-style intel briefs (cache / SIM, no web UI).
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

_BACKEND = os.environ.get("GAIA_WORLDMONITOR_BACKEND", "sim").lower()

_SIM_BRIEFS = {
    "world": "SIM brief: tensions régionales stables; aucun signal critique local Gaia.",
    "tech": "SIM tech: focus agents locaux, graph code, gateways offline.",
    "energy": "SIM energy: cluster RJ45 nominal; budget tokens Autopilot à surveiller.",
}


def _ok(**data: Any) -> dict:
    if gc and hasattr(gc, "ok"):
        return gc.ok(**data)
    return {"ok": True, **data}


def _err(msg: str, code: str | None = None) -> dict:
    if gc and hasattr(gc, "err"):
        return gc.err(msg, code=code)
    return {"ok": False, "error": msg, **({"code": code} if code else {})}


def _cache_dir() -> Path:
    if gc and hasattr(gc, "GAIA_BASE"):
        root = Path(gc.GAIA_BASE)
    else:
        root = Path(os.environ.get("GAIA_BASE", ".")).resolve()
    d = root / "data" / "worldmonitor"
    d.mkdir(parents=True, exist_ok=True)
    return d


def brief(category: str = "world", country: str | None = None) -> dict:
    """Return a cached/SIM intelligence brief."""
    import re
    raw = (category or "world").lower().strip()
    # Prevent path traversal via category filename.
    if raw not in _SIM_BRIEFS:
        if not re.fullmatch(r"[a-z0-9_-]{1,32}", raw):
            return _err("category invalide", code="bad_args")
        cat = "world"
        text = _SIM_BRIEFS["world"]
    else:
        cat = raw
        text = _SIM_BRIEFS[cat]
    if country:
        text = f"{text} Focus pays={country.upper()} (SIM)."
    payload = {
        "category": cat,
        "country": country,
        "brief": text,
        "ts": time.time(),
        "backend": _BACKEND,
        "source": "sim-cache",
    }
    path = (_cache_dir() / f"{cat}.json").resolve()
    if not str(path).startswith(str(_cache_dir().resolve())):
        return _err("chemin cache invalide", code="path_denied")
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return _ok(**payload)


def list_categories() -> dict:
    """List available brief categories."""
    return _ok(categories=list(_SIM_BRIEFS.keys()), backend=_BACKEND)


def cache_status() -> dict:
    """List cached brief files."""
    files = sorted(p.name for p in _cache_dir().glob("*.json"))
    return _ok(files=files, backend=_BACKEND)


def status() -> dict:
    """WorldMonitor feed status."""
    return _ok(backend=_BACKEND, module="worldmonitor_feed", cached=len(list(_cache_dir().glob('*.json'))))


def info() -> dict:
    return status()
