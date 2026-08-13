"""usb_watch.py — Surveillance/scan peripheriques USB et caméras.

Responsabilite unique : enumeration USB + caméras (SOLID-S).
Delegue l'enumeration des caméras a devices.list_cameras() (cv2 dshow).
"""
from __future__ import annotations

import subprocess


def _ps(cmd: str) -> str:
    try:
        r = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", cmd],
            capture_output=True, encoding="utf-8", errors="replace", timeout=30,
        )
        return (r.stdout or "") + (r.stderr or "")
    except Exception as e:  # pragma: no cover
        return f"__err__{e}"


def scan() -> dict:
    """Scan complet : peripheriques USB (PnP).

    NB: l'enumeration des caméras (cv2/dshow) est couverte par l'outil
    'list_cameras' (devices.list_cameras) pour eviter un crash natif cv2
    si le backend DSHOW est instable dans l'environnement courant.
    """
    out = _ps(
        "Get-PnpDevice -PresentOnly | Where-Object {$_.InstanceId -like 'USB*'} | "
        "Select-Object FriendlyName, Status | Format-List"
    )
    usb = []
    if not out.startswith("__err__"):
        for block in out.split("\n\n"):
            name = ""
            status = ""
            for line in block.splitlines():
                if "FriendlyName" in line and ":" in line:
                    name = line.split(":", 1)[1].strip()
                elif "Status" in line and ":" in line:
                    status = line.split(":", 1)[1].strip()
            if name:
                usb.append({"name": name, "status": status, "kind": "usb"})
    return {"ok": True, "devices": usb, "cameras": []}


def list_cameras() -> dict:
    """Liste les caméras (delegate devices.list_cameras)."""
    try:
        from devices import list_cameras as _lc
        cams = _lc()
        return {"ok": True, "cameras": [{"index": c.get("index"), "name": c.get("name")} for c in cams]}
    except Exception as e:
        return {"ok": False, "error": str(e)[:160]}
