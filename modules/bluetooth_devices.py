"""Bluetooth Gaia — scan / pair / connect / sync.

Backends :
  - SIMULATION (GAIA_NET_SIM=1 ou auto hors bluez/Windows) :
    appareils fictifs + etat persiste dans state/bluetooth_sim.json
  - Linux : bluetoothctl (BlueZ) si disponible
  - Windows : PowerShell Get-PnpDevice / bt-outils basiques

Trust=0 : force=True exige confirmed=True, sinon needs_confirm + warning.
Norme : gaia_common ok()/err() + log_event.
"""
import os
import re
import sys
import json
import shutil
import subprocess
import threading
from pathlib import Path

try:
    import bootstrap  # noqa: F401
except Exception:
    pass

try:
    import gaia_common as gc
except Exception:
    gc = None

_REPO_ROOT = Path(__file__).resolve().parent.parent
_STATE_DIR = _REPO_ROOT / "state"
_BT_SIM_PATH = _STATE_DIR / "bluetooth_sim.json"
_lock = threading.Lock()
_ADDR_RE = re.compile(r"^([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}$")

_FORCE_WARN = (
    "Forçage Bluetooth : contournement des garde-fous (appareil non scanné, "
    "déjà appairé, ou sync non supportée). Confirmation utilisateur requise."
)

_SIM_CATALOG = [
    {"addr": "11:22:33:44:55:01", "name": "Gaia-BT-Speaker", "type": "audio",
     "rssi": -42, "sync_supported": True},
    {"addr": "11:22:33:44:55:02", "name": "AirPods Pro", "type": "audio",
     "rssi": -55, "sync_supported": True},
    {"addr": "11:22:33:44:55:03", "name": "MX Master 3", "type": "input",
     "rssi": -60, "sync_supported": False},
    {"addr": "11:22:33:44:55:04", "name": "Galaxy Buds", "type": "audio",
     "rssi": -68, "sync_supported": True},
    {"addr": "11:22:33:44:55:05", "name": "Mi Band 7", "type": "wearable",
     "rssi": -72, "sync_supported": True},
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
            gc.log_event("bluetooth_devices", text, kind=kind)
        except Exception:
            pass


def _run(cmd, timeout=10):
    try:
        if isinstance(cmd, str):
            p = subprocess.run(cmd, shell=True, capture_output=True,
                               encoding="utf-8", errors="replace", timeout=timeout)
        else:
            p = subprocess.run(cmd, capture_output=True,
                               encoding="utf-8", errors="replace", timeout=timeout)
        return (p.stdout or "") + (p.stderr or "")
    except Exception:
        return ""


def _normalize_addr(addr):
    return (addr or "").strip().replace("-", ":").upper()


def _is_addr(addr):
    return bool(_ADDR_RE.match(addr or ""))


def _bluez_available():
    return bool(shutil.which("bluetoothctl"))


def use_simulation():
    env = (os.environ.get("GAIA_NET_SIM") or "").strip().lower()
    if env in ("1", "true", "yes", "on"):
        return True
    if env in ("0", "false", "no", "off"):
        # force reel : bluez ou Windows
        if _bluez_available() or sys.platform.startswith("win"):
            return False
        return True  # pas de stack BT -> sim quand meme
    if sys.platform.startswith("win"):
        return False
    if _bluez_available():
        return False
    return True


def backend_name():
    if use_simulation():
        return "simulation"
    if _bluez_available():
        return "bluez"
    if sys.platform.startswith("win"):
        return "windows"
    return "simulation"


def _force_gate(force, confirmed, action):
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
# Persistance SIM
# ---------------------------------------------------------------------------
def _default_bt_sim():
    return {
        "powered": True,
        "discoverable": False,
        "paired": {},  # vide au boot — pair via bt_pair après scan
        "discovered": [],
        "connected": None,  # addr or None
    }


def _load_bt_sim():
    try:
        if _BT_SIM_PATH.exists():
            data = json.loads(_BT_SIM_PATH.read_text(encoding="utf-8"))
            base = _default_bt_sim()
            for k in ("powered", "discoverable", "connected", "discovered"):
                if k in data:
                    base[k] = data[k]
            if isinstance(data.get("paired"), dict):
                base["paired"] = data["paired"]
            return base
    except Exception:
        pass
    return _default_bt_sim()


def _save_bt_sim(state):
    try:
        _STATE_DIR.mkdir(parents=True, exist_ok=True)
        with _lock:
            _BT_SIM_PATH.write_text(
                json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


def _catalog_by_addr(addr):
    a = _normalize_addr(addr)
    for d in _SIM_CATALOG:
        if d["addr"] == a:
            return dict(d)
    return None


# ---------------------------------------------------------------------------
# Status / scan / devices
# ---------------------------------------------------------------------------
def bt_status():
    """Etat adaptateur Bluetooth."""
    if use_simulation():
        st = _load_bt_sim()
        return _ok(
            powered=bool(st.get("powered")),
            discoverable=bool(st.get("discoverable")),
            connected=st.get("connected"),
            paired_count=len(st.get("paired") or {}),
            backend="simulation",
        )
    if _bluez_available():
        out = _run(["bluetoothctl", "show"], timeout=5)
        powered = "Powered: yes" in out
        disc = "Discoverable: yes" in out
        return _ok(powered=powered, discoverable=disc, backend="bluez",
                   detail=out[:300])
    # Windows
    out = _run(
        'powershell -NoProfile -Command '
        '"Get-PnpDevice -Class Bluetooth | Select-Object Status,FriendlyName | '
        'ConvertTo-Json -Compress"',
        timeout=8,
    )
    powered = "OK" in out or "ok" in out.lower()
    return _ok(powered=powered, backend="windows", detail=out[:300])


def bt_scan():
    """Scan appareils a portee. En SIM remplit discovered depuis le catalogue."""
    if use_simulation():
        st = _load_bt_sim()
        paired_addrs = set((st.get("paired") or {}).keys())
        discovered = []
        for d in _SIM_CATALOG:
            if d["addr"] not in paired_addrs:
                discovered.append({
                    "addr": d["addr"], "name": d["name"], "type": d["type"],
                    "rssi": d["rssi"], "sync_supported": d["sync_supported"],
                    "paired": False, "connected": False,
                })
            else:
                # aussi visible en scan
                discovered.append({
                    "addr": d["addr"], "name": d["name"], "type": d["type"],
                    "rssi": d["rssi"], "sync_supported": d["sync_supported"],
                    "paired": True,
                    "connected": st.get("connected") == d["addr"],
                })
        st["discovered"] = discovered
        _save_bt_sim(st)
        _log(f"bt_scan sim n={len(discovered)}")
        return _ok(devices=discovered, backend="simulation", count=len(discovered))

    if _bluez_available():
        _run(["bluetoothctl", "scan", "on"], timeout=3)
        out = _run(["bluetoothctl", "devices"], timeout=5)
        devices = []
        for line in out.splitlines():
            # Device AA:BB:CC:DD:EE:FF Name
            m = re.match(r"Device\s+([0-9A-Fa-f:]{17})\s+(.*)$", line.strip())
            if m:
                devices.append({
                    "addr": _normalize_addr(m.group(1)),
                    "name": m.group(2).strip() or m.group(1),
                    "paired": False, "connected": False, "type": "unknown",
                })
        _log(f"bt_scan bluez n={len(devices)}")
        return _ok(devices=devices, backend="bluez", count=len(devices))

    # Windows : PresentOnly
    out = _run(
        'powershell -NoProfile -Command '
        '"Get-PnpDevice -Class Bluetooth -PresentOnly | '
        'Select-Object FriendlyName,InstanceId | ConvertTo-Json -Compress"',
        timeout=8,
    )
    devices = []
    # parsing soft
    for m in re.finditer(r'"FriendlyName"\s*:\s*"([^"]+)"', out):
        name = m.group(1)
        devices.append({
            "addr": f"WIN-{abs(hash(name)) % 10**8:08X}",
            "name": name, "paired": True, "connected": False, "type": "unknown",
        })
    return _ok(devices=devices, backend="windows", count=len(devices))


def bt_devices():
    """Liste paired + discovered (etat courant)."""
    if use_simulation():
        st = _load_bt_sim()
        paired = []
        for addr, d in (st.get("paired") or {}).items():
            paired.append({
                "addr": addr,
                "name": d.get("name", addr),
                "type": d.get("type", "unknown"),
                "connected": bool(d.get("connected")) or st.get("connected") == addr,
                "sync_supported": bool(d.get("sync_supported")),
                "last_sync": d.get("last_sync"),
                "paired": True,
            })
        discovered = list(st.get("discovered") or [])
        return _ok(paired=paired, discovered=discovered, backend="simulation",
                   connected=st.get("connected"))

    scan = bt_scan()
    devices = scan.get("devices") or []
    # bluez paired
    paired = []
    if _bluez_available():
        out = _run(["bluetoothctl", "paired-devices"], timeout=5)
        for line in out.splitlines():
            m = re.match(r"Device\s+([0-9A-Fa-f:]{17})\s+(.*)$", line.strip())
            if m:
                paired.append({
                    "addr": _normalize_addr(m.group(1)),
                    "name": m.group(2).strip(),
                    "paired": True, "connected": False, "type": "unknown",
                })
    return _ok(paired=paired, discovered=devices, backend=backend_name())


# ---------------------------------------------------------------------------
# Pair / unpair / connect / disconnect / sync
# ---------------------------------------------------------------------------
def bt_pair(addr, force=False, confirmed=False):
    gate = _force_gate(force, confirmed, "bt_pair")
    if gate is not None:
        return gate
    addr = _normalize_addr(addr)
    if not _is_addr(addr) and not (force and addr.startswith("WIN-")):
        return _err("adresse Bluetooth invalide")

    if use_simulation():
        st = _load_bt_sim()
        cat = _catalog_by_addr(addr)
        if cat is None and not force:
            return _err("appareil non decouvert (scan d'abord ou force+confirm)",
                        code="not_found")
        if addr in (st.get("paired") or {}) and not force:
            return _err("deja appairé", code="already_paired", addr=addr)
        info = cat or {
            "addr": addr, "name": f"Forced-{addr[-5:]}", "type": "unknown",
            "sync_supported": False,
        }
        st.setdefault("paired", {})[addr] = {
            "addr": addr, "name": info["name"], "type": info.get("type", "unknown"),
            "connected": False, "sync_supported": bool(info.get("sync_supported")),
            "last_sync": None,
        }
        _save_bt_sim(st)
        _log(f"bt_pair sim {addr} force={force}")
        out = _ok(addr=addr, name=info["name"], paired=True, backend="simulation")
        if force:
            out["warning"] = _FORCE_WARN
            out["forced"] = True
        return out

    if _bluez_available():
        out = _run(["bluetoothctl", "pair", addr], timeout=20)
        ok_pair = "successful" in out.lower() or "paired" in out.lower() or force
        if not ok_pair:
            return _err("echec appairage bluez", detail=out[:200])
        res = _ok(addr=addr, paired=True, backend="bluez", detail=out[:200])
        if force:
            res["warning"] = _FORCE_WARN
            res["forced"] = True
        return res

    # Windows : pas d'API fiable sans WinRT — documente + sim soft
    if force:
        return _ok(addr=addr, paired=True, backend="windows", forced=True,
                   warning=_FORCE_WARN,
                   detail="Windows: appairage UI requis; force marque localement")
    return _err("appairage Windows non automatise (utilisez force+confirm ou UI OS)")


def bt_unpair(addr, force=False, confirmed=False):
    gate = _force_gate(force, confirmed, "bt_unpair")
    if gate is not None:
        return gate
    addr = _normalize_addr(addr)

    if use_simulation():
        st = _load_bt_sim()
        if addr not in (st.get("paired") or {}):
            if not force:
                return _err("appareil non appairé", code="not_paired")
        st.get("paired", {}).pop(addr, None)
        if st.get("connected") == addr:
            st["connected"] = None
        _save_bt_sim(st)
        out = _ok(addr=addr, paired=False, backend="simulation")
        if force:
            out["warning"] = _FORCE_WARN
            out["forced"] = True
        return out

    if _bluez_available():
        out = _run(["bluetoothctl", "remove", addr], timeout=10)
        res = _ok(addr=addr, paired=False, backend="bluez", detail=out[:200])
        if force:
            res["warning"] = _FORCE_WARN
            res["forced"] = True
        return res

    if force:
        return _ok(addr=addr, paired=False, backend="windows", forced=True,
                   warning=_FORCE_WARN)
    return _err("unpair Windows non automatise")


def bt_connect(addr, force=False, confirmed=False):
    gate = _force_gate(force, confirmed, "bt_connect")
    if gate is not None:
        return gate
    addr = _normalize_addr(addr)

    if use_simulation():
        st = _load_bt_sim()
        if addr not in (st.get("paired") or {}):
            if not force:
                return _err("appairage requis avant connexion", code="not_paired")
            # force : auto-pair
            bt_pair(addr, force=True, confirmed=True)
            st = _load_bt_sim()
        for a, d in (st.get("paired") or {}).items():
            d["connected"] = (a == addr)
        st["connected"] = addr
        _save_bt_sim(st)
        name = (st["paired"].get(addr) or {}).get("name", addr)
        out = _ok(addr=addr, name=name, connected=True, backend="simulation")
        if force:
            out["warning"] = _FORCE_WARN
            out["forced"] = True
        return out

    if _bluez_available():
        out = _run(["bluetoothctl", "connect", addr], timeout=15)
        ok_c = "successful" in out.lower() or "connected" in out.lower() or force
        if not ok_c:
            return _err("echec connexion bluez", detail=out[:200])
        res = _ok(addr=addr, connected=True, backend="bluez", detail=out[:200])
        if force:
            res["warning"] = _FORCE_WARN
            res["forced"] = True
        return res

    if force:
        return _ok(addr=addr, connected=True, backend="windows", forced=True,
                   warning=_FORCE_WARN)
    return _err("connexion Windows non automatisee")


def bt_disconnect(addr=None, force=False, confirmed=False):
    gate = _force_gate(force, confirmed, "bt_disconnect")
    if gate is not None:
        return gate
    if addr:
        addr = _normalize_addr(addr)

    if use_simulation():
        st = _load_bt_sim()
        cur = st.get("connected")
        target = addr or cur
        if not target and not force:
            return _err("aucun appareil connecte", code="not_connected")
        if target and target in (st.get("paired") or {}):
            st["paired"][target]["connected"] = False
        if st.get("connected") == target or not addr:
            st["connected"] = None
        _save_bt_sim(st)
        out = _ok(addr=target, connected=False, backend="simulation")
        if force:
            out["warning"] = _FORCE_WARN
            out["forced"] = True
        return out

    if _bluez_available() and addr:
        out = _run(["bluetoothctl", "disconnect", addr], timeout=10)
        res = _ok(addr=addr, connected=False, backend="bluez", detail=out[:200])
        if force:
            res["warning"] = _FORCE_WARN
            res["forced"] = True
        return res

    if force:
        return _ok(addr=addr, connected=False, backend=backend_name(),
                   forced=True, warning=_FORCE_WARN)
    return _err("deconnexion non disponible sur ce backend")


def bt_sync(addr, force=False, confirmed=False):
    """Sync pour appareils supportes (audio/wearable)."""
    gate = _force_gate(force, confirmed, "bt_sync")
    if gate is not None:
        return gate
    addr = _normalize_addr(addr)

    if use_simulation():
        st = _load_bt_sim()
        d = (st.get("paired") or {}).get(addr)
        if d is None:
            if not force:
                return _err("appareil non appairé", code="not_paired")
            bt_pair(addr, force=True, confirmed=True)
            st = _load_bt_sim()
            d = (st.get("paired") or {}).get(addr) or {
                "name": addr, "sync_supported": False}
        if not d.get("sync_supported") and not force:
            return _err("sync non supportée pour cet appareil",
                        code="sync_unsupported", addr=addr, name=d.get("name"))
        # doit etre connecte
        if st.get("connected") != addr:
            bt_connect(addr, force=force, confirmed=True)
            st = _load_bt_sim()
            d = (st.get("paired") or {}).get(addr) or d
        from datetime import datetime, timezone
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        if addr in (st.get("paired") or {}):
            st["paired"][addr]["last_sync"] = ts
            _save_bt_sim(st)
        out = _ok(addr=addr, name=d.get("name"), synced=True, last_sync=ts,
                  backend="simulation")
        if force:
            out["warning"] = _FORCE_WARN
            out["forced"] = True
        _log(f"bt_sync sim {addr}")
        return out

    # bluez / windows : sync = reconnect + info
    c = bt_connect(addr, force=force, confirmed=confirmed or force)
    if not c.get("ok") and not force:
        return c
    from datetime import datetime, timezone
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out = _ok(addr=addr, synced=True, last_sync=ts, backend=backend_name(),
              detail="sync soft (reconnect)")
    if force:
        out["warning"] = _FORCE_WARN
        out["forced"] = True
    return out
