"""Backend Bluetooth Gaia: simulation VM et Windows defensif.

Contrat Gaia: gc.ok/gc.err, jamais de liste nue pour les APIs publiques.
Trust=0: adresse Bluetooth validee par regex, commandes Windows fixes.
"""
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CORE = ROOT / "core"
for _p in (ROOT, CORE, HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import gaia_common as gc

_BT_ADDR_RE = re.compile(r"^([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}$")
_BT_ADDR_ANY_RE = re.compile(r"([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}")
_HEX12_RE = re.compile(r"([0-9A-Fa-f]{12})")
_lock = threading.Lock()

_DEFAULT_DEVICES = [
    {
        "addr": "11:22:33:44:55:01",
        "name": "Gaia-BT-Speaker",
        "type": "audio",
        "rssi": -42,
        "paired": True,
        "connected": False,
        "sync_supported": True,
    },
    {
        "addr": "65:65:00:aa:bb:cc",
        "name": "Verret-TV-65",
        "type": "display",
        "rssi": -48,
        "paired": False,
        "connected": False,
        "sync_supported": True,
        "notes": "Ecran 65 pouces Verret",
    },
    {
        "addr": "11:22:33:44:55:02",
        "name": "AirPods Pro",
        "type": "audio",
        "rssi": -55,
        "paired": False,
        "connected": False,
        "sync_supported": True,
    },
    {
        "addr": "11:22:33:44:55:03",
        "name": "MX Master 3",
        "type": "input",
        "rssi": -60,
        "paired": False,
        "connected": False,
        "sync_supported": False,
    },
    {
        "addr": "11:22:33:44:55:04",
        "name": "Galaxy Buds",
        "type": "audio",
        "rssi": -68,
        "paired": False,
        "connected": False,
        "sync_supported": True,
    },
    {
        "addr": "11:22:33:44:55:05",
        "name": "Mi Band 7",
        "type": "wearable",
        "rssi": -72,
        "paired": False,
        "connected": False,
        "sync_supported": True,
    },
]


def _gaia_base():
    env_base = os.environ.get("GAIA_BASE")
    if env_base:
        return Path(env_base).expanduser().resolve()
    cfg_base = gc.cfg("base", None)
    base = Path(cfg_base).expanduser() if cfg_base else getattr(gc, "GAIA_BASE", ROOT)
    try:
        base = Path(base).resolve()
    except Exception:
        base = ROOT
    if os.name != "nt" and not (base / "config").exists() and (ROOT / "state").exists():
        return ROOT
    return base


GAIA_BASE = _gaia_base()
STATE_DIR = GAIA_BASE / "state"
BT_SIM = STATE_DIR / "bluetooth_sim.json"


def _run(cmd, timeout=8):
    try:
        p = subprocess.run(
            cmd,
            shell=False,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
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


def _normalize_addr(addr):
    return (addr or "").strip().replace("-", ":").upper()


def _valid_addr(addr):
    return bool(_BT_ADDR_RE.match(addr or ""))


def _now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _powershell_available():
    return bool(shutil.which("powershell") or shutil.which("pwsh"))


def _ps_exe():
    return shutil.which("powershell") or shutil.which("pwsh") or "powershell"


def _select_backend():
    forced = os.environ.get("GAIA_BT_BACKEND", os.environ.get("GAIA_NET_BACKEND", "")).strip().lower()
    if forced in ("sim", "simulation"):
        return "sim"
    if forced in ("windows", "win"):
        return "windows" if platform.system().lower() == "windows" and _powershell_available() else "sim"
    return "windows" if platform.system().lower() == "windows" and _powershell_available() else "sim"


def bluetooth_backend():
    """Retourne le backend Bluetooth actif ('sim' ou 'windows')."""
    return _select_backend()


def _default_state():
    return {"powered": True, "discoverable": False, "devices": [dict(d) for d in _DEFAULT_DEVICES], "connected": None}


def _merge_device(base, extra):
    merged = dict(base)
    merged.update({k: v for k, v in extra.items() if v is not None})
    if "addr" in merged:
        merged["addr"] = _normalize_addr(merged["addr"])
    merged.setdefault("name", merged.get("addr", "Unknown Bluetooth"))
    merged.setdefault("type", "unknown")
    merged.setdefault("paired", False)
    merged.setdefault("connected", False)
    merged.setdefault("sync_supported", False)
    return merged


def _state_devices(raw):
    devices = {}
    for dev in raw.get("devices", []) if isinstance(raw.get("devices"), list) else []:
        if isinstance(dev, dict) and _valid_addr(dev.get("addr")):
            devices[_normalize_addr(dev["addr"])] = _merge_device({}, dev)

    # Migration de l'ancien format untracked: discovered[] + paired{}.
    for dev in raw.get("discovered", []) if isinstance(raw.get("discovered"), list) else []:
        if isinstance(dev, dict) and _valid_addr(dev.get("addr")):
            addr = _normalize_addr(dev["addr"])
            devices[addr] = _merge_device(devices.get(addr, {}), dev)
    paired = raw.get("paired", {})
    if isinstance(paired, dict):
        for addr, dev in paired.items():
            if isinstance(dev, dict):
                dev = dict(dev)
                dev.setdefault("addr", addr)
            else:
                dev = {"addr": addr}
            if _valid_addr(dev.get("addr")):
                clean = _normalize_addr(dev["addr"])
                dev["paired"] = True
                devices[clean] = _merge_device(devices.get(clean, {}), dev)

    if not devices:
        for dev in _DEFAULT_DEVICES:
            devices[_normalize_addr(dev["addr"])] = _merge_device({}, dev)
    return list(devices.values())


def _load_state():
    state = _default_state()
    try:
        if BT_SIM.exists():
            raw = json.loads(BT_SIM.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                state.update({k: v for k, v in raw.items() if k not in ("devices", "discovered", "paired")})
                state["devices"] = _state_devices(raw)
    except Exception:
        pass
    if not isinstance(state.get("devices"), list) or not state["devices"]:
        state["devices"] = [dict(d) for d in _DEFAULT_DEVICES]
    connected = [d["addr"] for d in state["devices"] if d.get("connected")]
    state["connected"] = connected[0] if connected else None
    return state


def _save_state(state):
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    state["devices"] = sorted(state.get("devices", []), key=lambda d: (d.get("name", ""), d.get("addr", "")))
    connected = [d["addr"] for d in state["devices"] if d.get("connected")]
    state["connected"] = connected[0] if connected else None
    with _lock:
        BT_SIM.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def _find_device(state, addr):
    clean = _normalize_addr(addr)
    for dev in state.get("devices", []):
        if _normalize_addr(dev.get("addr")) == clean:
            return dev
    return None


def _public_device(dev):
    return {
        "addr": _normalize_addr(dev.get("addr")),
        "name": dev.get("name") or "Unknown Bluetooth",
        "type": dev.get("type", "unknown"),
        "rssi": dev.get("rssi"),
        "paired": bool(dev.get("paired")),
        "connected": bool(dev.get("connected")),
        "sync_supported": bool(dev.get("sync_supported")),
        **({"last_sync": dev.get("last_sync")} if dev.get("last_sync") else {}),
    }


def _windows_scan_devices():
    command = (
        "Get-PnpDevice -Class Bluetooth -PresentOnly | "
        "Select-Object FriendlyName,InstanceId,Status | ConvertTo-Json -Depth 2"
    )
    out, err, code = _run([_ps_exe(), "-NoProfile", "-Command", command], timeout=10)
    if code != 0:
        raise RuntimeError((err or out or "Get-PnpDevice failed")[:200])
    try:
        data = json.loads(out) if out.strip() else []
    except Exception as e:
        raise RuntimeError(f"PowerShell JSON illisible: {e}")
    if isinstance(data, dict):
        data = [data]
    devices = []
    for item in data:
        name = (item.get("FriendlyName") or "").strip()
        inst = item.get("InstanceId") or ""
        m = _HEX12_RE.search(inst.replace("_", "").replace("-", ""))
        addr = ":".join(re.findall("..", m.group(1).upper())) if m else None
        if not name:
            continue
        devices.append(
            {
                "addr": addr or "00:00:00:00:00:00",
                "name": name,
                "type": "bluetooth",
                "rssi": None,
                "paired": "OK" in (item.get("Status") or ""),
                "connected": False,
                "sync_supported": False,
            }
        )
    return devices


def _sim_scan(warning=None):
    state = _load_state()
    devices = [_public_device(d) for d in state.get("devices", [])]
    data = {"backend": "sim", "devices": devices, "count": len(devices)}
    if warning:
        data["warning"] = _warn(warning)
    return gc.ok(**data)


def bt_scan():
    """Scan Bluetooth : liste les appareils visibles (SIM ou Windows)."""
    backend = _select_backend()
    if backend == "windows":
        try:
            devices = [_public_device(d) for d in _windows_scan_devices()]
            return gc.ok(backend="windows", devices=devices, count=len(devices))
        except Exception as e:
            return _sim_scan(warning=f"Backend Windows Bluetooth indisponible, bascule simulation: {e}")
    return _sim_scan()


def bluetooth_devices():
    """Compat: expose les peripheriques avec addr/pair/connect/sync."""
    return bt_scan()


def bt_status():
    """Etat Bluetooth : powered, connected, paired_count, backend."""
    backend = _select_backend()
    warning = None
    if backend == "windows":
        try:
            devices = _windows_scan_devices()
            paired_count = sum(1 for d in devices if d.get("paired"))
            return gc.ok(
                backend="windows",
                powered=True,
                connected=False,
                connected_devices=[],
                paired_count=paired_count,
            )
        except Exception as e:
            backend = "sim"
            warning = f"Backend Windows Bluetooth indisponible, bascule simulation: {e}"

    state = _load_state()
    connected = [_public_device(d) for d in state.get("devices", []) if d.get("connected")]
    paired_count = sum(1 for d in state.get("devices", []) if d.get("paired"))
    data = {
        "backend": backend,
        "powered": bool(state.get("powered", True)),
        "connected": bool(connected),
        "connected_devices": connected,
        "paired_count": paired_count,
    }
    if warning:
        data["warning"] = _warn(warning)
    return gc.ok(**data)


def _ensure_addr(addr):
    clean = _normalize_addr(addr)
    if not _valid_addr(clean):
        return None
    return clean


def _coerce_addr(addr=None, address=None, device=None, name=None):
    """Resout une adresse MAC ; accepte aussi un nom friendly (ex. Verret-TV-65)."""
    name_candidates = []
    for value in (addr, address, device, name):
        if isinstance(value, dict):
            mac = value.get("addr") or value.get("address")
            if mac:
                clean = _ensure_addr(str(mac))
                if clean:
                    return clean
            value = value.get("device") or value.get("name")
        text = str(value or "").strip()
        if not text:
            continue
        match = _BT_ADDR_ANY_RE.search(text)
        if match:
            return _ensure_addr(match.group(0))
        clean = _ensure_addr(text)
        if clean:
            return clean
        name_candidates.append(text)
    if name_candidates:
        state = _load_state()
        for needle in name_candidates:
            nlow = needle.lower()
            for dev in state.get("devices", []):
                dname = (dev.get("name") or "").lower()
                if dname == nlow or (nlow and nlow in dname):
                    return _normalize_addr(dev.get("addr"))
    return None


def _unknown_device(addr):
    return {
        "addr": addr,
        "name": f"Bluetooth-{addr[-5:].replace(':', '')}",
        "type": "unknown",
        "rssi": None,
        "paired": False,
        "connected": False,
        "sync_supported": False,
    }


def _windows_action_warning():
    return "Backend Windows Bluetooth limite; action degradee en simulation locale."


def _maybe_windows_warning():
    return _windows_action_warning() if _select_backend() == "windows" else None


def _require_bt_force_token(confirm_token, resource_id: str):
    """Trust=0: force BT exige un jeton émis après Oui UI."""
    try:
        from core.confirm_tokens import require_token
    except Exception:
        try:
            from confirm_tokens import require_token
        except Exception:
            return None
    return require_token(confirm_token, "bt_force", resource_id or "")


def bt_pair(addr=None, force=False, address=None, device=None, name=None, confirm_token=None):
    """Appaire un appareil Bluetooth. force=True exige jeton Trust=0."""
    clean = _coerce_addr(addr, address=address, device=device, name=name)
    if not clean:
        return gc.err("Adresse Bluetooth invalide", code="invalid_bt_addr")
    if force:
        denied = _require_bt_force_token(confirm_token, clean)
        if denied:
            return denied
    warning = _maybe_windows_warning()
    state = _load_state()
    dev = _find_device(state, clean)
    if not dev:
        msg = f"Appareil Bluetooth {clean} non decouvert; confirmation requise."
        if not force:
            return _confirm_required(msg, addr=clean, backend=_select_backend())
        warning = f"{warning + ' ' if warning else ''}{msg}"
        dev = _unknown_device(clean)
        state.setdefault("devices", []).append(dev)
    elif dev.get("paired"):
        msg = f"Appareil Bluetooth {clean} deja appaire; confirmation requise pour forcer."
        if not force:
            return _confirm_required(msg, addr=clean, backend=_select_backend())
        warning = f"{warning + ' ' if warning else ''}{msg}"

    dev["paired"] = True
    _save_state(state)
    data = {"backend": "sim" if warning else _select_backend(), "device": _public_device(dev)}
    if warning:
        data["warning"] = _warn(warning)
    return gc.ok(**data)


def bt_sync(addr=None, force=False, address=None, device=None, name=None, confirm_token=None):
    """Synchronise un appareil Bluetooth appaire. force=True exige jeton Trust=0."""
    clean = _coerce_addr(addr, address=address, device=device, name=name)
    if not clean:
        return gc.err("Adresse Bluetooth invalide", code="invalid_bt_addr")
    if force:
        denied = _require_bt_force_token(confirm_token, clean)
        if denied:
            return denied
    warning = _maybe_windows_warning()
    state = _load_state()
    dev = _find_device(state, clean)
    if not dev:
        msg = f"Appareil Bluetooth {clean} non decouvert; synchronisation a confirmer."
        if not force:
            return _confirm_required(msg, addr=clean, backend=_select_backend())
        warning = f"{warning + ' ' if warning else ''}{msg}"
        dev = _unknown_device(clean)
        state.setdefault("devices", []).append(dev)
    if not dev.get("paired"):
        msg = f"Appareil Bluetooth {clean} non appaire; synchronisation a confirmer."
        if not force:
            return _confirm_required(msg, addr=clean, backend=_select_backend())
        warning = f"{warning + ' ' if warning else ''}{msg}"
        dev["paired"] = True
    if not dev.get("sync_supported"):
        msg = f"Appareil Bluetooth {clean} sans support sync declare; forçage requis."
        if not force:
            return _confirm_required(msg, addr=clean, backend=_select_backend())
        warning = f"{warning + ' ' if warning else ''}{msg}"

    dev["last_sync"] = _now()
    _save_state(state)
    data = {"backend": "sim" if warning else _select_backend(), "device": _public_device(dev), "synced": True}
    if warning:
        data["warning"] = _warn(warning)
    return gc.ok(**data)


def bt_connect(addr=None, force=False, address=None, device=None, name=None, confirm_token=None):
    """Connecte un appareil Bluetooth. force=True exige jeton Trust=0."""
    clean = _coerce_addr(addr, address=address, device=device, name=name)
    if not clean:
        return gc.err("Adresse Bluetooth invalide", code="invalid_bt_addr")
    if force:
        denied = _require_bt_force_token(confirm_token, clean)
        if denied:
            return denied
    warning = _maybe_windows_warning()
    state = _load_state()
    dev = _find_device(state, clean)
    if not dev:
        msg = f"Appareil Bluetooth {clean} non decouvert; connexion a confirmer."
        if not force:
            return _confirm_required(msg, addr=clean, backend=_select_backend())
        warning = f"{warning + ' ' if warning else ''}{msg}"
        dev = _unknown_device(clean)
        state.setdefault("devices", []).append(dev)
    if not dev.get("paired"):
        msg = f"Appareil Bluetooth {clean} non appaire; connexion a confirmer."
        if not force:
            return _confirm_required(msg, addr=clean, backend=_select_backend())
        warning = f"{warning + ' ' if warning else ''}{msg}"
        dev["paired"] = True

    dev["connected"] = True
    _save_state(state)
    data = {"backend": "sim" if warning else _select_backend(), "device": _public_device(dev), "connected": True}
    if warning:
        data["warning"] = _warn(warning)
    return gc.ok(**data)


def bt_disconnect(addr=None, force=False, address=None, device=None, name=None, confirm_token=None):
    """Deconnecte un (ou tous les) appareil(s) Bluetooth. force=True exige jeton Trust=0."""
    warning = _maybe_windows_warning()
    state = _load_state()
    targets = []
    has_target = any(v is not None for v in (addr, address, device, name))
    resource_id = "all"
    if has_target:
        clean = _coerce_addr(addr, address=address, device=device, name=name)
        if not clean:
            return gc.err("Adresse Bluetooth invalide", code="invalid_bt_addr")
        resource_id = clean
        if force:
            denied = _require_bt_force_token(confirm_token, resource_id)
            if denied:
                return denied
        dev = _find_device(state, clean)
        if not dev:
            msg = f"Appareil Bluetooth {clean} non decouvert; deconnexion a confirmer."
            if not force:
                return _confirm_required(msg, addr=clean, backend=_select_backend())
            warning = f"{warning + ' ' if warning else ''}{msg}"
            dev = _unknown_device(clean)
            state.setdefault("devices", []).append(dev)
        targets = [dev]
    else:
        if force:
            denied = _require_bt_force_token(confirm_token, "all")
            if denied:
                return denied
        targets = [d for d in state.get("devices", []) if d.get("connected")]
        if not targets and not force:
            return _confirm_required(
                "Aucun appareil Bluetooth connecte; deconnexion forcee a confirmer.",
                backend=_select_backend(),
            )

    for dev in targets:
        dev["connected"] = False
    _save_state(state)
    data = {
        "backend": "sim" if warning else _select_backend(),
        "connected": False,
        "disconnected": [_public_device(d) for d in targets],
        "count": len(targets),
    }
    if warning:
        data["warning"] = _warn(warning)
    elif force:
        data["warning"] = "Deconnexion Bluetooth forcee par l'utilisateur."
    return gc.ok(**data)
