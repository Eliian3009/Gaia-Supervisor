"""
frigate_bridge.py — Pont Gaia-Opal <-> Frigate NVR (MIT, realtime object detection
for IP cameras). Volume supplémentaire (supervision IP caméras).

Contexte : Frigate tourne comme NVR Docker séparé sur le cluster (ex: Mini-PC
10.0.0.2 ou machine Puissance 10.0.0.1). Gaia ne fait PAS d'inférence vidéo
elle-même — elle consomme l'API REST de Frigate (détections déjà calculées par
Frigate en temps réel) et les route vers le bus de créations / présence.

Aligné sur l'API Frigate (https://docs.frigate.video) :
  - GET /api/events?camera=<cam>&limit=N  -> événements de détection récents
  - GET /api/<camera>/latest.jpg          -> dernière frame (snapshot)
  - GET /api/config                       -> config (caméras disponibles)
  - format détection : {camera, label, score, box:{x,y,w,h} (0..1), top_score}

NORME Gaia (Trust=0 / offline) :
  - Aucune IP/URL en dur : host via gc.cfg("frigate_url", ...) (ex: http://10.0.0.2:5000)
  - Import requests PARESSEUX (le module se charge même si requests absent)
  - Mode sim (GAIA_FRIGATE_BACKEND=sim) : événements factices, ZÉRO réseau
  - Graceful : Frigate absent/down -> boucle vide, jamais de crash
  - Les frames ne sont PAS écrites localement sans demande (read-only)
"""
from __future__ import annotations

import os
import time
import threading
from typing import Dict, Any, List, Optional

import gaia_common as gc  # NORME : gc.cfg, pas de littéral

# lazy requests (never import at module level)
_requests = None
_req_state = None  # None=unknown, False=absent, module=ok


def _req():
    """Import requests paresseux — tolère l'absence (fallback sim)."""
    global _requests, _req_state
    if _req_state is None:
        try:
            import requests as _r
            _requests = _r
            _req_state = True
        except Exception:
            _requests = False
            _req_state = False
    return None if _requests is False else _requests


def _sim_mode() -> bool:
    return os.environ.get("GAIA_FRIGATE_BACKEND", "").strip().lower() == "sim"


def _frigate_url() -> str:
    """URL de base Frigate via gc.cfg (jamais en dur)."""
    return str(gc.cfg("frigate_url", "")).strip()


# ---------------------------------------------------------------------------
# API publique
# ---------------------------------------------------------------------------
def list_cameras() -> dict:
    """Liste les caméras déclarées dans Frigate (/api/config)."""
    if _sim_mode() or not _frigate_url():
        return {"ok": True, "cameras": [], "source": "sim" if _sim_mode() else "no-url"}
    r = _req()
    if r is None:
        return {"ok": False, "error": "requests indisponible", "cameras": []}
    try:
        resp = r.get(f"{_frigate_url()}/api/config", timeout=5)
        if resp.status_code != 200:
            return {"ok": False, "error": f"status {resp.status_code}", "cameras": []}
        cfg = resp.json()
        cams = [c for c in (cfg.get("cameras") or {})]
        return {"ok": True, "cameras": cams, "source": "frigate"}
    except Exception as e:
        return {"ok": False, "error": f"frigate config: {e}", "cameras": []}


def get_events(camera: str = "", limit: int = 10) -> dict:
    """Derniers événements de détection Frigate (/api/events)."""
    if _sim_mode():
        ev = _sim_events(limit)
        return {"ok": True, "events": ev, "source": "sim"}
    if not _frigate_url():
        return {"ok": False, "error": "frigate_url non configurée (gc.cfg)", "events": []}
    r = _req()
    if r is None:
        return {"ok": False, "error": "requests indisponible", "events": []}
    try:
        url = f"{_frigate_url()}/api/events"
        params = {"limit": limit}
        if camera:
            params["camera"] = camera
        resp = r.get(url, params=params, timeout=5)
        if resp.status_code != 200:
            return {"ok": False, "error": f"status {resp.status_code}", "events": []}
        raw = resp.json() or []
        ev = [_normalize_event(e) for e in raw]
        return {"ok": True, "events": ev, "source": "frigate"}
    except Exception as e:
        return {"ok": False, "error": f"frigate events: {e}", "events": []}


def latest_snapshot(camera: str, save_to: str = "") -> dict:
    """Récupère la dernière frame d'une caméra (snapshot PNG).

    save_to vide -> retourne le bytes (appelant décide). Sinon écrit le fichier
    (Trust=0 : écriture seulement si le chemin est explicitement fourni).
    """
    if not camera:
        return {"ok": False, "error": "camera requise", "image": None}
    if _sim_mode() or not _frigate_url():
        return {"ok": False, "error": "snapshot indisponible en sim/no-url", "image": None}
    r = _req()
    if r is None:
        return {"ok": False, "error": "requests indisponible", "image": None}
    try:
        resp = r.get(f"{_frigate_url()}/api/{camera}/latest.jpg", timeout=5)
        if resp.status_code != 200:
            return {"ok": False, "error": f"status {resp.status_code}", "image": None}
        data = resp.content
        if save_to:
            with open(save_to, "wb") as f:
                f.write(data)
            return {"ok": True, "image": save_to, "bytes": len(data)}
        return {"ok": True, "image": data, "bytes": len(data)}
    except Exception as e:
        return {"ok": False, "error": f"snapshot: {e}", "image": None}


def _normalize_event(e: dict) -> dict:
    """Mappe un événement Frigate -> format unifié Gaia."""
    cam = e.get("camera", "")
    label = e.get("label", "object")
    score = float(e.get("top_score", e.get("score", 0.0)) or 0.0)
    box = e.get("box") or {}
    return {
        "camera": cam,
        "label": label,
        "score": round(score, 3),
        "box": box,                       # Frigate : {x,y,w,h} en 0..1
        "event_id": e.get("id"),
        "has_clip": bool(e.get("has_clip")),
        "has_snapshot": bool(e.get("has_snapshot")),
        "start_time": e.get("start_time"),
    }


def _sim_events(limit: int = 10) -> List[dict]:
    """Événements factices (sim mode, zéro réseau)."""
    import random
    labels = ["person", "car", "cat", "dog", "package"]
    out = []
    t = time.time()
    for i in range(min(limit, 4)):
        out.append({
            "camera": "sim_cam",
            "label": random.choice(labels),
            "score": round(0.6 + 0.3 * random.random(), 3),
            "box": {"x": 0.1 * i, "y": 0.2, "w": 0.2, "h": 0.3},
            "event_id": f"sim_{int(t)}_{i}",
            "has_clip": False, "has_snapshot": False,
            "start_time": t - i * 5,
        })
    return out


# ---------------------------------------------------------------------------
# Publication sur le bus de créations (V2/V3) — routing NVR -> Gaia
# ---------------------------------------------------------------------------
def publish_detections(camera: str = "", limit: int = 10) -> dict:
    """Récupère les détections Frigate et les publie sur creations_bus.

    Chaque détection devient un 'item' de type 'detection' (présent dans
    Live Créations). Graceful : si le bus ou Frigate est absent, on ne plante pas.
    """
    res = get_events(camera, limit)
    if not res.get("ok"):
        return {"ok": False, "published": 0, "error": res.get("error")}
    events = res.get("events", [])
    published = 0
    try:
        from modules.creations_bus import publish as _bus_publish
        have_bus = True
    except Exception:
        have_bus = False
    for ev in events:
        item = {
            "type": "detection",
            "title": f"[{ev['camera']}] {ev['label']}",
            "kind": "frigate",
            "camera": ev["camera"],
            "label": ev["label"],
            "score": ev["score"],
            "box": ev["box"],
            "source": res.get("source"),
            "ts": time.time(),
        }
        if have_bus:
            try:
                if _bus_publish(item):
                    published += 1
            except Exception:
                pass
    return {"ok": True, "published": published, "total": len(events),
            "source": res.get("source")}


# ---------------------------------------------------------------------------
# Daemon de supervision (threadé, optional) — polling léger
# ---------------------------------------------------------------------------
_frigate_daemon = None


class FrigateDaemon:
    """Poll Frigate périodiquement et publie les détections sur le bus.

    Trust=0 : read-only, thread daemon, stop() propre. Frigate down -> boucle vide.
    """

    def __init__(self, camera: str = "", interval: float = 5.0, limit: int = 10):
        self.camera = camera
        self.interval = interval
        self.limit = limit
        self._stop = threading.Event()
        self._thread = None
        self.runs = 0
        self.last_error = None

    def _loop(self):
        while not self._stop.is_set():
            try:
                r = publish_detections(self.camera, self.limit)
                self.runs += 1
                if not r.get("ok"):
                    self.last_error = r.get("error")
            except Exception as e:
                self.last_error = str(e)
            self._stop.wait(self.interval)

    def start(self) -> dict:
        if self._thread and self._thread.is_alive():
            return {"ok": False, "error": "déjà démarré", "running": True}
        self._stop.clear()
        self._thread = threading.Thread(target=self._loop, daemon=True,
                                        name="FrigateDaemon")
        self._thread.start()
        return {"ok": True, "running": True, "camera": self.camera,
                "interval": self.interval}

    def stop(self) -> dict:
        self._stop.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=3.0)
        return {"ok": True, "running": False, "runs": self.runs}


def start_supervision(camera: str = "", interval: float = 5.0) -> dict:
    global _frigate_daemon
    d = FrigateDaemon(camera=camera, interval=interval)
    out = d.start()
    if out.get("ok"):
        _frigate_daemon = d
    return out


def stop_supervision() -> dict:
    global _frigate_daemon
    if _frigate_daemon is None:
        return {"ok": False, "error": "non démarré"}
    out = _frigate_daemon.stop()
    _frigate_daemon = None
    return out


# ---------------------------------------------------------------------------
# Test ad-hoc (jetable)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    os.environ["GAIA_FRIGATE_BACKEND"] = "sim"
    print("list_cameras:", list_cameras())
    ev = get_events(limit=3)
    print("events:", ev["source"], len(ev["events"]))
    pb = publish_detections(limit=3)
    print("publish_detections:", pb)
