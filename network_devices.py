"""network_devices.py — Peripheriques reseau (Wi-Fi, LAN, intrusions).

Wrappers minces autour des outils Windows reels (PowerShell netsh/arp).
100% offline. Chaque fonction retourne un dict norme Gaia {ok, ...}.

Responsabilite unique : enumeration + comparaison des appareils reseau.
Pas de UI, pas de persistance ici (SOLID-S).
"""
from __future__ import annotations

import subprocess
import re


def _ps(cmd: str) -> str:
    """Execute PowerShell et renvoie la sortie texte (erreur captee)."""
    try:
        r = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", cmd],
            capture_output=True, encoding="utf-8", errors="replace", timeout=30,
        )
        return (r.stdout or "") + (r.stderr or "")
    except Exception as e:  # pragma: no cover - environnement sans PS
        return f"__err__{e}"


def wifi_networks() -> dict:
    """Liste les reseaux Wi-Fi visibles (netsh wlan show networks)."""
    out = _ps("netsh wlan show networks mode=Bssid")
    if out.startswith("__err__"):
        return {"ok": False, "error": out[7:]}
    nets = []
    current = None
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("SSID") and ":" in line:
            ssid = line.split(":", 1)[1].strip()
            if ssid:
                current = {"ssid": ssid, "signal": None, "bssid": None}
                nets.append(current)
        elif current is not None and line.startswith("Signal"):
            m = re.search(r"(\d+)", line)
            current["signal"] = int(m.group(1)) if m else None
        elif current is not None and line.startswith("BSSID"):
            current["bssid"] = line.split(":", 1)[1].strip()
    return {"ok": True, "networks": nets}


def wifi_scan() -> dict:
    """Alias utilise par le ToolRegistry / fallback."""
    return wifi_networks()


def wifi_status() -> dict:
    """Etat de la connexion Wi-Fi courante."""
    out = _ps("netsh wlan show interfaces")
    if out.startswith("__err__"):
        return {"ok": False, "error": out[7:]}
    ssid = None
    state = "disconnected"
    for line in out.splitlines():
        if "SSID" in line and ":" in line and not line.strip().startswith("SSID "):
            ssid = line.split(":", 1)[1].strip() or None
        if "State" in line and ":" in line:
            state = line.split(":", 1)[1].strip()
    return {"ok": True, "connected": ssid is not None, "ssid": ssid, "state": state}


def connected_devices() -> dict:
    """Appareils reellement connectes au LAN (arp -a)."""
    out = _ps("arp -a")
    if out.startswith("__err__"):
        return {"ok": False, "error": out[7:]}
    devs = []
    for line in out.splitlines():
        m = re.search(r"(\d+\.\d+\.\d+\.\d+)\s+([0-9a-fA-F-]{17})", line)
        if m:
            devs.append({"ip": m.group(1), "mac": m.group(2)})
    return {"ok": True, "devices": devs}


def intrusions(whitelist: list[str] | None = None) -> dict:
    """Compare les appareils connectes a une whitelist (IP/MAC).

    Sans whitelist fournie, considere tout appareil comme connu (aucune
    alerte) — le filtrage reel se fait cote appelant.
    """
    res = connected_devices()
    if not res.get("ok"):
        return res
    wl = set(whitelist or [])
    unknowns = [d for d in res["devices"]
                if d.get("ip") not in wl and d.get("mac", "").lower() not in wl]
    return {"ok": True, "devices": res["devices"], "unknown": unknowns,
            "intrusion": bool(unknowns)}
