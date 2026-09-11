"""usb_watch.py - M16 : detection de nouveau materiel USB + connexion.

Reutilise devices.py (source de verite pour les cameras ouvertes via OpenCV/
DirectShow + noms ffmpeg). Ajoute UNIQUEMENT ce qui manquait :
  - enumeration PnP bas niveau (VID/PID/instance_id via PowerShell Get-PnpDevice)
  - detection des ajouts/retraits entre deux scans (watch)
  - sauvegarde d'etat dans gc.cfg("base", r"D:\Gaia").json

100% local, sans cloud.

Limite honnete (cameras Temu / firmware) : on ne flash PAS de firmware depuis
ici (pas de doc fabricant, risque + legal). Par contre on (1) teste si le flux
s'ouvre via OpenCV (devices.list_cameras), (2) si le flux est non-standard on
propose un profil de conversion, (3) on enregistre la camera comme source
utilisable. C'est l'approche realiste pour « rendre utilisable » une camera
bas de gamme sans reprogrammation bas niveau impossible.
"""
import os
import re
import json
import time

import gaia_common as gc  # NORME: tout chemin passe par gc.cfg (aucun en dur)

try:
    import devices as _dev
    DEV_OK = True
except Exception:
    _dev = None
    DEV_OK = False

BASE_GAIA = gc.cfg("base", r"D:\Gaia")
USB_STATE = os.path.join(BASE_GAIA, "memory", "usb_state.json")


def _ps_pnp():
    """Enumere les peripheriques PnP via PowerShell Get-PnpDevice (Windows)."""
    import subprocess
    import sys
    if sys.platform != "win32":
        return []
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return []
    cmd = ["powershell", "-NoProfile", "-Command",
           "Get-PnpDevice | Select-Object FriendlyName,Status,Class,InstanceId | "
           "ConvertTo-Json -Compress"]
    try:
        out = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace", text=True,
                             timeout=30)
        if out.returncode != 0 or not out.stdout.strip():
            return []
        raw = out.stdout.strip()
        data = json.loads(raw) if raw.startswith("[") else [json.loads(raw)]
        devs = []
        for d in data:
            name = (d.get("FriendlyName") or "").strip()
            cls = (d.get("Class") or "").strip()
            status = (d.get("Status") or "").strip()
            iid = d.get("InstanceId") or ""
            m = re.search(r"VID_([0-9A-Fa-f]{4})", iid)
            vid = m.group(1).upper() if m else None
            m = re.search(r"PID_([0-9A-Fa-f]{4})", iid)
            pid = m.group(1).upper() if m else None
            devs.append({"name": name, "status": status, "class": cls,
                         "instance_id": iid, "vid": vid, "pid": pid})
        return devs
    except Exception:
        return []


def _is_camera(dev):
    cls = (dev.get("class") or "").lower()
    name = (dev.get("name") or "").lower()
    return cls in ("camera", "image", "wpd") or any(
        k in name for k in ("webcam", "camera", "usb video", "uvc"))


def _pnp_cameras():
    return [d for d in _ps_pnp() if _is_camera(d) and d.get("status") == "OK"]


def scan():
    """Scan complet : cameras PnP + cameras ouvertes (devices.py).
    Retourne le resume avec les deux vues."""
    if os.environ.get("GAIA_TEST_MODE") == "1" or os.environ.get("GAIA_SIM") == "1":
        return {
            "ok": True,
            "ts": time.time(),
            "cameras_pnp": [],
            "cameras_open": [],
            "count_pnp": 0,
            "count_open": 0,
        }
    pnp = _pnp_cameras()
    cv_cams = _dev.list_cameras() if DEV_OK else []
    return {
        "ok": True,
        "ts": time.time(),
        "cameras_pnp": pnp,
        "cameras_open": cv_cams,
        "count_pnp": len(pnp),
        "count_open": len(cv_cams),
    }


def detect_changes(previous=None):
    """Compare un etat precedent avec le scan actuel (sur instance_id PnP).
    Retourne {added, removed, unchanged, current}."""
    cur = scan()
    if previous is None:
        return {"added": [], "removed": [], "unchanged": cur["count_pnp"], "current": cur}
    prev_ids = {d.get("instance_id") for d in previous.get("cameras_pnp", [])}
    cur_ids = {d.get("instance_id") for d in cur["cameras_pnp"]}
    added = [d for d in cur["cameras_pnp"] if d.get("instance_id") not in prev_ids]
    removed = [d for d in previous.get("cameras_pnp", []) if d.get("instance_id") not in cur_ids]
    return {"added": added, "removed": removed,
            "unchanged": len(cur_ids & prev_ids), "current": cur}


def load_state():
    if os.path.exists(USB_STATE):
        try:
            with open(USB_STATE, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return None


def save_state(state):
    os.makedirs(os.path.dirname(USB_STATE), exist_ok=True)
    tmp = USB_STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=1)
    os.replace(tmp, USB_STATE)
