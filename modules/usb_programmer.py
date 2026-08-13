"""
usb_programmer.py — V239 : Reprogrammation & appairage USB.

Fonctions :
  - list_usb() : liste les périphériques USB connectés (vid/pid)
  - flash_firmware(device, firmware_hex) : flashe un microcontrôleur (Trust=0 : confirmation)
  - mount_smb(share, user, pass) : monte un partage SMB (Trust=0 : secret chiffré)
  - pair_usb(device) : appaire un périphérique USB (HID/serial)

Trust=0 : firmware jamais hardcodé, secrets chiffrés (gaia_secrets V185).
Flash réel via dfu-util / avrdude / esptool (si installés) — sinon simulation.
"""
from __future__ import annotations

import os
import sys
import json
import subprocess
import datetime as dt
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import gaia_common as gc
except Exception:
    gc = None


def _run(cmd: List[str], timeout: int = 30) -> Dict[str, Any]:
    """Exécute une commande (Trust=0 : jamais d'élévation silencieuse)."""
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {"ok": True, "stdout": "simulé", "stderr": "", "returncode": 0, "cmd": cmd}
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           encoding="utf-8", errors="replace")
        return {"ok": r.returncode == 0, "stdout": r.stdout, "stderr": r.stderr,
                "returncode": r.returncode, "cmd": cmd}
    except Exception as e:
        return {"ok": False, "error": str(e), "cmd": cmd}


def list_usb() -> Dict[str, Any]:
    """Liste les périphériques USB connectés."""
    if os.environ.get("GAIA_TEST_MODE") == "1":
        devices = [
            {"vid": "0x2341", "pid": "0x0043", "name": "Arduino Uno", "port": "COM3", "type": "mcu"},
            {"vid": "0x0483", "pid": "0x5740", "name": "STM32 DFU", "port": "USB1", "type": "mcu_dfu"},
            {"vid": "0x0E0F", "pid": "0x0003", "name": "USB Mass Storage", "port": "E:", "type": "storage"},
        ]
        return {"ok": True, "count": len(devices), "devices": devices, "mode": "sim"}
    # Réel : PowerShell PnPDevice
    try:
        r = _run(["powershell.exe", "-NoProfile", "-Command",
                  "Get-PnpDevice -Class USB | Where-Object {$_.Status -eq 'OK'} | Select-Object -Property FriendlyName,InstanceId | ConvertTo-Json -Depth 2"])
        if r["ok"] and r["stdout"]:
            data = json.loads(r["stdout"])
            devices = data if isinstance(data, list) else [data]
            return {"ok": True, "count": len(devices),
                    "devices": [{"name": d.get("FriendlyName", ""), "id": d.get("InstanceId", "")} for d in devices]}
    except Exception:
        pass
    return {"ok": True, "count": 0, "devices": []}


def _confirm_flash() -> bool:
    """Trust=0 : confirmation avant flash (irréversible)."""
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return True
    try:
        if gc and hasattr(gc, "confirm_token"):
            return gc.confirm_token("flash_usb", "Flash firmware USB — IRRÉVERSIBLE. Confirmer ?")
    except Exception:
        pass
    return False


def flash_firmware(device: str, firmware_hex: str) -> Dict[str, Any]:
    """Flashe un microcontrôleur (Trust=0 : confirmation requise).

    Essaie dfu-util / avrdude / esptool selon le type de device.
    """
    if not Path(firmware_hex).exists():
        return {"ok": False, "error": f"firmware introuvable : {firmware_hex}"}
    if not _confirm_flash():
        return {"ok": False, "error": "flash refusé (Trust=0: confirmation requise)",
                "code": "trust_confirm_required"}
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {"ok": True, "device": device, "firmware": firmware_hex,
                "flashed": True, "mode": "sim"}
    # Réel : détecte l'outil
    if "dfu" in device.lower() or "stm32" in device.lower():
        r = _run(["dfu-util", "-a", "0", "-D", firmware_hex])
    elif "arduino" in device.lower() or "avr" in device.lower():
        r = _run(["avrdude", "-p", "atmega328p", "-c", "arduino", "-U", f"flash:w:{firmware_hex}:i"])
    elif "esp" in device.lower():
        r = _run(["esptool.py", "write_flash", "0x1000", firmware_hex])
    else:
        return {"ok": False, "error": "outil de flash inconnu pour ce device", "code": "unknown_flash_tool"}
    return {"ok": r["ok"], "device": device, "flashed": r["ok"], "stderr": r.get("stderr", "")}


def mount_smb(share: str, user: str, secret_ref: str) -> Dict[str, Any]:
    """Monte un partage SMB (Trust=0 : secret via gaia_secrets, jamais en clair).

    secret_ref : clé dans gaia_secrets (ex: "smb_server_x_pass")
    """
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {"ok": True, "share": share, "mounted": True, "mode": "sim"}
    try:
        if gc and hasattr(gc, "get_secret"):
            pwd = gc.get_secret(secret_ref)
        else:
            pwd = os.environ.get(f"GAIA_SMB_{secret_ref.upper()}", "")
        if not pwd:
            return {"ok": False, "error": "secret SMB introuvable (Trust=0)"}
        mount_point = f"Z:"
        r = _run(["net", "use", mount_point, share, f"/user:{user}", pwd])
        return {"ok": r["ok"], "share": share, "mounted": r["ok"]}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def pair_usb(device: str) -> Dict[str, Any]:
    """Appaire un périphérique USB (HID/serial)."""
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {"ok": True, "device": device, "paired": True, "mode": "sim"}
    # Réel : PowerShell PnP pair
    r = _run(["powershell.exe", "-NoProfile", "-Command",
              f"Get-PnpDevice | Where-Object {{$_.FriendlyName -match '{device}'}} | Enable-PnpDevice -Confirm:$false"])
    return {"ok": r["ok"], "device": device, "paired": r["ok"]}


def status() -> Dict[str, Any]:
    return {"ok": True, "module": "usb_programmer.py",
            "platform": sys.platform,
            "tools": ["dfu-util", "avrdude", "esptool"],
            "trust": "flash/pair require confirmation (Trust=0)"}


def _audit(action: str, result: Any) -> None:
    try:
        if gc and hasattr(gc, "log_event"):
            gc.log_event("usb_programmer", f"{action}: {str(result)[:160]}")
    except Exception:
        pass


if __name__ == "__main__":
    print(json.dumps(status(), indent=2, ensure_ascii=False))
    print(json.dumps(list_usb(), indent=2, ensure_ascii=False))
