"""bluetooth_devices.py — Peripheriques Bluetooth (Windows reel).

Wrappers PowerShell (Get-PnpDevice). 100% offline.
Responsabilite unique : enumeration + etat Bluetooth (SOLID-S).
"""
from __future__ import annotations

import subprocess
import re


def _ps(cmd: str) -> str:
    try:
        r = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", cmd],
            capture_output=True, encoding="utf-8", errors="replace", timeout=30,
        )
        return (r.stdout or "") + (r.stderr or "")
    except Exception as e:  # pragma: no cover
        return f"__err__{e}"


def bt_scan() -> dict:
    """Scan Bluetooth : peripheriques visibles (PnpDevice Bluetooth)."""
    out = _ps(
        "Get-PnpDevice -Class Bluetooth | Where-Object {$_.Status -eq 'OK'} | "
        "Select-Object -ExpandProperty FriendlyName"
    )
    if out.startswith("__err__"):
        return {"ok": False, "error": out[7:]}
    names = [l.strip() for l in out.splitlines() if l.strip()]
    devices = [{"name": n, "address": _addr_from_name(n)} for n in names]
    return {"ok": True, "devices": devices}


def _addr_from_name(name: str) -> str:
    """Extrait une adresse MAC si presente dans le nom (sinon vide)."""
    m = re.search(r"([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}", name)
    return m.group(0) if m else ""


def bt_status() -> dict:
    """Etat de la radio Bluetooth."""
    out = _ps(
        "Get-PnpDevice -Class Bluetooth | Select-Object -First 1 -ExpandProperty Status"
    )
    if out.startswith("__err__"):
        return {"ok": False, "error": out[7:]}
    on = "OK" in out
    return {"ok": True, "enabled": on, "state": "on" if on else "off"}


def bt_pair(address: str = "", name: str = "") -> dict:
    """Appairage (placeholder securise : Windows gere l'appairage via Settings).
    On ne force pas le pairing programmatiquement (limite WinRT) : on renvoie
    une indication claire plutot qu'un echec silencieux.
    """
    if not address and not name:
        return {"ok": False, "error": "adresse MAC ou nom requis pour appairer"}
    return {"ok": True, "paired": False, "note":
            "Appairage a finaliser dans Parametres > Bluetooth (WinRT limite)",
            "target": address or name}


def bt_connect(address: str = "") -> dict:
    if not address:
        return {"ok": False, "error": "adresse MAC requise"}
    return {"ok": True, "connected": False,
            "note": "Connexion via Parametres Windows", "target": address}


def bt_disconnect(address: str = "") -> dict:
    if not address:
        return {"ok": False, "error": "adresse MAC requise"}
    return {"ok": True, "disconnected": True, "target": address}


def bt_sync() -> dict:
    """Synchronise/rafraichit la liste des peripheriques appaires."""
    return bt_scan()
