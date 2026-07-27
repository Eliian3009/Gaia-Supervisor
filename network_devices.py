"""Detection des peripheriques reseau locaux (wifi + bluetooth) pour Gaia.
Offline, natif Windows (netsh / PowerShell) - aucune lib externe.
Defensif : en cas d'erreur, renvoie une liste vide plutot que de planter.
"""
import subprocess

def _run(cmd, timeout=8):
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
        return p.stdout or ""
    except Exception:
        return ""

def wifi_networks():
    """Liste les reseaux wifi visibles (SSID + signal)."""
    out = _run('netsh wlan show networks mode=bssid')
    nets = []
    cur = {}
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("SSID") and ":" in line and "1 :" not in line:
            if cur:
                nets.append(cur)
            cur = {"ssid": line.split(":", 1)[1].strip(), "signal": None}
        elif "Signal" in line and ":" in line and cur:
            try:
                cur["signal"] = int(line.split(":")[1].strip().replace("%", ""))
            except Exception:
                pass
    if cur:
        nets.append(cur)
    return nets

def bluetooth_devices():
    """Liste les peripheriques Bluetooth presents (noms)."""
    out = _run('powershell -NoProfile -Command "Get-PnpDevice -Class Bluetooth -PresentOnly | Select-Object -ExpandProperty FriendlyName"')
    devs = [d.strip() for d in out.splitlines() if d.strip()]
    # dedupe
    seen, uniq = set(), []
    for d in devs:
        if d not in seen:
            seen.add(d); uniq.append(d)
    return uniq

def scan():
    return {"wifi": wifi_networks(), "bluetooth": bluetooth_devices()}
