"""Detection et controle reseau local (Wi-Fi + compat Bluetooth) pour Gaia.

Contrat Gaia: toutes les APIs publiques d'action retournent gc.ok/gc.err.
Backends:
  - windows: Windows + netsh disponible, commandes fixes shell=False.
  - sim: Linux/VM/cloud, etats persistants sous GAIA_BASE/state.

Trust=0: SSID/IP/MAC valides par regex, aucune commande shell arbitraire.
"""
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import xml.sax.saxutils as xml_escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CORE = ROOT / "core"
for _p in (ROOT, CORE, HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import gaia_common as gc

_MAC_RE = re.compile(r"^([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}$")
_IP_RE = re.compile(r"^\d{1,3}(\.\d{1,3}){3}$")
_SSID_RE = re.compile(r"^[A-Za-z0-9À-ÿ][A-Za-z0-9À-ÿ _.\-]{0,31}$")
_lock = threading.Lock()

_SIM_NETWORKS = [
    {
        "ssid": "GaiaHome",
        "signal": 92,
        "security": "WPA2-Personal",
        "auth": "WPA2-Personal",
        "bssid": "7c:c5:ac:10:20:30",
        "channel": 6,
    },
    {
        "ssid": "Freebox-4A04",
        "signal": 78,
        "security": "WPA3-Personal",
        "auth": "WPA3-Personal",
        "bssid": "f4:ca:e5:4a:04:01",
        "channel": 11,
    },
    {
        "ssid": "Guest-Open",
        "signal": 64,
        "security": "Open",
        "auth": "Open",
        "bssid": "18:b4:30:aa:bb:cc",
        "channel": 1,
    },
    {
        "ssid": "Voisin-WPA2",
        "signal": 41,
        "security": "WPA2-Personal",
        "auth": "WPA2-Personal",
        "bssid": "a0:63:91:de:ad:01",
        "channel": 44,
    },
]


def _gaia_base():
    """Retourne la racine de donnees Gaia, avec fallback repo en VM Linux."""
    env_base = os.environ.get("GAIA_BASE")
    if env_base:
        return Path(env_base).expanduser().resolve()

    cfg_base = gc.cfg("base", None)
    base = Path(cfg_base).expanduser() if cfg_base else getattr(gc, "GAIA_BASE", ROOT)
    try:
        base = Path(base).resolve()
    except Exception:
        base = ROOT

    # En cloud Linux, gaia_common garde parfois le defaut Windows. La racine repo
    # contient deja state/, ce qui est le bon emplacement pour la simulation.
    if os.name != "nt" and not (base / "config").exists() and (ROOT / "state").exists():
        return ROOT
    return base


GAIA_BASE = _gaia_base()
STATE_DIR = GAIA_BASE / "state"
NETWORK_SIM = STATE_DIR / "network_sim.json"
KNOWN_CFG = GAIA_BASE / "config" / "known_devices.json"


def _run(cmd, timeout=8):
    try:
        p = subprocess.run(
            cmd,
            shell=False,
            capture_output=True, encoding="utf-8", errors="replace",
            timeout=timeout,
        )
        return p.stdout or "", p.stderr or "", p.returncode
    except Exception as e:
        return "", str(e), 1


def _warn(msg):
    return str(msg)[:240]


def _confirm_required(message, **data):
    res = gc.err(message, code="needs_confirm")
    res.update({"needs_confirm": True, "warning": _warn(message), **data})
    return res


def _normalize_mac(mac):
    return (mac or "").strip().replace("-", ":").lower()


def _is_mac(mac):
    return bool(_MAC_RE.match(mac or ""))


def _validate_ssid(ssid):
    clean = (ssid or "").strip()
    if not _SSID_RE.match(clean):
        return None
    return clean


def _parse_signal(raw):
    digits = "".join(ch for ch in str(raw) if ch.isdigit())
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


def _netsh_available():
    return platform.system().lower() == "windows" and bool(shutil.which("netsh"))


def _select_backend():
    forced = os.environ.get("GAIA_NET_BACKEND", "").strip().lower()
    if forced in ("unavailable", "none", "off"):
        return "unavailable"
    if forced in ("sim", "simulation"):
        try:
            from core.network_backend_pref import sim_allowed
            if sim_allowed():
                return "sim"
        except Exception:
            pass
        return "unavailable"
    if forced in ("windows", "win"):
        return "windows" if _netsh_available() else "unavailable"
    if _netsh_available():
        return "windows"
    try:
        from core.network_backend_pref import sim_allowed
        if sim_allowed():
            return "sim"
    except Exception:
        pass
    return "unavailable"


def network_backend():
    return _select_backend()


def _sim_default_state():
    return {
        "connected": False,
        "ssid": None,
        "signal": None,
        "state": "disconnected",
        "password_set": False,
        "networks": list(_SIM_NETWORKS),
    }


def _load_sim():
    state = _sim_default_state()
    try:
        if NETWORK_SIM.exists():
            raw = json.loads(NETWORK_SIM.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                state.update(raw)
    except Exception:
        pass
    if not isinstance(state.get("networks"), list) or not state["networks"]:
        state["networks"] = list(_SIM_NETWORKS)
    return state


def _save_sim(state):
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    with _lock:
        NETWORK_SIM.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def _network_key(n):
    return (n.get("ssid") or "").strip().lower()


def _find_network(networks, ssid):
    target = (ssid or "").strip().lower()
    for n in networks:
        if _network_key(n) == target:
            return n
    return None


def _requires_password(network):
    auth = f"{network.get('auth', '')} {network.get('security', '')}".lower()
    if any(w in auth for w in ("open", "ouvert", "none", "aucun")):
        return False
    return any(w in auth for w in ("wpa", "wep", "personal", "psk"))


# ---------------------------------------------------------------------------
# Wi-Fi scan/status/connect/disconnect
# ---------------------------------------------------------------------------
def _parse_netsh_networks(out):
    nets, cur = [], {}
    have_bssid = False

    def flush_bssid():
        nonlocal have_bssid, cur
        if cur.get("ssid") and have_bssid:
            nets.append(dict(cur))
        have_bssid = False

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
            cur = {
                "ssid": line.split(":", 1)[1].strip(),
                "signal": 0,
                "auth": "N/D",
                "security": "N/D",
                "bssid": "-",
                "channel": 0,
            }
            have_bssid = False
            continue
        auth = _read_label(line, "Authentication")
        if auth is None:
            auth = _read_label(line, "Authentification")
        if auth:
            cur["auth"] = auth
            cur["security"] = auth
            continue
        if line.upper().startswith("BSSID") and ":" in line:
            val = line.split(":", 1)[1].strip()
            if _is_mac(val):
                flush_bssid()
                cur["bssid"] = _normalize_mac(val)
                have_bssid = True
            continue
        sig = _read_label(line, "Signal")
        if sig:
            cur["signal"] = _parse_signal(sig)
            continue
        channel = _read_label(line, "Channel")
        if channel is None:
            channel = _read_label(line, "Canal")
        if channel:
            try:
                cur["channel"] = int("".join(ch for ch in channel if ch.isdigit() or ch == "-") or 0)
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
        key = (n.get("ssid"), n.get("bssid"))
        if key in seen:
            continue
        seen.add(key)
        uniq.append(n)
    uniq.sort(key=lambda x: (-x.get("signal", 0), x.get("ssid", "").lower()))
    return uniq


def _windows_wifi_networks():
    out, err, code = _run(["netsh", "wlan", "show", "networks", "mode=bssid"], timeout=10)
    if code != 0:
        raise RuntimeError((err or out or "netsh scan failed")[:200])
    return _parse_netsh_networks(out)


def _sim_wifi_networks():
    state = _load_sim()
    nets = [dict(n) for n in state.get("networks", [])]
    nets.sort(key=lambda x: (-x.get("signal", 0), x.get("ssid", "").lower()))
    return nets


def wifi_scan():
    """Liste les réseaux Wi-Fi visibles."""
    backend = _select_backend()
    if backend == "unavailable":
        return gc.err(
            "Backend Wi-Fi indisponible — matériel Windows (netsh) requis",
            code="backend_unavailable",
        )
    warning = None
    if backend == "windows":
        try:
            networks = _windows_wifi_networks()
        except Exception as e:
            return gc.err(
                f"Scan Wi-Fi Windows échoué: {(e)}"[:160],
                code="wifi_windows_failed",
                backend="windows",
            )
    else:
        networks = _sim_wifi_networks()
    data = {"backend": backend, "networks": networks, "count": len(networks)}
    if warning:
        data["warning"] = _warn(warning)
    return gc.ok(**data)


def wifi_networks():
    """Compat: retourne le meme contrat normalise que wifi_scan()."""
    return wifi_scan()


def _parse_windows_wifi_status(out):
    res = {"connected": False, "ssid": None, "signal": None, "state": None}
    for line in out.splitlines():
        s = line.strip()
        if s.startswith("État") or s.startswith("Etat") or s.startswith("State"):
            res["state"] = s.split(":", 1)[1].strip() if ":" in s else s
            res["connected"] = "connecté" in s.lower() or "connected" in s.lower()
        elif s.startswith("SSID") and "BSSID" not in s and ":" in s:
            v = s.split(":", 1)[1].strip()
            if v:
                res["ssid"] = v
        elif "Signal" in s and ":" in s:
            res["signal"] = _parse_signal(s.split(":", 1)[1])
    return res


def _windows_wifi_status():
    out, err, code = _run(["netsh", "wlan", "show", "interfaces"], timeout=6)
    if code != 0:
        raise RuntimeError((err or out or "netsh status failed")[:200])
    return _parse_windows_wifi_status(out)


def wifi_status():
    """Etat de la connexion Wi-Fi active (SSID, signal, etat)."""
    backend = _select_backend()
    if backend == "unavailable":
        return gc.err(
            "Backend Wi-Fi indisponible — matériel Windows (netsh) requis",
            code="backend_unavailable",
        )
    if backend == "windows":
        try:
            res = _windows_wifi_status()
        except Exception as e:
            return gc.err(
                f"Statut Wi-Fi Windows échoué: {e}"[:160],
                code="wifi_windows_failed",
                backend="windows",
            )
    else:
        st = _load_sim()
        res = {
            "connected": bool(st.get("connected")),
            "ssid": st.get("ssid"),
            "signal": st.get("signal"),
            "state": st.get("state", "disconnected"),
        }
    res["backend"] = backend
    return gc.ok(**res)


def _windows_add_profile(ssid, password, network):
    if not password:
        return None
    auth = "WPA2PSK"
    encryption = "AES"
    safe_ssid = xml_escape.escape(ssid)
    safe_password = xml_escape.escape(password)
    profile = f"""<?xml version="1.0"?>
<WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1">
  <name>{safe_ssid}</name>
  <SSIDConfig><SSID><name>{safe_ssid}</name></SSID></SSIDConfig>
  <connectionType>ESS</connectionType>
  <connectionMode>manual</connectionMode>
  <MSM><security>
    <authEncryption>
      <authentication>{auth}</authentication>
      <encryption>{encryption}</encryption>
      <useOneX>false</useOneX>
    </authEncryption>
    <sharedKey>
      <keyType>passPhrase</keyType>
      <protected>false</protected>
      <keyMaterial>{safe_password}</keyMaterial>
    </sharedKey>
  </security></MSM>
</WLANProfile>
"""
    tmp = None
    try:
        fd, tmp = tempfile.mkstemp(prefix="gaia_wifi_", suffix=".xml")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(profile)
        out, err, code = _run(["netsh", "wlan", "add", "profile", f"filename={tmp}", "user=current"], timeout=8)
        if code != 0:
            raise RuntimeError((err or out or "add profile failed")[:200])
        return "profil Wi-Fi ajoute"
    finally:
        if tmp:
            try:
                os.remove(tmp)
            except Exception:
                pass


def _windows_wifi_connect(ssid, password, network):
    if password:
        _windows_add_profile(ssid, password, network)
    out, err, code = _run(["netsh", "wlan", "connect", f"name={ssid}", f"ssid={ssid}"], timeout=12)
    text = (out or err or "").strip()
    looks_fail = code != 0 or any(w in text.lower() for w in ("failed", "introuvable", "not found", "impossible"))
    if looks_fail:
        raise RuntimeError(text[:200] or "échec netsh")
    return text[:200] or "demande de connexion envoyée"


def _sim_wifi_connect(ssid, password, force, warning=None):
    state = _load_sim()
    network = _find_network(state.get("networks", []), ssid)
    if not network and force:
        network = {
            "ssid": ssid,
            "signal": 0,
            "security": "Unknown",
            "auth": "Unknown",
            "bssid": "-",
            "channel": 0,
        }
        state.setdefault("networks", []).append(network)
    state.update(
        {
            "connected": True,
            "ssid": ssid,
            "signal": network.get("signal", 0) if network else 0,
            "state": "connected",
            "password_set": bool(password),
        }
    )
    _save_sim(state)
    data = {
        "backend": "sim",
        "ssid": ssid,
        "connected": True,
        "signal": state.get("signal"),
        "state": "connected",
    }
    if warning:
        data["warning"] = _warn(warning)
    return gc.ok(**data)


def wifi_connect(ssid, password=None, force=False, confirm_token=None):
    """Connecte au SSID. En SIM, persiste l'etat; sous Windows utilise netsh."""
    safe = _validate_ssid(ssid)
    if not safe:
        return gc.err("SSID invalide", code="invalid_ssid")

    if force:
        try:
            from core.confirm_tokens import require_token
        except Exception:
            try:
                from confirm_tokens import require_token
            except Exception:
                require_token = None
        if require_token is not None:
            denied = require_token(confirm_token, "wifi_force", safe)
            if denied:
                # Trust=0: NEVER auto-issue a token here (would bypass UI consent).
                return denied

    scan = wifi_scan()
    if not scan.get("ok"):
        return scan
    networks = scan.get("networks", [])
    network = _find_network(networks, safe)
    warning = None

    if not network:
        warning = f"SSID '{safe}' absent du dernier scan Wi-Fi; confirmation requise."
        if not force:
            return _confirm_required(warning, ssid=safe, backend=scan.get("backend"))
    elif _requires_password(network) and not password:
        warning = f"Le réseau '{safe}' semble sécurisé ; mot de passe requis ou forçage explicite."
        if not force:
            return _confirm_required(warning, ssid=safe, backend=scan.get("backend"))

    if force and not warning:
        warning = "Connexion Wi-Fi forcée par l'utilisateur."

    backend = scan.get("backend", _select_backend())
    # On a real Windows host (or forced windows), never mask failure as SIM success.
    want_windows = backend == "windows" or (
        platform.system().lower() == "windows"
        and os.environ.get("GAIA_NET_BACKEND", "").strip().lower() not in ("sim", "simulation")
    )
    if want_windows:
        if not _netsh_available():
            return {
                "ok": False,
                "error": "netsh indisponible — pas de fallback SIM sur Windows",
                "code": "wifi_windows_unavailable",
                "ssid": safe,
                "backend": "windows",
            }
        try:
            detail = _windows_wifi_connect(safe, password, network or {})
            data = {"backend": "windows", "ssid": safe, "detail": detail}
            if warning:
                data["warning"] = _warn(warning)
            return gc.ok(**data)
        except Exception as e:
            data = {
                "ok": False,
                "error": str(f"Connexion Wi-Fi Windows échouée : {e}")[:160],
                "code": "wifi_windows_failed",
                "ssid": safe,
                "backend": "windows",
            }
            if warning:
                data["warning"] = _warn(warning)
            return data

    if backend == "sim":
        return _sim_wifi_connect(safe, password, force, warning=warning)
    return gc.err(
        "Backend Wi-Fi indisponible — matériel Windows (netsh) requis",
        code="backend_unavailable",
        ssid=safe,
    )


def _sim_wifi_disconnect(force=False, warning=None):
    state = _load_sim()
    was_connected = bool(state.get("connected"))
    previous_ssid = state.get("ssid")
    state.update({"connected": False, "ssid": None, "signal": None, "state": "disconnected", "password_set": False})
    _save_sim(state)
    data = {
        "backend": "sim",
        "connected": False,
        "state": "disconnected",
        "previous_ssid": previous_ssid,
        "was_connected": was_connected,
    }
    if warning:
        data["warning"] = _warn(warning)
    elif force:
        data["warning"] = "Déconnexion Wi-Fi forcée par l'utilisateur."
    return gc.ok(**data)


def wifi_disconnect(force=False, confirm_token=None):
    """Deconnecte la carte Wi-Fi."""
    backend = _select_backend()
    warning = "Déconnexion Wi-Fi forcée par l'utilisateur." if force else None
    if force:
        try:
            from core.confirm_tokens import require_token
        except Exception:
            try:
                from confirm_tokens import require_token
            except Exception:
                require_token = None
        if require_token is not None:
            denied = require_token(confirm_token, "wifi_force", "disconnect")
            if denied:
                return denied
    want_windows = backend == "windows" or (
        platform.system().lower() == "windows"
        and os.environ.get("GAIA_NET_BACKEND", "").strip().lower() not in ("sim", "simulation")
    )
    if want_windows:
        if not _netsh_available():
            return {
                "ok": False,
                "error": "netsh indisponible — pas de fallback SIM sur Windows",
                "code": "wifi_windows_unavailable",
                "backend": "windows",
            }
        try:
            out, err, code = _run(["netsh", "wlan", "disconnect"], timeout=10)
            if code != 0:
                raise RuntimeError((err or out or "disconnect failed")[:200])
            data = {"backend": "windows", "connected": False, "detail": (out or "déconnexion envoyée").strip()[:200]}
            if warning:
                data["warning"] = warning
            return gc.ok(**data)
        except Exception as e:
            data = {
                "ok": False,
                "error": str(f"Déconnexion Wi-Fi Windows échouée : {e}")[:160],
                "code": "wifi_windows_failed",
                "backend": "windows",
            }
            if warning:
                data["warning"] = warning
            return data
    if backend == "sim":
        return _sim_wifi_disconnect(force=force, warning=warning)
    return gc.err(
        "Backend Wi-Fi indisponible — matériel Windows (netsh) requis",
        code="backend_unavailable",
    )


# ---------------------------------------------------------------------------
# Compat Bluetooth: implementation reelle dans modules/bluetooth_devices.py
# ---------------------------------------------------------------------------
def bluetooth_devices():
    try:
        import bluetooth_devices as bt

        return bt.bluetooth_devices()
    except Exception as e:
        return gc.err(f"bluetooth_devices indisponible: {e}")


# ---------------------------------------------------------------------------
# Appareils CONNECTES au reseau local (detection d'intrusion)
# ---------------------------------------------------------------------------
def connected_devices():
    """Appareils reellement connectes au LAN (IP + MAC + nom si resolu)."""
    devs = []
    if _select_backend() != "windows":
        return devs
    _run(["netsh", "wlan", "show", "interfaces"], timeout=5)
    out, _, _ = _run(["arp", "-a"], timeout=5)
    rx = re.compile(r"^\s*(\d{1,3}(?:\.\d{1,3}){3})\s+([0-9a-fA-F]{2}(?:[-:][0-9a-fA-F]{2}){5})")
    seen = set()
    for raw in out.replace("\r\n", "\n").split("\n"):
        m = rx.match(raw)
        if not m:
            continue
        ip, mac = m.group(1), _normalize_mac(m.group(2))
        if mac in ("ff:ff:ff:ff:ff:ff", "00:00:00:00:00:00") or mac in seen:
            continue
        seen.add(mac)
        devs.append({"ip": ip, "mac": mac.upper(), "name": "", "type": "dynamic"})
    return devs


# ---------------------------------------------------------------------------
# Whitelist de confiance (KNOWN)
# ---------------------------------------------------------------------------
def _load_known():
    try:
        raw = json.loads(KNOWN_CFG.read_text(encoding="utf-8"))
        return {_normalize_mac(m).upper() for m in raw.get("macs", []) if _is_mac(m)}
    except Exception:
        return set()


def _save_known(macs):
    try:
        KNOWN_CFG.parent.mkdir(parents=True, exist_ok=True)
        with _lock:
            KNOWN_CFG.write_text(json.dumps({"macs": sorted(macs)}, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


def is_known(mac):
    if not _is_mac(mac):
        return False
    return _normalize_mac(mac).upper() in _load_known()


def mark_known(mac):
    """Ajoute un MAC a la whitelist de confiance (action user uniquement)."""
    if not _is_mac(mac):
        return gc.err("MAC invalide", code="invalid_mac")
    clean = _normalize_mac(mac).upper()
    known = _load_known()
    known.add(clean)
    _save_known(known)
    return gc.ok(mac=clean, known_total=len(known))


# ---------------------------------------------------------------------------
# Scan INTRUSIF : connectes vs connus -> inconnus
# ---------------------------------------------------------------------------
def intrusions():
    """Compare les appareils connectes a la whitelist."""
    connected = connected_devices()
    known = _load_known()
    unknown = [d for d in connected if d["mac"] not in known]
    return gc.ok(
        backend=_select_backend(),
        offline=True,
        intrusive=True,
        total_connected=len(connected),
        known_count=len(known),
        unknown_count=len(unknown),
        connected=connected,
        intrusions=unknown,
    )


# ---------------------------------------------------------------------------
# Scan global (historique, non intrusif)
# ---------------------------------------------------------------------------
def scan():
    return gc.ok(wifi=wifi_scan(), bluetooth=bluetooth_devices())


# ---------------------------------------------------------------------------
# Identification d'un peripherique connecte (offline, Trust=0)
# ---------------------------------------------------------------------------
_OUI = {
    "AC:BC:BC": "Apple",
    "F0:18:98": "Apple",
    "3C:22:FB": "Apple",
    "A4:83:E7": "Apple",
    "DC:A9:04": "Apple",
    "F8:4D:AC": "Apple",
    "00:16:6F": "Samsung",
    "8C:B1:6C": "Samsung",
    "CC:08:FB": "Samsung",
    "D0:59:E4": "Samsung",
    "50:EC:50": "Samsung",
    "40:4E:36": "Samsung",
    "9C:B6:D0": "Xiaomi",
    "34:CE:00": "Xiaomi",
    "64:09:80": "Xiaomi",
    "F8:A0:3D": "Xiaomi",
    "B0:25:AA": "Xiaomi",
    "80:EA:07": "Xiaomi",
    "AC:64:DD": "Huawei",
    "FC:AA:14": "Huawei",
    "C4:0B:CB": "Huawei",
    "28:6E:D4": "Huawei",
    "50:FD:8C": "Huawei",
    "7C:34:52": "Huawei",
    "98:5F:D3": "Microsoft",
    "D0:04:01": "Microsoft",
    "48:8F:4C": "Microsoft",
    "B0:59:47": "Microsoft",
    "3C:83:75": "Microsoft",
    "60:45:BD": "Microsoft",
    "B8:27:EB": "Raspberry Pi",
    "DC:A6:32": "Raspberry Pi",
    "00:1A:79": "Netgear",
    "EC:71:DB": "Netgear",
    "10:0C:6B": "Netgear",
    "E4:F4:C6": "Google",
    "F4:F5:DB": "Google",
    "3C:5A:B4": "Google Nest",
    "00:1B:63": "Apple AirPort",
    "7C:C5:AC": "TP-Link",
    "50:C7:BF": "TP-Link",
    "A0:63:91": "TP-Link",
    "14:CF:92": "Asus",
    "AC:9E:17": "Asus",
    "6C:B0:CE": "Sonos",
    "94:9F:3E": "Sonos",
    "5C:AA:FD": "Sonos",
    "60:38:E0": "Amazon",
    "68:37:E9": "Amazon",
    "74:C2:46": "Amazon",
    "18:B4:30": "Google Home",
    "F4:CA:E5": "Google",
    "00:0C:29": "VMware",
    "00:50:56": "VMware",
    "08:00:27": "VirtualBox",
}


def _oui_vendor(mac):
    if not mac:
        return None
    m = mac.upper().replace("-", ":")
    prefix3 = ":".join(m.split(":")[:3])
    return _OUI.get(prefix3)


def identify_device(ip):
    """Interroge un appareil (IP): hostname + MAC + fabricant (OUI local)."""
    if not _IP_RE.match(ip or ""):
        return gc.err("IP invalide", code="invalid_ip")

    mac = None
    if _select_backend() == "windows":
        out, _, _ = _run(["arp", "-a", ip], timeout=5)
        for line in out.splitlines():
            parts = line.split()
            if len(parts) >= 2 and _MAC_RE.match(parts[1]):
                mac = _normalize_mac(parts[1]).upper()
                break

    host = None
    if _select_backend() == "windows":
        nb, _, _ = _run(["nbtstat", "-A", ip], timeout=6)
        for line in nb.splitlines():
            s = line.strip()
            if not s or s.startswith("(") or "ordinateur" in s.lower() or "adapter" in s.lower():
                continue
            m = re.match(r"^<([^>]+)>", s)
            if m:
                host = m.group(1)
                break
        if not host:
            pa, _, _ = _run(["ping", "-a", "-n", "1", "-w", "500", ip], timeout=6)
            for line in pa.splitlines():
                if "Ping" in line and "[" in line:
                    try:
                        host = line.split("[")[0].split("Ping", 1)[1].strip()
                    except Exception:
                        pass

    return gc.ok(ip=ip, mac=mac, hostname=host, vendor=_oui_vendor(mac), known=is_known(mac) if mac else False)
