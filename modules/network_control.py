"""modules/network_control.py — Contrôle réseau réel pour Gaia-Opal.

Ordre : bridge Rust ``gaia_network`` (FFI) si la bibliothèque est chargeable,
puis fallback OS (netsh / PowerShell sur Windows, nmcli / iw / lsusb sur Linux).
Les scans exposent des libellés FR (authentification, canal, réseaux).
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from typing import Any, Optional


def run_cmd(cmd: str, timeout: int = 15) -> tuple[int, str, str]:
    """Exécute une commande et retourne (returncode, stdout, stderr)."""
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True,
            encoding='utf-8', errors='replace', timeout=timeout
        )
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "Timeout"
    except Exception as e:
        return -1, "", str(e)


def run_ps(script: str, timeout: int = 15) -> tuple[int, str, str]:
    """Exécute un script PowerShell via fichier temporaire."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.ps1', delete=False) as f:
        f.write(script)
        script_path = f.name
    
    try:
        return run_cmd(f'powershell -NoProfile -ExecutionPolicy Bypass -File "{script_path}"', timeout)
    finally:
        os.unlink(script_path)


def _ffi_wifi_scan() -> dict[str, Any] | None:
    """Appelle le FFI Rust. None si bibliothèque absente ou test mode."""
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return None
    try:
        from modules.gaia_ffi import is_rust_available, wifi_scan as ffi_scan

        if not is_rust_available():
            return None
        result = ffi_scan()
        if isinstance(result, dict) and result.get("ok"):
            return result
    except Exception:
        return None
    return None


def _ffi_bt_scan() -> dict[str, Any] | None:
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return None
    try:
        from modules.gaia_ffi import is_rust_available, bt_scan as ffi_scan

        if not is_rust_available():
            return None
        result = ffi_scan()
        if isinstance(result, dict) and result.get("ok"):
            return result
    except Exception:
        return None
    return None


def _ffi_usb_scan() -> dict[str, Any] | None:
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return None
    try:
        from modules.gaia_ffi import is_rust_available, usb_scan as ffi_scan

        if not is_rust_available():
            return None
        result = ffi_scan()
        if isinstance(result, dict) and result.get("ok"):
            return result
    except Exception:
        return None
    return None


def bridge_info() -> dict[str, Any]:
    """État du bridge Rust + fallback OS (contrat {ok: True})."""
    lib_name = "libgaia_network.so"
    if sys.platform == "win32":
        lib_name = "gaia_network.dll"
    elif sys.platform == "darwin":
        lib_name = "libgaia_network.dylib"
    ffi_available = False
    dll_path = None
    try:
        from modules.gaia_ffi import dll_info, native_lib_name

        info = dll_info()
        ffi_available = bool(info.get("rust_available"))
        dll_path = info.get("dll_path")
        lib_name = info.get("lib_name") or native_lib_name()
    except Exception:
        pass
    fallback = "netsh/PowerShell" if sys.platform == "win32" else "nmcli/iw/lsusb"
    return {
        "ok": True,
        "ffi_available": ffi_available,
        "dll_path": dll_path,
        "lib_name": lib_name,
        "fallback": fallback,
        "platform": sys.platform,
    }


def normalize_wifi_fr(raw: dict, backend: str = "") -> dict:
    """Normalise un réseau Wi-Fi avec libellés FR + clés historiques."""
    auth = raw.get("auth") or raw.get("authentification") or raw.get("security") or ""
    channel = raw.get("channel") if raw.get("channel") is not None else raw.get("canal")
    signal = raw.get("signal")
    return {
        "ssid": raw.get("ssid") or raw.get("nom") or "",
        "bssid": raw.get("bssid") or "",
        "signal": signal,
        "auth": auth,
        "authentification": auth,
        "channel": channel,
        "canal": channel,
        "backend": backend or raw.get("backend") or "",
    }


def parse_netsh_networks(out: str) -> list[dict]:
    """Parse `netsh wlan show networks` (FR et EN)."""
    networks: list[dict] = []
    current: dict = {}
    for line in out.split("\n"):
        line = line.strip()
        if not line:
            continue
        low = line.lower()
        if low.startswith("ssid") and "bssid" not in low:
            if current:
                networks.append(current)
            ssid = line.split(":", 1)[1].strip() if ":" in line else ""
            current = {"ssid": ssid}
        elif "bssid" in low and ":" in line:
            current["bssid"] = line.split(":", 1)[1].strip()
        elif low.startswith("signal") and ":" in line:
            current["signal"] = line.split(":", 1)[1].strip()
        elif (low.startswith("authentification") or low.startswith("authentication")) and ":" in line:
            current["auth"] = line.split(":", 1)[1].strip()
        elif (low.startswith("canal") or low.startswith("channel")) and ":" in line:
            current["channel"] = line.split(":", 1)[1].strip()
    if current:
        networks.append(current)
    return networks


def _wifi_scan_os() -> list[dict]:
    """Fallback OS : netsh (Windows) ou nmcli/iw (Linux)."""
    if sys.platform == "win32":
        code, out, _err = run_cmd("netsh wlan show networks mode=bssid", timeout=10)
        if code != 0 or "SSID" not in out:
            return []
        return parse_netsh_networks(out)
    if shutil.which("nmcli"):
        code, out, _err = run_cmd(
            "nmcli -t -f SSID,SIGNAL,SECURITY,BSSID,CHAN dev wifi list", timeout=12
        )
        if code == 0 and out.strip():
            nets = []
            for line in out.splitlines():
                parts = line.split(":", 4)
                if len(parts) < 2 or not parts[0].strip():
                    continue
                nets.append({
                    "ssid": parts[0].strip(),
                    "signal": parts[1].strip() if len(parts) > 1 else "",
                    "auth": parts[2].strip() if len(parts) > 2 else "",
                    "bssid": parts[3].strip() if len(parts) > 3 else "",
                    "channel": parts[4].strip() if len(parts) > 4 else "",
                })
            return nets
    if shutil.which("iw"):
        code, out, _err = run_cmd("iw dev", timeout=6)
        iface = ""
        for line in out.splitlines():
            if "Interface" in line:
                iface = line.split()[-1]
                break
        if iface:
            code, out, _err = run_cmd(f"iw dev {iface} scan", timeout=15)
            if code == 0:
                return _parse_iw_scan(out)
    return []


def _parse_iw_scan(out: str) -> list[dict]:
    nets: list[dict] = []
    current: dict = {}
    for line in out.splitlines():
        s = line.strip()
        if s.startswith("BSS ") and current:
            nets.append(current)
            current = {}
        if s.startswith("SSID:"):
            current["ssid"] = s.split(":", 1)[1].strip()
        elif "signal:" in s:
            current["signal"] = s.split("signal:", 1)[1].strip()
        elif s.startswith("freq:"):
            current["channel"] = s.split(":", 1)[1].strip()
        elif "WPA" in s or "RSN" in s:
            current["auth"] = "WPA"
    if current:
        nets.append(current)
    return nets


def wifi_scan_live() -> dict[str, Any]:
    """Scan live avec backend et libellés FR. Contrat {ok, reseaux, backend}."""
    ffi = _ffi_wifi_scan()
    if ffi is not None:
        raw = ffi.get("networks") or ffi.get("reseaux") or []
        reseaux = [normalize_wifi_fr(n, backend="rust") for n in raw if isinstance(n, dict)]
        return {
            "ok": True,
            "backend": "rust",
            "source": "ffi",
            "reseaux": reseaux,
            "count": len(reseaux),
            "warning": ffi.get("warning"),
        }
    os_nets = _wifi_scan_os()
    if sys.platform == "win32":
        backend = "netsh"
    elif shutil.which("nmcli"):
        backend = "nmcli"
    elif shutil.which("iw"):
        backend = "iw"
    else:
        backend = "os"
    reseaux = [normalize_wifi_fr(n, backend=backend) for n in os_nets]
    return {
        "ok": True,
        "backend": backend,
        "source": "os",
        "reseaux": reseaux,
        "count": len(reseaux),
    }


# ═══════════════════════════════════════════════════════════════════════════
# WiFi
# ═══════════════════════════════════════════════════════════════════════════

def wifi_scan() -> list[dict]:
    """Scanne les réseaux WiFi disponibles (FFI puis fallback OS)."""
    report = wifi_scan_live()
    return list(report.get("reseaux") or [])


def wifi_status() -> dict:
    """Récupère l'état de la connexion WiFi."""
    code, out, err = run_cmd("netsh wlan show interfaces")
    if code != 0:
        return {"connected": False, "error": err}
    
    info = {"connected": False}
    for line in out.split('\n'):
        line = line.strip()
        if "State" in line and ":" in line:
            state = line.split(":", 1)[1].strip().lower()
            info["connected"] = state == "connected"
            info["state"] = state
        elif "SSID" in line and ":" in line and "BSSID" not in line:
            info["ssid"] = line.split(":", 1)[1].strip()
        elif "Signal" in line and ":" in line:
            info["signal"] = line.split(":", 1)[1].strip()
        elif "Channel" in line and ":" in line:
            info["channel"] = line.split(":", 1)[1].strip()
    return info


def wifi_enable() -> tuple[bool, str]:
    """Active le WiFi."""
    script = "Enable-NetAdapter -Name '*Wi-Fi*' -Confirm:$false"
    code, out, err = run_ps(script)
    if code != 0:
        return False, f"Erreur: {err}"
    return True, "WiFi activé"


def wifi_disable() -> tuple[bool, str]:
    """Désactive le WiFi."""
    script = "Disable-NetAdapter -Name '*Wi-Fi*' -Confirm:$false"
    code, out, err = run_ps(script)
    if code != 0:
        return False, f"Erreur: {err}"
    return True, "WiFi désactivé"


def wifi_connect(ssid: str, password: str = "") -> tuple[bool, str]:
    """Se connecte à un réseau WiFi."""
    if password == "":
        profile = f'''<?xml version="1.0"?>
<WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1">
    <name>{ssid}</name>
    <SSIDConfig><SSID><name>{ssid}</name></SSID></SSIDConfig>
    <connectionType>ESS</connectionType>
    <connectionMode>auto</connectionMode>
    <MSM><security><authEncryption>
        <authentication>open</authentication>
        <encryption>none</encryption>
        <useOneX>false</useOneX>
    </authEncryption></security></MSM>
</WLANProfile>'''
    else:
        profile = f'''<?xml version="1.0"?>
<WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1">
    <name>{ssid}</name>
    <SSIDConfig><SSID><name>{ssid}</name></SSID></SSIDConfig>
    <connectionType>ESS</connectionType>
    <connectionMode>auto</connectionMode>
    <MSM><security><authEncryption>
        <authentication>WPA2PSK</authentication>
        <encryption>AES</encryption>
        <useOneX>false</useOneX>
    </authEncryption><sharedKey>
        <keyType>passPhrase</keyType>
        <protected>false</protected>
        <keyMaterial>{password}</keyMaterial>
    </sharedKey></security></MSM>
</WLANProfile>'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.xml', delete=False) as f:
        f.write(profile)
        profile_path = f.name
    
    try:
        code, out, err = run_cmd(f'netsh wlan add profile filename="{profile_path}"')
        if code != 0:
            return False, f"Erreur ajout profile: {err}"
        
        code, out, err = run_cmd(f'netsh wlan connect name="{ssid}"')
        if code != 0:
            return False, f"Erreur connexion: {err}"
        
        return True, f"Connexion à {ssid} en cours..."
    finally:
        os.unlink(profile_path)


def wifi_disconnect() -> tuple[bool, str]:
    """Déconnecte le WiFi."""
    code, out, err = run_cmd("netsh wlan disconnect")
    if code != 0:
        return False, f"Erreur: {err}"
    return True, "Déconnecté"


# ═══════════════════════════════════════════════════════════════════════════
# Bluetooth
# ═══════════════════════════════════════════════════════════════════════════

def bluetooth_scan() -> list[dict]:
    """Scanne les appareils Bluetooth (FFI puis fallback OS)."""
    ffi = _ffi_bt_scan()
    if ffi is not None:
        devices = ffi.get("devices") or ffi.get("result") or []
        if isinstance(devices, dict):
            devices = devices.get("devices") or []
        if isinstance(devices, list):
            out = []
            for d in devices:
                if not isinstance(d, dict):
                    continue
                out.append({
                    "name": d.get("name") or d.get("nom") or "",
                    "status": d.get("status") or d.get("etat") or "",
                    "id": d.get("id") or d.get("addr") or d.get("address") or "",
                    "backend": "rust",
                })
            return out
    if sys.platform != "win32":
        return _bluetooth_scan_linux()
    script = """
Get-PnpDevice -Class Bluetooth | Select-Object Name, Status, InstanceId | Format-List
"""
    code, out, err = run_ps(script)
    if code != 0:
        return []
    
    devices = []
    current = {}
    for line in out.split('\n'):
        line = line.strip()
        if line.startswith("Name") and ":" in line:
            if current:
                devices.append(current)
            current = {"name": line.split(":", 1)[1].strip()}
        elif line.startswith("Status") and ":" in line:
            current["status"] = line.split(":", 1)[1].strip()
        elif line.startswith("InstanceId") and ":" in line:
            current["id"] = line.split(":", 1)[1].strip()
    if current:
        devices.append(current)
    return devices


def bluetooth_status() -> dict:
    """État du Bluetooth."""
    # Vérifier si le Bluetooth est activé en cherchant des appareils OK
    script = """
$devices = Get-PnpDevice -Class Bluetooth | Where-Object {$_.Status -eq 'OK'}
if ($devices) { Write-Host "ENABLED" } else { Write-Host "DISABLED" }
"""
    code, out, err = run_ps(script)
    if code == 0 and "ENABLED" in out:
        return {"enabled": True, "status": "ok"}
    return {"enabled": False, "status": "unknown"}


def bluetooth_enable() -> tuple[bool, str]:
    """Active le Bluetooth."""
    script = """
$dev = Get-PnpDevice -Class Bluetooth -Status Error
if ($dev) { Enable-PnpDevice -InstanceId $dev.InstanceId -Confirm:$false }
"""
    code, out, err = run_ps(script)
    if code != 0:
        return False, f"Erreur: {err}"
    return True, "Bluetooth activé"


def bluetooth_disable() -> tuple[bool, str]:
    """Désactive le Bluetooth."""
    script = """
$dev = Get-PnpDevice -Class Bluetooth | Where-Object {$_.Status -eq 'OK'}
if ($dev) { Disable-PnpDevice -InstanceId $dev.InstanceId -Confirm:$false }
"""
    code, out, err = run_ps(script)
    if code != 0:
        return False, f"Erreur: {err}"
    return True, "Bluetooth désactivé"


# ═══════════════════════════════════════════════════════════════════════════
# USB
# ═══════════════════════════════════════════════════════════════════════════

def _bluetooth_scan_linux() -> list[dict]:
    """Lecture bluetoothctl / sysfs — pas d'appairage automatique."""
    devices: list[dict] = []
    if shutil.which("bluetoothctl"):
        code, out, _err = run_cmd("bluetoothctl devices", timeout=8)
        if code == 0:
            for line in out.splitlines():
                parts = line.split(None, 2)
                if len(parts) >= 3 and parts[0] == "Device":
                    devices.append({
                        "name": parts[2],
                        "id": parts[1],
                        "status": "visible",
                        "backend": "bluetoothctl",
                    })
    return devices


def _usb_scan_linux() -> list[dict]:
    """Lecture lsusb / sysfs — éjection non automatique."""
    devices: list[dict] = []
    if shutil.which("lsusb"):
        code, out, _err = run_cmd("lsusb", timeout=8)
        if code == 0:
            for line in out.splitlines():
                line = line.strip()
                if not line:
                    continue
                devices.append({
                    "name": line,
                    "status": "ok",
                    "id": line.split()[5] if len(line.split()) > 5 else line,
                    "backend": "lsusb",
                })
    return devices


def usb_scan() -> list[dict]:
    """Liste les périphériques USB (FFI puis fallback OS)."""
    ffi = _ffi_usb_scan()
    if ffi is not None:
        devices = ffi.get("devices") or ffi.get("result") or []
        if isinstance(devices, dict):
            devices = devices.get("devices") or []
        if isinstance(devices, list) and devices:
            out = []
            for d in devices:
                if not isinstance(d, dict):
                    continue
                out.append({
                    "name": d.get("name") or d.get("nom") or "",
                    "status": d.get("status") or d.get("etat") or "ok",
                    "id": d.get("id") or d.get("instance_id") or "",
                    "backend": "rust",
                })
            return out
    if sys.platform != "win32":
        return _usb_scan_linux()
    script = """
Get-PnpDevice -Class USB | Where-Object {$_.Status -eq 'OK'} | Select-Object Name, Status, InstanceId | Format-List
"""
    code, out, err = run_ps(script)
    if code != 0:
        return []
    
    devices = []
    current = {}
    for line in out.split('\n'):
        line = line.strip()
        if line.startswith("Name") and ":" in line:
            if current:
                devices.append(current)
            current = {"name": line.split(":", 1)[1].strip()}
        elif line.startswith("Status") and ":" in line:
            current["status"] = line.split(":", 1)[1].strip()
        elif line.startswith("InstanceId") and ":" in line:
            current["id"] = line.split(":", 1)[1].strip()
    if current:
        devices.append(current)
    return devices


def usb_status() -> dict:
    """État USB."""
    script = """
Get-PnpDevice -Class USB | Measure-Object | Select-Object Count | Format-List
"""
    code, out, err = run_ps(script)
    if code != 0:
        return {"error": err}
    
    for line in out.split('\n'):
        if "Count" in line and ":" in line:
            count = line.split(":", 1)[1].strip()
            return {"count": int(count) if count.isdigit() else 0}
    return {"count": 0}


def usb_eject(instance_id: str) -> tuple[bool, str]:
    """Éjecte un périphérique USB."""
    script = f"""
Disable-PnpDevice -InstanceId '{instance_id}' -Confirm:$false
"""
    code, out, err = run_ps(script)
    if code != 0:
        return False, f"Erreur: {err}"
    return True, "Périphérique désactivé"
