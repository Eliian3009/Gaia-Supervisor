"""modules/network_control.py — Contrôle réseau réel pour Gaia-Opal."""
from __future__ import annotations

import subprocess
import tempfile
import os
from typing import Optional

from PyQt6.QtCore import QThread, pyqtSignal


def _trust_log(kind: str, target: str, *, allowed: bool = True, detail: str = "") -> None:
    try:
        from modules import trust_journal as tj
        tj.record(kind, str(target)[:200], allowed=allowed, detail=detail[:300])
    except Exception:
        pass


def run_cmd(cmd, timeout: int = 15) -> tuple[int, str, str]:
    """Exécute une commande et retourne (returncode, stdout, stderr).
    
    Args:
        cmd: Commande à exécuter (str ou liste d'args)
        timeout: Timeout en secondes
    """
    try:
        if isinstance(cmd, list):
            # Mode sans shell (sécurisé, pas d'injection)
            result = subprocess.run(
                cmd, shell=False, capture_output=True, text=True,
                encoding='utf-8', errors='replace', timeout=timeout
            )
        else:
            # Mode shell (déprécié, utiliser liste si possible)
            result = subprocess.run(
                cmd, shell=True, capture_output=True, text=True,
                encoding='utf-8', errors='replace', timeout=timeout
            )
        _trust_log(
            "shell" if not isinstance(cmd, list) else "exec",
            cmd if isinstance(cmd, str) else " ".join(str(x) for x in cmd[:8]),
            allowed=True,
            detail=f"rc={result.returncode}",
        )
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        _trust_log("exec", str(cmd)[:120], allowed=False, detail="Timeout")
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
    # Échapper les caractères spéciaux XML pour injection
    import xml.sax.saxutils as saxutils
    safe_ssid = saxutils.escape(ssid)
    safe_password = saxutils.escape(password) if password else ""
    
    if password == "":
        profile = f'''<?xml version="1.0"?>
<WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1">
    <name>{safe_ssid}</name>
    <SSIDConfig><SSID><name>{safe_ssid}</name></SSID></SSIDConfig>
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
    <name>{safe_ssid}</name>
    <SSIDConfig><SSID><name>{safe_ssid}</name></SSID></SSIDConfig>
    <connectionType>ESS</connectionType>
    <connectionMode>auto</connectionMode>
    <MSM><security><authEncryption>
        <authentication>WPA2PSK</authentication>
        <encryption>AES</encryption>
        <useOneX>false</useOneX>
    </authEncryption><sharedKey>
        <keyType>passPhrase</keyType>
        <protected>false</protected>
        <keyMaterial>{safe_password}</keyMaterial>
    </sharedKey></security></MSM>
</WLANProfile>'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.xml', delete=False) as f:
        f.write(profile)
        profile_path = f.name
    
    try:
        # Use list args instead of shell=True to prevent command injection
        code, out, err = run_cmd(['netsh', 'wlan', 'add', 'profile', f'filename={profile_path}'])
        if code != 0:
            return False, f"Erreur ajout profile: {err}"
        
        code, out, err = run_cmd(['netsh', 'wlan', 'connect', f'name={ssid}'])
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

# ══════════════════════════════════════════════════════════════════════════
# QTHREAD POUR SCAN RÉSEAU (asynchrone - ne fige pas l'UI)
# ══════════════════════════════════════════════════════════════════════════
class NetworkScanThread(QThread):
    """Thread pour exécuter les scans réseau sans bloquer l'interface."""
    scan_finished = pyqtSignal(str, object)  # device_type, results/payload
    scan_error = pyqtSignal(str, str)  # device_type, error_message

    def __init__(self, device_type: str, parent=None):
        super().__init__(parent)
        self.device_type = device_type

    def run(self):
        """Exécute le scan dans un thread séparé."""
        try:
            if self.device_type == "wifi":
                devices = wifi_scan()
                self.scan_finished.emit("wifi", devices)
            elif self.device_type == "bluetooth":
                devices = bluetooth_scan()
                self.scan_finished.emit("bluetooth", devices)
            elif self.device_type == "usb":
                devices = usb_scan()
                self.scan_finished.emit("usb", devices)
            else:
                self.scan_error.emit(self.device_type, "Type de scan inconnu")
        except Exception as e:
            self.scan_error.emit(self.device_type, str(e))
