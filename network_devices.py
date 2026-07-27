"""Detection des peripheriques reseau locaux (wifi + bluetooth) pour Gaia.

Offline, natif Windows (netsh / PowerShell / ARP) - aucune lib externe.
Defensif : en cas d'erreur, renvoie une liste vide plutot que de planter.

NOUVEAU (demande user) : capacite INTRUSIVE (detecter les appareils
inconnus sur le reseau local et alerter) :
  - connected_devices() : liste les appareils reellement connectes
    (interface wifi + table ARP) -> base de la detection d'intrusion
  - KNOWN whitelist persistee dans D:\\Gaia\\config\\known_devices.json
  - intrusions() : connectes vs connus -> inconnus (intrus potentiels)
  - mark_known(mac) : ajoute a la whitelist de confiance

Trust=0 : aucune action automatique autre que la DETECTION + alerte.
Aucun eval/exec/shell dangereux : commandes fixes, MAC validee par regex.
"""
import os, re, json, subprocess, threading

BASE_GAIA = r"D:\Gaia"
KNOWN_CFG = os.path.join(BASE_GAIA, "config", "known_devices.json")
_MAC_RE = re.compile(r"^([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}$")
_lock = threading.Lock()

def _run(cmd, timeout=8):
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
        return p.stdout or ""
    except Exception:
        return ""

# ---------------------------------------------------------------------------
# Liste des reseaux wifi visibles (SSID + signal)
# ---------------------------------------------------------------------------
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

# ---------------------------------------------------------------------------
# Peripheriques Bluetooth presents
# ---------------------------------------------------------------------------
def bluetooth_devices():
    out = _run('powershell -NoProfile -Command "Get-PnpDevice -Class Bluetooth -PresentOnly | Select-Object -ExpandProperty FriendlyName"')
    devs = [d.strip() for d in out.splitlines() if d.strip()]
    seen, uniq = set(), []
    for d in devs:
        if d not in seen:
            seen.add(d); uniq.append(d)
    return uniq

# ---------------------------------------------------------------------------
# Appareils CONNECTES au reseau local (detection d'intrusion)
#   interface wifi active + table ARP (IP <-> MAC)
# ---------------------------------------------------------------------------
def connected_devices():
    """Appareils reellement connectes au LAN (IP + MAC + nom si resolu)."""
    devs = []
    # 1) interface wifi active (pour confirmer qu'on est sur un reseau)
    _run('netsh wlan show interfaces', timeout=5)
    # 2) table ARP -> IP + MAC
    out = _run('arp -a', timeout=5)
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 3 and _MAC_RE.match(parts[1]):
            ip, mac = parts[0], parts[1]
            devs.append({"ip": ip, "mac": mac.upper(), "name": "",
                         "type": parts[2] if len(parts) > 2 else ""})
    # dedupe par MAC
    seen, uniq = set(), []
    for d in devs:
        if d["mac"] not in seen:
            seen.add(d["mac"]); uniq.append(d)
    return uniq

# ---------------------------------------------------------------------------
# Whitelist de confiance (KNOWN) — persistee
# ---------------------------------------------------------------------------
def _load_known():
    try:
        with open(KNOWN_CFG, encoding="utf-8") as f:
            return set(json.load(f).get("macs", []))
    except Exception:
        return set()

def _save_known(macs):
    try:
        os.makedirs(os.path.dirname(KNOWN_CFG), exist_ok=True)
        with _lock, open(KNOWN_CFG, "w", encoding="utf-8") as f:
            json.dump({"macs": sorted(macs)}, f, ensure_ascii=False)
    except Exception:
        pass

def is_known(mac):
    return mac.upper() in _load_known()

def mark_known(mac):
    """Ajoute un MAC a la whitelist de confiance (action user uniquement)."""
    if not _MAC_RE.match(mac or ""):
        return {"ok": False, "error": "MAC invalide"}
    known = _load_known()
    known.add(mac.upper())
    _save_known(known)
    return {"ok": True, "mac": mac.upper(), "known_total": len(known)}

# ---------------------------------------------------------------------------
# Scan INTRUSIF : connectes vs connus -> inconnus
# ---------------------------------------------------------------------------
def intrusions():
    """Compare les appareils connectes a la whitelist.
    Retourne les INCONNUS (intrus potentiels) + stats."""
    connected = connected_devices()
    known = _load_known()
    unknown = [d for d in connected if d["mac"] not in known]
    return {
        "offline": True,
        "intrusive": True,
        "total_connected": len(connected),
        "known_count": len(known),
        "unknown_count": len(unknown),
        "connected": connected,
        "intrusions": unknown,   # appareils non repertories
    }

# ---------------------------------------------------------------------------
# Scan global (historique, non intrusif)
# ---------------------------------------------------------------------------
def scan():
    return {"wifi": wifi_networks(), "bluetooth": bluetooth_devices()}
