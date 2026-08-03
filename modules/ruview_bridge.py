"""
ruview_bridge.py — RuView-style WiFi sensing adapter (SIM + claim-check).

Honesty: WiFi CSI is NOT camera-grade. Accuracy claims must be MEASURED.
"""
from __future__ import annotations

import os
import re
import time
from typing import Any

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

_BACKEND = os.environ.get("GAIA_RUVIEW_BACKEND", "sim").lower()
_CLAIM_RE = re.compile(
    r"\b(\d{1,3}\s*%|accuracy|précision|camera-grade|caméra)\b",
    re.I,
)
_MEASURED_TAG = re.compile(r"\bMEASURED\b")


def _ok(**data: Any) -> dict:
    if gc and hasattr(gc, "ok"):
        return gc.ok(**data)
    return {"ok": True, **data}


def _err(msg: str, code: str | None = None) -> dict:
    if gc and hasattr(gc, "err"):
        return gc.err(msg, code=code)
    return {"ok": False, "error": msg, **({"code": code} if code else {})}


def onboard(path: str = "docker-demo") -> dict:
    """Pick RuView onboarding path (docker-demo|repo-build|live-esp32)."""
    paths = {
        "docker-demo": "SIM: replay CSI sample — no hardware",
        "repo-build": "SIM: cargo/python verify path not executed here",
        "live-esp32": "Needs ESP32 CSI node — unavailable in cloud; use SIM presence",
    }
    if path not in paths:
        return _err(f"path inconnu: {path}", code="bad_path")
    return _ok(path=path, next=paths[path], backend=_BACKEND)


def presence_sim(room: str = "salon") -> dict:
    """Simulate coarse WiFi presence for a room (not camera)."""
    # Deterministic-ish SIM signal
    occupied = (int(time.time()) // 30 + len(room)) % 3 != 0
    return _ok(
        room=room,
        occupied=occupied,
        confidence="coarse",
        measured=False,
        note="SIM presence — not camera-grade",
        backend=_BACKEND,
    )


def claim_check(text: str = "") -> dict:
    """Lint text for untagged / overstated sensing accuracy claims."""
    if not text:
        return _ok(pass_=True, issues=[])
    issues = []
    if _CLAIM_RE.search(text) and not _MEASURED_TAG.search(text):
        issues.append("accuracy/camera claim without MEASURED tag")
    return _ok(pass_=len(issues) == 0, issues=issues, text_preview=text[:120])


def node_monitor() -> dict:
    """Assert CSI flowing — SIM always reports no live node."""
    return _ok(csi_flowing=False, backend=_BACKEND, note="no ESP32 in this environment")


def status() -> dict:
    """RuView bridge status."""
    return _ok(backend=_BACKEND, module="ruview_bridge", live_hardware=False)


def info() -> dict:
    return status()
