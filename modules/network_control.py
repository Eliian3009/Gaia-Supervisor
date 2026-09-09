"""modules/network_control.py — Contrôle réseau réel pour Gaia-Opal."""
from __future__ import annotations

import subprocess
import tempfile
import os
from typing import Optional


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


# ═══════════════════════════════════════════════════════════════════════════
# WiFi
# ═══════════════════════════════════════════════════════════════════════════

def wifi_scan() -> list[dict]:
    """Scanne les réseaux WiFi disponibles."""
    code, out, err = run_cmd("netsh wlan show networks mode=bssid", timeout=10)
    
    if code != 0 or "SSID" not in out:
        return []
    
    networks = []
    current = {}
    for line in out.split('\n'):
        line = line.strip()
        if line.startswith("SSID"):
            if current:
                networks.append(current)
            current = {"ssid": line.split(":", 1)[1].strip() if ":" in line else ""}
        elif "BSSID" in line and ":" in line:
            current["bssid"] = line.split(":", 1)[1].strip()
        elif "Signal" in line and ":" in line:
            current["signal"] = line.split(":", 1)[1].strip()
        elif "Authentication" in line and ":" in line:
            current["auth"] = line.split(":", 1)[1].strip()
        elif "Channel" in line and ":" in line:
            current["channel"] = line.split(":", 1)[1].strip()
    if current:
        networks.append(current)
    return networks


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
    """Scanne les appareils Bluetooth."""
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
    script = """
Get-PnpDevice -Class Bluetooth | Where-Object {$_.Name -like '*radio*' -or $_.Name -like '*adapter*'} | Select-Object Name, Status | Format-List
"""
    code, out, err = run_ps(script)
    if code != 0:
        return {"enabled": False, "error": err}
    
    for line in out.split('\n'):
        if "Status" in line and ":" in line:
            status = line.split(":", 1)[1].strip().lower()
            return {"enabled": status == "ok", "status": status}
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

def usb_scan() -> list[dict]:
    """Liste les périphériques USB."""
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
