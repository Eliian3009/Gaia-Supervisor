"""Detection des peripheriques reseau locaux (wifi + bluetooth) pour Gaia.

Offline, natif Windows (netsh / PowerShell / ARP) - aucune lib externe.
Defensif : en cas d'erreur, renvoie une liste vide plutot que de planter.

NOUVEAU (demande user) : capacite INTRUSIVE (detecter les appareils
inconnus sur le reseau local et alerter) :
  - connected_devices() : liste les appareils reellement connectes
    (interface wifi + table ARP) -> base de la detection d'intrusion
  - KNOWN whitelist persistee dans gc.cfg("base", r"D:\Gaia").json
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
def _normalize_mac(mac):
    return mac.strip().replace("-", ":").lower()

def _is_mac(mac):
    return bool(_MAC_RE.match(mac or ""))

def _parse_signal(raw):
    digits = "".join(ch for ch in raw if ch.isdigit())
    try:
        return max(0, min(100, int(digits))) if digits else 0
    except Exception:
        return 0

def _read_label(line, label):
    """Retourne la valeur apres 'label:' si la ligne commence par label (EN/FR)."""
    low = line.lower()
    if not (low.startswith(label.lower()) and ":" in line):
        return None
    return line.split(":", 1)[1].strip()

# ---------------------------------------------------------------------------
# Liste des reseaux wifi visibles (SSID + signal + auth + bssid + canal)
#   Porte NetworkParsers.cs (compatible EN/FR, dedup BSSID, ignore broadcast)
# ---------------------------------------------------------------------------
def wifi_networks():
    """Liste les reseaux wifi visibles (mode=bssid)."""
    out = _run('netsh wlan show networks mode=bssid')
    nets, cur = [], {}
    have_bssid = False

    def flush_bssid():
        nonlocal have_bssid, cur
        if cur.get("ssid") and have_bssid:
            nets.append(dict(cur))
        have_bssid = False
        cur = {}

    def flush_ssid_only():
        if not cur.get("ssid"):
            return
        if any(n.get("ssid") == cur["ssid"] for n in nets):
            return
        nets.append(dict(cur))

    for raw in out.replace("\r\n", "\n").split("\n"):
        line = raw.strip()
        if not line:
            continue
        # ligne SSID
        if line.upper().startswith("SSID") and "BSSID" not in line.upper() and ":" in line:
            if cur.get("ssid") and not any(n.get("ssid") == cur["ssid"] for n in nets):
                flush_ssid_only()
            flush_bssid()
            cur = {"ssid": line.split(":", 1)[1].strip(), "signal": 0,
                   "auth": "N/D", "bssid": "-", "channel": 0}
            have_bssid = False
            continue
        # auth (EN/FR)
        a = _read_label(line, "Authentication")
        if a is None:
            a = _read_label(line, "Authentification")
        if a:
            cur["auth"] = a
            continue
        # BSSID (MAC)
        if line.upper().startswith("BSSID") and ":" in line:
            val = line.split(":", 1)[1].strip()
            if _is_mac(val):
                flush_bssid()
                cur["bssid"] = _normalize_mac(val)
                have_bssid = True
            continue
        # Signal
        s = _read_label(line, "Signal")
        if s:
            cur["signal"] = _parse_signal(s)
            continue
        # Canal (EN/FR)
        c = _read_label(line, "Channel")
        if c is None:
            c = _read_label(line, "Canal")
        if c:
            try:
                cur["channel"] = int("".join(ch for ch in c if ch.isdigit() or ch == "-") or 0)
            except Exception:
                pass
            if have_bssid:
                flush_bssid()
            continue
    flush_bssid()
    if cur.get("ssid") and not any(n.get("ssid") == cur["ssid"] for n in nets):
        flush_ssid_only()
    # dedup BSSID exact + tri
    seen = set(); uniq = []
    for n in nets:
        key = (n["ssid"], n["bssid"])
        if key not in seen:
            seen.add(key); uniq.append(n)
    uniq.sort(key=lambda x: (-x.get("signal", 0), x.get("ssid", "").lower()))
    return uniq

# ---------------------------------------------------------------------------
# Peripheriques Bluetooth presents
# ---------------------------------------------------------------------------
def bluetooth_devices():
    """Liste les peripheriques Bluetooth presents (Get-PnpDevice)."""
    out = _run('powershell -NoProfile -Command "Get-PnpDevice -Class Bluetooth -PresentOnly | Select-Object -ExpandProperty FriendlyName"')
    devs = [d.strip() for d in out.splitlines() if d.strip()]
    seen, uniq = set(), []
    for d in devs:
        if d not in seen:
            seen.add(d); uniq.append(d)
    return uniq


_BT_NAME_RE = re.compile(r"^[\wÀ-ÿ\-_. ]{1,64}$")


def bt_connect(device):
    """Appaire/connecte un peripherique Bluetooth par nom (regex-safe)."""
    if not _BT_NAME_RE.match(device or ""):
        return {"ok": False, "error": "nom BT invalide"}
    safe = device.strip().replace('"', "")
    out = _run(
        f'powershell -NoProfile -Command "Get-PnpDevice -Class Bluetooth | '
        f'Where-Object {{$_.FriendlyName -like \'*{safe}*\'}} | '
        f'Enable-PnpDevice -Confirm:$false"', timeout=15)
    if out.startswith("ERR:"):
        return {"ok": False, "error": "echec BT", "detail": out[4:].strip()[:200]}
    return {"ok": True, "device": safe, "detail": (out.strip() or "demande envoyee")[:200]}


def bt_disconnect(device):
    """Desappaire/desactive un peripherique Bluetooth par nom (regex-safe)."""
    if not _BT_NAME_RE.match(device or ""):
        return {"ok": False, "error": "nom BT invalide"}
    safe = device.strip().replace('"', "")
    out = _run(
        f'powershell -NoProfile -Command "Get-PnpDevice -Class Bluetooth | '
        f'Where-Object {{$_.FriendlyName -like \'*{safe}*\'}} | '
        f'Disable-PnpDevice -Confirm:$false"', timeout=15)
    return {"ok": True, "device": safe, "detail": (out.strip() or "desactive")[:200]}

# ---------------------------------------------------------------------------
# Appareils CONNECTES au reseau local (detection d'intrusion)
#   interface wifi active + table ARP (IP <-> MAC)
#   Porte NetworkParsers.ParseArpDevices (regex IP+MAC, ignore broadcast)
# ---------------------------------------------------------------------------
def connected_devices():
    """Appareils reellement connectes au LAN (IP + MAC + nom si resolu)."""
    devs = []
    _run('netsh wlan show interfaces', timeout=5)  # confirme reseau actif
    out = _run('arp -a', timeout=5)
    rx = re.compile(r"^\s*(\d{1,3}(?:\.\d{1,3}){3})\s+([0-9a-fA-F]{2}(?:[-:][0-9a-fA-F]{2}){5})")
    seen = set()
    for raw in out.replace("\r\n", "\n").split("\n"):
        m = rx.match(raw)
        if not m:
            continue
        ip, mac = m.group(1), _normalize_mac(m.group(2))
        if mac in ("ff:ff:ff:ff:ff:ff", "00:00:00:00:00:00"):
            continue
        if mac in seen:
            continue
        seen.add(mac)
        devs.append({"ip": ip, "mac": mac.upper(), "name": "", "type": "dynamic"})
    return devs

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

# ---------------------------------------------------------------------------
# Controle de la carte WiFi (connecter / deconnecter / etat)
#   SSID valide par regex (pas de commande arbitraire -> Trust=0)
# ---------------------------------------------------------------------------
_SSID_RE = re.compile(r"^[\wÀ-ÿ\-_. ]{1,32}$")

def wifi_status():
    """Etat de la connexion WiFi active (SSID, signal, etat)."""
    out = _run('netsh wlan show interfaces', timeout=6)
    res = {"connected": False, "ssid": None, "signal": None, "state": None}
    for line in out.splitlines():
        s = line.strip()
        if s.startswith("État") or s.startswith("State"):
            res["state"] = s.split(":", 1)[1].strip() if ":" in s else s
            res["connected"] = "connecté" in s.lower() or "connected" in s.lower()
        elif s.startswith("SSID") and ":" in s:
            v = s.split(":", 1)[1].strip()
            if v and v != "":
                res["ssid"] = v
        elif "Signal" in s and ":" in s:
            try:
                res["signal"] = int(s.split(":")[1].strip().replace("%", ""))
            except Exception:
                pass
    return res

def wifi_connect(ssid):
    """Connecte au SSID (deja connu du profil Windows). SSID valide par regex."""
    if not _SSID_RE.match(ssid or ""):
        return {"ok": False, "error": "SSID invalide"}
    safe = ssid.strip().replace('"', "")
    out = _run(f'netsh wlan connect name="{safe}" ssid="{safe}"', timeout=10)
    if out.startswith("ERR:"):
        return {"ok": False, "error": "echec netsh (profil inconnu?)", "detail": out[4:].strip()[:200]}
    looks_fail = any(w in out.lower() for w in
                    ["failed", "introuvable", "not found", "impossible"])
    return {"ok": not looks_fail, "ssid": safe,
            "detail": (out.strip() or "demande envoyee")[:200]}

def wifi_disconnect():
    """Deconnecte la carte WiFi."""
    out = _run("netsh wlan disconnect", timeout=10)
    return {"ok": True, "detail": out.strip()[:200]}

# ---------------------------------------------------------------------------
# Identification d'un peripherique connecte (offline, Trust=0)
#   hostname (nbtstat/ping -a) + fabricant via OUI MAC (lookup local)
# ---------------------------------------------------------------------------
# OUI les plus courants (3 premiers octets de la MAC) -> vendor
_OUI = {
    "AC:BC:BC": "Apple", "F0:18:98": "Apple", "3C:22:FB": "Apple",
    "A4:83:E7": "Apple", "DC:A9:04": "Apple", "F8:4D:AC": "Apple",
    "00:16:6F": "Samsung", "8C:B1:6C": "Samsung", "CC:08:FB": "Samsung",
    "D0:59:E4": "Samsung", "50:EC:50": "Samsung", "40:4E:36": "Samsung",
    "9C:B6:D0": "Xiaomi", "34:CE:00": "Xiaomi", "64:09:80": "Xiaomi",
    "F8:A0:3D": "Xiaomi", "B0:25:AA": "Xiaomi", "80:EA:07": "Xiaomi",
    "AC:64:DD": "Huawei", "FC:AA:14": "Huawei", "C4:0B:CB": "Huawei",
    "28:6E:D4": "Huawei", "50:FD:8C": "Huawei", "7C:34:52": "Huawei",
    "98:5F:D3": "Microsoft", "D0:04:01": "Microsoft", "48:8F:4C": "Microsoft",
    "B0:59:47": "Microsoft", "3C:83:75": "Microsoft", "60:45:BD": "Microsoft",
    "B8:27:EB": "Raspberry Pi", "DC:A6:32": "Raspberry Pi",
    "00:1A:79": "Netgear", "EC:71:DB": "Netgear", "10:0C:6B": "Netgear",
    "E4:F4:C6": "Google", "F4:F5:DB": "Google", "3C:5A:B4": "Google",
    "00:1B:63": "Apple AirPort", "7C:C5:AC": "TP-Link", "50:C7:BF": "TP-Link",
    "A0:63:91": "TP-Link", "14:CF:92": "Asus", "AC:9E:17": "Asus",
    "6C:B0:CE": "Sonos", "94:9F:3E": "Sonos", "5C:AA:FD": "Sonos",
    "60:38:E0": "Amazon", "68:37:E9": "Amazon", "74:C2:46": "Amazon",
    "00:0C:29": "VMware", "00:50:56": "VMware", "08:00:27": "VirtualBox",
    "3C:5A:B4": "Google Nest", "18:B4:30": "Google Home", "F4:CA:E5": "Google",
}

def _oui_vendor(mac):
    if not mac:
        return None
    m = mac.upper().replace("-", ":")
    prefix3 = ":".join(m.split(":")[:3])
    return _OUI.get(prefix3)

def identify_device(ip):
    """Interroge un appareil (IP) : hostname + MAC + fabricant (OUI local).
    Offline, sans rien ecrire sur le reseau dangereusement. Trust=0."""
    if not re.match(r"^\d{1,3}(\.\d{1,3}){3}$", ip or ""):
        return {"ok": False, "error": "IP invalide"}
    # 1) MAC depuis ARP
    mac = None
    out = _run(f'arp -a {ip}', timeout=5)
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 2 and _MAC_RE.match(parts[1]):
            mac = parts[1].upper()
            break
    # 2) hostname via nbtstat (NetBIOS) puis ping -a
    host = None
    nb = _run(f'nbtstat -A {ip}', timeout=6)
    for line in nb.splitlines():
        s = line.strip()
        if s.startswith("<") or "Nom" in s:
            # nom netbios souvent sur la 1ere ligne utile
            pass
    # extraction simple du nom via la 1ere ligne non-vide de nbtstat table
    for line in nb.splitlines():
        s = line.strip()
        if s and not s.startswith("(") and "ordinateur" not in s.lower() and "adapter" not in s.lower():
            # format: <NOM>        <0x..>  ...
            m = re.match(r"^<([^>]+)>", s)
            if m:
                host = m.group(1); break
    if not host:
        pa = _run(f'ping -a -n 1 -w 500 {ip}', timeout=6)
        for line in pa.splitlines():
            if "Ping" in line and "[" in line:
                try:
                    host = line.split("[")[0].split("Ping", 1)[1].strip()
                except Exception:
                    pass
    vendor = _oui_vendor(mac)
    return {
        "ok": True,
        "ip": ip,
        "mac": mac,
        "hostname": host,
        "vendor": vendor,
        "known": (mac in _load_known()) if mac else False,
    }


