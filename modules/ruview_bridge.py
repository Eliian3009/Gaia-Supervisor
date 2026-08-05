"""
ruview_bridge.py — RuView-style WiFi sensing adapter.

Mode réel : nœud ESP32 émettant des trames CSI sur un port série (pyserial).
Mode SIM : présence coarse déterministe (fallback offline honnête, jamais
'camera-grade'). Le backend est choisi par GAIA_RUVIEW_BACKEND=real|sim.

Honesty: WiFi CSI is NOT camera-grade. Accuracy claims must be MEASURED.
"""
from __future__ import annotations

import json
import os
import re
import time
from typing import Any

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

_BACKEND = os.environ.get("GAIA_RUVIEW_BACKEND", "real").lower()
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


def backend() -> str:
    return _BACKEND


# ── Mode RÉEL : ESP32 CSI sur port série ──────────────────────────────────

def _serial_port() -> str | None:
    return os.environ.get("GAIA_RUVIEW_PORT")  # ex: COM3 ou /dev/ttyUSB0


def _read_csi_once(port: str, timeout: float = 2.0) -> dict | None:
    """Lit une trame CSI sur le port série. Retourne {"amp":[...],"phase":[...]}
    ou None si pas de matériel / lib manquante."""
    try:
        import serial  # pyserial
    except Exception:
        return None
    try:
        with serial.Serial(port, 115200, timeout=timeout) as s:
            line = s.readline().decode("utf-8", "replace").strip()
        if not line:
            return None
        obj = json.loads(line)
        if "csi" not in obj and "amp" not in obj:
            return None
        return obj
    except Exception:
        return None


def _csi_to_presence(csi: dict) -> dict:
    """Heuristique coarse : variance d'amplitude -> occupé ou non.
    Jamais 'camera-grade' : on taggue measured=False par honnêteté (pas de
    calibration lab). On pourrait passer measured=True si un dataset calib
    est fourni via GAIA_RUVIEW_CALIB."""
    amp = csi.get("amp") or csi.get("csi") or []
    if not amp:
        return {"occupied": False, "confidence": "unknown", "measured": False}
    try:
        vals = [float(x) for x in amp]
        var = sum((v - sum(vals) / len(vals)) ** 2 for v in vals) / max(len(vals), 1)
    except Exception:
        return {"occupied": False, "confidence": "unknown", "measured": False}
    # Seuil simple (à calibrer) : variance > 50 = mouvement -> occupé
    occupied = var > 50.0
    return {
        "occupied": occupied,
        "confidence": "coarse",
        "measured": bool(os.environ.get("GAIA_RUVIEW_CALIB")),
        "variance": round(var, 2),
    }


def presence_real(room: str = "salon") -> dict:
    """Présence réelle depuis ESP32 CSI. Erreur honnête si pas de matériel."""
    port = _serial_port()
    if not port:
        return _err(
            f"GAIA_RUVIEW_PORT non configuré — pas de fallback SIM",
            code="hardware_missing",
        )
    csi = _read_csi_once(port)
    if csi is None:
        return _err(
            f"ESP32 absent ou sans trame CSI sur {port}",
            code="hardware_missing",
        )
    p = _csi_to_presence(csi)
    return _ok(room=room, backend="real", live_hardware=True, **p)


def _sim_presence(room: str = "salon") -> dict:
    occupied = (int(time.time()) // 30 + len(room)) % 3 != 0
    return {
        "occupied": occupied,
        "confidence": "coarse",
        "measured": False,
    }


def presence_sim(room: str = "salon") -> dict:
    """Simulate coarse WiFi presence for a room (not camera)."""
    sim = _sim_presence(room)
    sim["note"] = "SIM presence — not camera-grade"
    return _ok(room=room, backend="sim", **sim)


# ── API publique (dispatch real/sim) ──────────────────────────────────────

def presence(room: str = "salon") -> dict:
    """Présence CSI réelle (ESP32). SIM seulement si GAIA_ALLOW_SIM=1."""
    if _BACKEND == "sim":
        try:
            from core.network_backend_pref import sim_allowed
            if sim_allowed():
                return presence_sim(room)
        except Exception:
            pass
        return _err("backend SIM désactivé — configure GAIA_RUVIEW_PORT", code="backend_unavailable")
    return presence_real(room)


def onboard(path: str = "docker-demo") -> dict:
    """Pick RuView onboarding path (docker-demo|repo-build|live-esp32)."""
    paths = {
        "docker-demo": "SIM: replay CSI sample — no hardware",
        "repo-build": "SIM: cargo/python verify path not executed here",
        "live-esp32": "Real ESP32 CSI node over GAIA_RUVIEW_PORT (serial)",
    }
    if path not in paths:
        return _err(f"path inconnu: {path}", code="bad_path")
    return _ok(path=path, next=paths[path], backend=_BACKEND)


def claim_check(text: str = "") -> dict:
    """Lint text for untagged / overstated sensing accuracy claims."""
    if not text:
        return _ok(pass_=True, issues=[])
    issues = []
    if _CLAIM_RE.search(text) and not _MEASURED_TAG.search(text):
        issues.append("accuracy/camera claim without MEASURED tag")
    return _ok(pass_=len(issues) == 0, issues=issues, text_preview=text[:120])


def node_monitor() -> dict:
    """Assert CSI flowing — real backend checks serial, sim reports none."""
    if _BACKEND == "real":
        port = _serial_port()
        ok = bool(port) and _read_csi_once(port) is not None
        return _ok(csi_flowing=ok, backend="real", live_hardware=bool(port))
    return _ok(csi_flowing=False, backend=_BACKEND, note="no ESP32 in this environment")


def status() -> dict:
    """RuView bridge status."""
    return _ok(
        backend=_BACKEND, module="ruview_bridge",
        live_hardware=(_BACKEND == "real" and bool(_serial_port())),
    )


def info() -> dict:
    return status()
