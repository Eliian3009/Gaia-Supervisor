"""modules/network_control.py — Contrôle réseau réel pour Gaia-Opal."""
from __future__ import annotations

import subprocess
import tempfile
import os
from typing import Optional
from xml.sax.saxutils import escape as xml_escape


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


def run_argv(args: list[str], timeout: int = 15) -> tuple[int, str, str]:
    """Exécute une commande en argv (pas de shell=True)."""
    try:
        result = subprocess.run(
            list(args),
            shell=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "Timeout"
    except Exception as e:
        return -1, "", str(e)


def validate_wifi_ssid(ssid: str) -> Optional[str]:
    """SSID 802.11 : 1–32 octets, sans NUL ni retour à la ligne."""
    if not isinstance(ssid, str):
        return None
    name = ssid.strip()
    if not name or "\x00" in name or "\n" in name or "\r" in name:
        return None
    if len(name.encode("utf-8")) > 32:
        return None
    return name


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

def parse_wifi_networks(out: str) -> list[dict]:
    """Parse `netsh wlan show networks mode=bssid`."""
    networks: list[dict] = []
    current: dict = {}
    for line in (out or "").split("\n"):
        line = line.strip()
        if line.startswith("SSID") and "BSSID" not in line:
            if current:
                networks.append(current)
            current = {"ssid": line.split(":", 1)[1].strip() if ":" in line else ""}
        elif current and "BSSID" in line and ":" in line:
            current["bssid"] = line.split(":", 1)[1].strip()
        elif current and line.startswith("Signal") and ":" in line:
            current["signal"] = line.split(":", 1)[1].strip()
        elif current and ("Authentication" in line or line.startswith("Authentification")) and ":" in line:
            current["auth"] = line.split(":", 1)[1].strip()
        elif current and ("Channel" in line or line.startswith("Canal")) and ":" in line:
            current["channel"] = line.split(":", 1)[1].strip()
    if current:
        networks.append(current)
    return [n for n in networks if n.get("ssid")]


def parse_wifi_profiles(out: str) -> list[dict]:
    """Parse `netsh wlan show profiles` (FR/EN)."""
    profiles: list[dict] = []
    seen: set[str] = set()
    for line in (out or "").split("\n"):
        line = line.strip()
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        key_l = key.strip().lower()
        ssid = value.strip()
        if not ssid or ssid.lower() in ("none", "<none>", "aucun"):
            continue
        if "profile" not in key_l and "profil" not in key_l:
            continue
        if ssid in seen:
            continue
        seen.add(ssid)
        profiles.append({
            "ssid": ssid,
            "signal": "",
            "auth": "profil",
            "channel": "",
            "bssid": "",
            "source": "profile",
        })
    return profiles


def _wifi_empty_reason(out: str, err: str) -> str:
    blob = f"{out or ''}\n{err or ''}".lower()
    markers = (
        "access denied", "accès refusé", "acces refuse",
        "location", "localisation",
        "administrator", "administrateur",
        "interface is powered down",
    )
    if any(m in blob for m in markers):
        return "location_blocked"
    return "empty"


def wifi_profiles() -> list[dict]:
    """Profils WiFi enregistrés (fallback si le scan live est bloqué)."""
    code, out, _err = run_cmd("netsh wlan show profiles", timeout=10)
    if code != 0:
        return []
    return parse_wifi_profiles(out)


def wifi_scan() -> list[dict]:
    """Scan live, sinon profils enregistrés, sinon marqueur `_empty_reason`."""
    code, out, err = run_cmd("netsh wlan show networks mode=bssid", timeout=10)
    live = parse_wifi_networks(out) if code == 0 else []
    if live:
        return live
    profiles = wifi_profiles()
    if profiles:
        return profiles
    return [{"_empty_reason": _wifi_empty_reason(out, err)}]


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
    """Se connecte à un réseau WiFi (SSID validé, netsh en argv)."""
    name = validate_wifi_ssid(ssid)
    if not name:
        return False, "SSID invalide"
    pwd = (password or "").replace("\x00", "")
    xml_name = xml_escape(name)
    xml_pwd = xml_escape(pwd)
    if pwd == "":
        profile = f'''<?xml version="1.0"?>
<WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1">
    <name>{xml_name}</name>
    <SSIDConfig><SSID><name>{xml_name}</name></SSID></SSIDConfig>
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
    <name>{xml_name}</name>
    <SSIDConfig><SSID><name>{xml_name}</name></SSID></SSIDConfig>
    <connectionType>ESS</connectionType>
    <connectionMode>auto</connectionMode>
    <MSM><security><authEncryption>
        <authentication>WPA2PSK</authentication>
        <encryption>AES</encryption>
        <useOneX>false</useOneX>
    </authEncryption><sharedKey>
        <keyType>passPhrase</keyType>
        <protected>false</protected>
        <keyMaterial>{xml_pwd}</keyMaterial>
    </sharedKey></security></MSM>
</WLANProfile>'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.xml', delete=False) as f:
        f.write(profile)
        profile_path = f.name
    
    try:
        code, out, err = run_argv(["netsh", "wlan", "add", "profile", f"filename={profile_path}"])
        if code != 0:
            return False, f"Erreur ajout profile: {err}"
        
        code, out, err = run_argv(["netsh", "wlan", "connect", f"name={name}"])
        if code != 0:
            return False, f"Erreur connexion: {err}"
        
        return True, f"Connexion à {name} en cours..."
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
