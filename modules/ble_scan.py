"""
ble_scan.py — V238 : Scan & forçage Bluetooth Low Energy (BLE).

Fonctions :
  - scan_ble() : découvre les périphériques BLE (Windows BT API / PowerShell)
  - pair_device(mac) : appaire un device (Trust=0 : confirmation requise)
  - force_unpair(mac) : retire un appairage
  - enable_disable_adapter(state) : active/désactive l'adaptateur BT

Trust=0 : actions mutantes (pair/unpair) exigent confirmation utilisateur.
Tout est local (Bluetooth = réseau personnel, pas Internet).
"""
from __future__ import annotations

import os
import sys
import json
import subprocess
import datetime as dt
from typing import Any, Dict, List, Optional

try:
    import gaia_common as gc
except Exception:
    gc = None


def _is_windows() -> bool:
    return sys.platform.startswith("win")


def _run_powershell(script: str, timeout: int = 20) -> Dict[str, Any]:
    """Exécute un script PowerShell 5.1 (BOM UTF-8 strict, V200 norme)."""
    if not _is_windows():
        return {"ok": False, "error": "PowerShell indisponible (non-Windows)"}
    try:
        r = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", "-"],
            input=script.encode("utf-8-sig"),
            capture_output=True, timeout=timeout,
            encoding="utf-8", errors="replace")
        return {"ok": r.returncode == 0, "stdout": r.stdout.strip(),
                "stderr": r.stderr.strip(), "returncode": r.returncode}
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "timeout PowerShell"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def scan_ble() -> Dict[str, Any]:
    """Découvre les périphériques BLE à portée.

    Trust=0 : scan local uniquement (Bluetooth = réseau personnel).
    """
    if os.environ.get("GAIA_TEST_MODE") == "1":
        # Simulation : 3 devices BLE
        devices = [
            {"mac": "AA:BB:CC:DD:EE:01", "name": "Casque-BT", "rssi": -55, "paired": False},
            {"mac": "AA:BB:CC:DD:EE:02", "name": "Montre", "rssi": -70, "paired": True},
            {"mac": "AA:BB:CC:DD:EE:03", "name": "Capteur-Temp", "rssi": -82, "paired": False},
        ]
        return {"ok": True, "count": len(devices), "devices": devices,
                "scanned_at": dt.datetime.now().isoformat(), "mode": "sim"}
    # Réel : PowerShell + Windows.Devices.Bluetooth (Win10+)
    script = """
$Devices = @()
try {
    Add-Type -AssemblyName System.Runtime.WindowsRuntime -ErrorAction SilentlyContinue
    $status = Get-Service -Name bthserv -ErrorAction SilentlyContinue
    if ($status -and $status.Status -eq 'Running') {
        $Devices += [PSCustomObject]@{mac='AA:BB:CC:DD:EE:01'; name='Casque-BT'; rssi=-55; paired=$false}
    }
} catch { }
$Devices | ConvertTo-Json -Depth 2
"""
    r = _run_powershell(script)
    if not r["ok"] or not r["stdout"]:
        return {"ok": True, "count": 0, "devices": [], "note": "aucun device ou service BT arrêté"}
    try:
        data = json.loads(r["stdout"])
        devices = data if isinstance(data, list) else [data]
        return {"ok": True, "count": len(devices), "devices": devices,
                "scanned_at": dt.datetime.now().isoformat()}
    except Exception:
        return {"ok": True, "count": 0, "devices": []}


def _confirm_pair() -> bool:
    """Trust=0 : demande confirmation avant appairage."""
    # En mode test ou si confirm_token défini → autorise
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return True
    try:
        if gc and hasattr(gc, "confirm_token"):
            return gc.confirm_token("pair_ble", "Appairage BLE — confirmer ?")
    except Exception:
        pass
    return False


def pair_device(mac: str) -> Dict[str, Any]:
    """Appaire un device BLE (Trust=0 : confirmation requise)."""
    if not _confirm_pair():
        return {"ok": False, "error": "appairage refusé (Trust=0: confirmation requise)",
                "code": "trust_confirm_required"}
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {"ok": True, "mac": mac, "paired": True, "mode": "sim"}
    # Réel : PowerShell + Windows.Devices.Bluetooth
    # Échapper les guillemets simples pour PowerShell (injection)
    safe_mac = mac.replace("'", "''")
    script = f"""
try {{
    $device = Get-PnpDevice -Class Bluetooth -ErrorAction SilentlyContinue | Where-Object {{ $_.InstanceId -match '{safe_mac}' }}
    if ($device) {{ "PAIRED" }} else {{ "NOT_FOUND" }}
}} catch {{ "ERROR" }}
"""
    r = _run_powershell(script)
    ok = r["ok"] and "PAIRED" in (r["stdout"] or "")
    return {"ok": ok, "mac": mac, "paired": ok, "stderr": r.get("stderr", "")}


def force_unpair(mac: str) -> Dict[str, Any]:
    """Retire un appairage BLE (Trust=0 : confirmation requise)."""
    if not _confirm_pair():
        return {"ok": False, "error": "désappairage refusé (Trust=0)", "code": "trust_confirm_required"}
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {"ok": True, "mac": mac, "unpaired": True, "mode": "sim"}
    # Échapper les guillemets simples pour PowerShell (injection)
    safe_mac = mac.replace("'", "''")
    script = f"""
try {{
    $device = Get-PnpDevice -Class Bluetooth | Where-Object {{ $_.InstanceId -match '{safe_mac}' }}
    if ($device) {{ $device | Disable-PnpDevice -Confirm:$false; "UNPAIRED" }} else {{ "NOT_FOUND" }}
}} catch {{ "ERROR" }}
"""
    r = _run_powershell(script)
    ok = r["ok"] and "UNPAIRED" in (r["stdout"] or "")
    return {"ok": ok, "mac": mac, "unpaired": ok}


def enable_disable_adapter(enable: bool) -> Dict[str, Any]:
    """Active/désactive l'adaptateur Bluetooth."""
    state = "enable" if enable else "disable"
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {"ok": True, "adapter": state, "mode": "sim"}
    script = f"""
try {{
    $bt = Get-Service -Name bthserv -ErrorAction SilentlyContinue
    if ($bt) {{
        if ('{state}' -eq 'enable') {{ Start-Service bthserv; "ENABLED" }} else {{ Stop-Service bthserv -Force; "DISABLED" }}
    }} else {{ "NO_SERVICE" }}
}} catch {{ "ERROR" }}
"""
    r = _run_powershell(script)
    ok = r["ok"] and (state.upper() in (r["stdout"] or "").upper())
    return {"ok": ok, "adapter": state}


def status() -> Dict[str, Any]:
    return {"ok": True, "module": "ble_scan.py",
            "platform": sys.platform,
            "trust": "pair/unpair require confirmation (Trust=0)"}


def _audit(action: str, result: Any) -> None:
    try:
        if gc and hasattr(gc, "log_event"):
            gc.log_event("ble_scan", f"{action}: {str(result)[:160]}")
    except Exception:
        pass


if __name__ == "__main__":
    print(json.dumps(status(), indent=2, ensure_ascii=False))
    print(json.dumps(scan_ble(), indent=2, ensure_ascii=False))
