"""Detection des peripheriques reseau locaux (wifi + bluetooth) pour Gaia.

Backends :
  - SIMULATION (GAIA_NET_SIM=1 ou auto hors Windows / sans netsh) :
    reseaux fictifs + etat connecte persiste dans state/network_sim.json
  - Windows reel : netsh / PowerShell / ARP (comportement historique)

Trust=0 : aucune action destructive silencieuse.
Forcage (force=True) exige confirmed=True cote appelant, sinon needs_confirm.

Norme : gaia_common ok()/err()/cfg() + log_event.
"""
import os
import re
import sys
import json
import subprocess
import threading
from pathlib import Path

try:
    import bootstrap  # noqa: F401 — sys.path core/ + modules/
except Exception:
    pass

try:
    import gaia_common as gc
except Exception:
    gc = None

BASE_GAIA = (gc.cfg("base") if gc else None) or os.environ.get("GAIA_BASE", r"D:\Gaia")
KNOWN_CFG = os.path.join(BASE_GAIA, "config", "known_devices.json")
_REPO_ROOT = Path(__file__).resolve().parent.parent
_STATE_DIR = _REPO_ROOT / "state"
_WIFI_SIM_PATH = _STATE_DIR / "network_sim.json"
_MAC_RE = re.compile(r"^([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}$")
_SSID_RE = re.compile(r"^[\wÀ-ÿ\-_. ]{1,32}$")
_lock = threading.Lock()

_FORCE_WARN = (
    "Forçage demandé : contournement des garde-fous (profil inconnu, "
    "mot de passe manquant, ou déconnexion forcée). Confirmation utilisateur requise."
)

# Reseaux fictifs realistes (cloud / VM sans radio)
_SIM_NETWORKS = [
    {"ssid": "GaiaHome", "signal": 92, "auth": "WPA2-Personal",
     "bssid": "aa:bb:cc:11:22:01", "channel": 6, "security": "WPA2"},
    {"ssid": "Freebox-7A2F", "signal": 78, "auth": "WPA2-Personal",
     "bssid": "aa:bb:cc:11:22:02", "channel": 11, "security": "WPA2"},
    {"ssid": "iPhone de Julien", "signal": 55, "auth": "WPA2-Personal",
     "bssid": "aa:bb:cc:11:22:03", "channel": 1, "security": "WPA2"},
    {"ssid": "Livebox-Wifi6", "signal": 41, "auth": "WPA3-Personal",
     "bssid": "aa:bb:cc:11:22:04", "channel": 36, "security": "WPA3"},
    {"ssid": "eduroam", "signal": 28, "auth": "WPA2-Enterprise",
     "bssid": "aa:bb:cc:11:22:05", "channel": 44, "security": "Enterprise"},
    {"ssid": "Guest-Cafe", "signal": 18, "auth": "Open",
     "bssid": "aa:bb:cc:11:22:06", "channel": 6, "security": "Open"},
]


def _ok(**data):
    return gc.ok(**data) if gc else {"ok": True, **data}


def _err(message, code=None, **extra):
    if gc:
        out = gc.err(message, code=code)
        out.update(extra)
        return out
    return {"ok": False, "error": str(message)[:160],
            **({"code": code} if code else {}), **extra}


def _log(text, kind=None):
    if gc:
        try:
            gc.log_event("network_devices", text, kind=kind)
        except Exception:
            pass


def _run(cmd, timeout=8):
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
        return p.stdout or ""
    except Exception:
        return ""


def _netsh_available():
    if not sys.platform.startswith("win"):
        return False
    out = _run("where netsh", timeout=3)
    return bool(out.strip())


def use_simulation():
    """Decide SIM vs reel. GAIA_NET_SIM=1 force sim ; =0 force reel (si possible)."""
    env = (os.environ.get("GAIA_NET_SIM") or "").strip().lower()
    if env in ("1", "true", "yes", "on"):
        return True
    if env in ("0", "false", "no", "off"):
        return False
    # auto-detect : hors Windows ou sans netsh -> SIM
    if not sys.platform.startswith("win"):
        return True
    return not _netsh_available()


def backend_name():
    return "simulation" if use_simulation() else "windows"


# ---------------------------------------------------------------------------
# Persistance etat SIM wifi
# ---------------------------------------------------------------------------
def _default_wifi_sim():
    return {
        "connected": False,
        "ssid": None,
        "signal": None,
        "state": "disconnected",
        "password_set": False,
    }


def _load_wifi_sim():
    try:
        if _WIFI_SIM_PATH.exists():
            data = json.loads(_WIFI_SIM_PATH.read_text(encoding="utf-8"))
            base = _default_wifi_sim()
            base.update({k: data[k] for k in base if k in data})
            return base
    except Exception:
        pass
    return _default_wifi_sim()


def _save_wifi_sim(state):
    try:
        _STATE_DIR.mkdir(parents=True, exist_ok=True)
        with _lock:
            _WIFI_SIM_PATH.write_text(
                json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


def _sim_find(ssid):
    for n in _SIM_NETWORKS:
        if n["ssid"] == ssid:
            return n
    return None


def _force_gate(force, confirmed, action):
    """Trust=0 : force sans confirmation => structure warning / needs_confirm."""
    if not force:
        return None
    if confirmed:
        return None
    return _err(
        "confirmation requise avant forçage",
        code="needs_confirm",
        warning=_FORCE_WARN,
        needs_confirm=True,
        forced=False,
        action=action,
    )


# ---------------------------------------------------------------------------
# Helpers MAC / parse netsh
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


def _auth_to_security(auth):
    a = (auth or "").lower()
    if "open" in a or "ouvert" in a:
        return "Open"
    if "wpa3" in a:
        return "WPA3"
    if "wpa2" in a or "wpa" in a:
        return "WPA2"
    if "enterprise" in a or "802.1x" in a:
        return "Enterprise"
    return auth or "N/D"


# ---------------------------------------------------------------------------
# WiFi — scan / liste
# ---------------------------------------------------------------------------
def _wifi_networks_sim():
    return [dict(n) for n in _SIM_NETWORKS]


def _wifi_networks_windows():
    """Liste les reseaux wifi visibles (mode=bssid)."""
    out = _run("netsh wlan show networks mode=bssid")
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
        if line.upper().startswith("SSID") and "BSSID" not in line.upper() and ":" in line:
            if cur.get("ssid") and not any(n.get("ssid") == cur["ssid"] for n in nets):
                flush_ssid_only()
            flush_bssid()
            cur = {"ssid": line.split(":", 1)[1].strip(), "signal": 0,
                   "auth": "N/D", "bssid": "-", "channel": 0, "security": "N/D"}
            have_bssid = False
            continue
        a = _read_label(line, "Authentication")
        if a is None:
            a = _read_label(line, "Authentification")
        if a:
            cur["auth"] = a
            cur["security"] = _auth_to_security(a)
            continue
        if line.upper().startswith("BSSID") and ":" in line:
            val = line.split(":", 1)[1].strip()
            if _is_mac(val):
                flush_bssid()
                cur["bssid"] = _normalize_mac(val)
                have_bssid = True
            continue
        s = _read_label(line, "Signal")
        if s:
            cur["signal"] = _parse_signal(s)
            continue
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
    seen, uniq = set(), []
    for n in nets:
        key = (n["ssid"], n["bssid"])
        if key not in seen:
            seen.add(key)
            uniq.append(n)
    uniq.sort(key=lambda x: (-x.get("signal", 0), x.get("ssid", "").lower()))
    return uniq


def wifi_networks():
    """Liste les reseaux wifi visibles (SSID + signal + securite). Liste brute (compat)."""
    if use_simulation():
        return _wifi_networks_sim()
    try:
        nets = _wifi_networks_windows()
        if nets:
            return nets
    except Exception:
        pass
    # fallback soft vers SIM si netsh vide/casse
    if not sys.platform.startswith("win"):
        return _wifi_networks_sim()
    return []


def wifi_scan():
    """Scan WiFi enveloppe ok()/err() — alias API propre."""
    nets = wifi_networks()
    _log(f"wifi_scan backend={backend_name()} n={len(nets)}")
    return _ok(networks=nets, backend=backend_name(), count=len(nets))


# ---------------------------------------------------------------------------
# Bluetooth legacy (liste de noms) — conserve pour scan() / agents
# ---------------------------------------------------------------------------
def bluetooth_devices():
    """Noms Bluetooth presents (compat historique). Prefere modules.bluetooth_devices."""
    try:
        import bluetooth_devices as bt
        r = bt.bt_devices()
        if isinstance(r, dict) and r.get("ok"):
            names = []
            for d in (r.get("paired") or []) + (r.get("discovered") or []):
                n = d.get("name") if isinstance(d, dict) else str(d)
                if n and n not in names:
                    names.append(n)
            return names
    except Exception:
        pass
    if use_simulation():
        return ["Gaia-BT-Speaker", "AirPods Pro", "MX Master 3", "Galaxy Buds"]
    out = _run(
        'powershell -NoProfile -Command '
        '"Get-PnpDevice -Class Bluetooth -PresentOnly | '
        'Select-Object -ExpandProperty FriendlyName"'
    )
    devs = [d.strip() for d in out.splitlines() if d.strip()]
    seen, uniq = set(), []
    for d in devs:
        if d not in seen:
            seen.add(d)
            uniq.append(d)
    return uniq


# ---------------------------------------------------------------------------
# Appareils CONNECTES au reseau local (detection d'intrusion)
# ---------------------------------------------------------------------------
def connected_devices():
    """Appareils reellement connectes au LAN (IP + MAC + nom si resolu)."""
    if use_simulation():
        return [
            {"ip": "10.0.0.1", "mac": "AA:BB:CC:11:22:01", "name": "GaiaHome-GW", "type": "sim"},
            {"ip": "10.0.0.42", "mac": "AA:BB:CC:33:44:55", "name": "mini-pc", "type": "sim"},
            {"ip": "10.0.0.77", "mac": "DE:AD:BE:EF:00:01", "name": "", "type": "sim"},
        ]
    devs = []
    _run("netsh wlan show interfaces", timeout=5)
    out = _run("arp -a", timeout=5)
    rx = re.compile(
        r"^\s*(\d{1,3}(?:\.\d{1,3}){3})\s+([0-9a-fA-F]{2}(?:[-:][0-9a-fA-F]{2}){5})"
    )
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
# Whitelist de confiance (KNOWN)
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
        return _err("MAC invalide")
    known = _load_known()
    known.add(mac.upper())
    _save_known(known)
    return _ok(mac=mac.upper(), known_total=len(known))


def intrusions():
    """Compare les appareils connectes a la whitelist. Retourne les INCONNUS."""
    connected = connected_devices()
    known = _load_known()
    unknown = [d for d in connected if d["mac"] not in known]
    return {
        "offline": True,
        "intrusive": True,
        "backend": backend_name(),
        "total_connected": len(connected),
        "known_count": len(known),
        "unknown_count": len(unknown),
        "connected": connected,
        "intrusions": unknown,
    }


def scan():
    return {"wifi": wifi_networks(), "bluetooth": bluetooth_devices(),
            "backend": backend_name()}


# ---------------------------------------------------------------------------
# Controle WiFi (connecter / deconnecter / etat)
# ---------------------------------------------------------------------------
def _wifi_status_sim():
    st = _load_wifi_sim()
    return _ok(
        connected=bool(st.get("connected")),
        ssid=st.get("ssid"),
        signal=st.get("signal"),
        state=st.get("state") or ("connected" if st.get("connected") else "disconnected"),
        backend="simulation",
    )


def _wifi_status_windows():
    out = _run("netsh wlan show interfaces", timeout=6)
    res = {"connected": False, "ssid": None, "signal": None, "state": None,
           "backend": "windows"}
    for line in out.splitlines():
        s = line.strip()
        if s.startswith("État") or s.startswith("State"):
            res["state"] = s.split(":", 1)[1].strip() if ":" in s else s
            res["connected"] = "connecté" in s.lower() or "connected" in s.lower()
        elif s.startswith("SSID") and ":" in s:
            v = s.split(":", 1)[1].strip()
            if v:
                res["ssid"] = v
        elif "Signal" in s and ":" in s:
            try:
                res["signal"] = int(s.split(":")[1].strip().replace("%", ""))
            except Exception:
                pass
    return _ok(**res)


def wifi_status():
    """Etat de la connexion WiFi active (SSID, signal, etat). Norme ok()/err()."""
    if use_simulation():
        return _wifi_status_sim()
    return _wifi_status_windows()


def wifi_connect(ssid, password=None, force=False, confirmed=False):
    """Connecte au SSID. force=True exige confirmed=True (Trust=0)."""
    gate = _force_gate(force, confirmed, "wifi_connect")
    if gate is not None:
        return gate
    if not _SSID_RE.match(ssid or ""):
        return _err("SSID invalide")
    safe = ssid.strip().replace('"', "")

    if use_simulation():
        net = _sim_find(safe)
        if net is None:
            if not force:
                return _err("SSID inconnu (scan d'abord ou force=True + confirmed)",
                            code="unknown_ssid")
            net = {"ssid": safe, "signal": 50, "security": "Unknown", "auth": "Unknown"}
        secured = (net.get("security") or "").lower() not in ("open",)
        if secured and not password and not force:
            return _err(
                "mot de passe requis (ou force=True + confirmed)",
                code="password_required",
                ssid=safe,
                security=net.get("security"),
            )
        st = _load_wifi_sim()
        st.update({
            "connected": True,
            "ssid": safe,
            "signal": net.get("signal", 70),
            "state": "connected",
            "password_set": bool(password),
        })
        _save_wifi_sim(st)
        _log(f"wifi_connect sim ssid={safe} force={force}")
        out = _ok(ssid=safe, backend="simulation", connected=True,
                  detail="connecte (simulation)")
        if force:
            out["warning"] = _FORCE_WARN
            out["forced"] = True
        return out

    # Windows netsh
    out = _run(f'netsh wlan connect name="{safe}" ssid="{safe}"', timeout=10)
    looks_fail = any(w in out.lower() for w in
                     ["failed", "introuvable", "not found", "impossible"])
    if looks_fail and not force:
        return _err("echec netsh (profil inconnu?)", detail=out.strip()[:200],
                    ssid=safe)
    if looks_fail and force:
        # tentative force : on renvoie warning (profil toujours manquant cote OS)
        _log(f"wifi_connect FORCE ssid={safe}")
        return _ok(ssid=safe, backend="windows", forced=True, warning=_FORCE_WARN,
                   detail=(out.strip() or "force demande")[:200],
                   note="profil Windows peut rester manquant")
    _log(f"wifi_connect ssid={safe}")
    return _ok(ssid=safe, backend="windows",
               detail=(out.strip() or "demande envoyee")[:200])


def wifi_disconnect(force=False, confirmed=False):
    """Deconnecte la carte WiFi. force exige confirmed."""
    gate = _force_gate(force, confirmed, "wifi_disconnect")
    if gate is not None:
        return gate

    if use_simulation():
        st = _load_wifi_sim()
        if not st.get("connected") and not force:
            return _err("deja deconnecte", code="already_disconnected",
                        backend="simulation")
        st.update({"connected": False, "ssid": None, "signal": None,
                   "state": "disconnected", "password_set": False})
        _save_wifi_sim(st)
        _log(f"wifi_disconnect sim force={force}")
        out = _ok(backend="simulation", connected=False, detail="deconnecte (simulation)")
        if force:
            out["warning"] = _FORCE_WARN
            out["forced"] = True
        return out

    out = _run("netsh wlan disconnect", timeout=10)
    res = _ok(backend="windows", detail=out.strip()[:200])
    if force:
        res["warning"] = _FORCE_WARN
        res["forced"] = True
    return res


# ---------------------------------------------------------------------------
# Identification peripherique (offline, Trust=0)
# ---------------------------------------------------------------------------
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
    "E4:F4:C6": "Google", "F4:F5:DB": "Google", "3C:5A:B4": "Google Nest",
    "00:1B:63": "Apple AirPort", "7C:C5:AC": "TP-Link", "50:C7:BF": "TP-Link",
    "A0:63:91": "TP-Link", "14:CF:92": "Asus", "AC:9E:17": "Asus",
    "6C:B0:CE": "Sonos", "94:9F:3E": "Sonos", "5C:AA:FD": "Sonos",
    "60:38:E0": "Amazon", "68:37:E9": "Amazon", "74:C2:46": "Amazon",
    "00:0C:29": "VMware", "00:50:56": "VMware", "08:00:27": "VirtualBox",
    "18:B4:30": "Google Home", "F4:CA:E5": "Google",
    "AA:BB:CC": "Gaia-SIM",
}


def _oui_vendor(mac):
    if not mac:
        return None
    m = mac.upper().replace("-", ":")
    prefix3 = ":".join(m.split(":")[:3])
    return _OUI.get(prefix3)


def identify_device(ip):
    """Interroge un appareil (IP) : hostname + MAC + fabricant (OUI local)."""
    if not re.match(r"^\d{1,3}(\.\d{1,3}){3}$", ip or ""):
        return _err("IP invalide")
    if use_simulation():
        for d in connected_devices():
            if d["ip"] == ip:
                return _ok(ip=ip, mac=d["mac"], hostname=d.get("name") or None,
                           vendor=_oui_vendor(d["mac"]),
                           known=(d["mac"] in _load_known()), backend="simulation")
        return _err("IP inconnue en simulation", code="not_found")

    mac = None
    out = _run(f"arp -a {ip}", timeout=5)
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 2 and _MAC_RE.match(parts[1]):
            mac = parts[1].upper()
            break
    host = None
    nb = _run(f"nbtstat -A {ip}", timeout=6)
    for line in nb.splitlines():
        s = line.strip()
        m = re.match(r"^<([^>]+)>", s)
        if m:
            host = m.group(1)
            break
    if not host:
        pa = _run(f"ping -a -n 1 -w 500 {ip}", timeout=6)
        for line in pa.splitlines():
            if "Ping" in line and "[" in line:
                try:
                    host = line.split("[")[0].split("Ping", 1)[1].strip()
                except Exception:
                    pass
    vendor = _oui_vendor(mac)
    return _ok(ip=ip, mac=mac, hostname=host, vendor=vendor,
               known=(mac in _load_known()) if mac else False, backend="windows")
