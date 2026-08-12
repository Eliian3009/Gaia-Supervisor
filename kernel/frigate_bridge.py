#!/usr/bin/env python3
"""
kernel/frigate_bridge.py — Bridge API Frigate → EventBus Gaia (V1450).
"""
import os, sys, time, json, logging, threading
import urllib.request, urllib.error
from typing import Any, Optional
from dataclasses import dataclass

log = logging.getLogger("gaia.kernel.frigate_bridge")
DEFAULT_BRIDGE_URL = os.environ.get("GAIA_FRIDGE_URL", "http://127.0.0.1:5000")
DEFAULT_CAMERA = os.environ.get("GAIA_FRIDGE_CAM", "usb")
DEFAULT_POLL = float(os.environ.get("GAIA_FRIDGE_POLL", "2.0"))
HTTP_TIMEOUT = 5


def _sim_mode() -> bool:
    return os.environ.get("GAIA_FRIGATE_BACKEND", "").strip().lower() == "sim"


def _sim_events(camera: str, limit: int = 10) -> list["FrigateEvent"]:
    """Événements factices (zéro réseau) pour simulation V1600."""
    labels = ["person", "cat", "car"]
    out: list[FrigateEvent] = []
    t = time.time()
    for i in range(min(limit, 3)):
        out.append(
            FrigateEvent(
                event_id=f"sim_{int(t)}_{i}",
                camera=camera,
                label=labels[i % len(labels)],
                score=0.75 + 0.1 * i,
                started_at=t - i * 2,
                ended_at=None,
                box={"x": 0.1 * i, "y": 0.2, "w": 0.2, "h": 0.3},
            )
        )
    return out

@dataclass
class FrigateEvent:
    event_id: str
    camera: str
    label: str
    score: float
    started_at: float
    ended_at: Optional[float]
    region: tuple = (0, 0, 0, 0)
    snapshot_url: str = ""
    box: dict = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.box is None:
            self.box = {}

@dataclass
class FrigateHealth:
    available: bool
    container_up: bool
    cameras: dict
    uptime_s: int = 0
    detection_fps: float = 0.0

class FrigateBridge:
    def __init__(self, bridge_url: str = DEFAULT_BRIDGE_URL, camera: str = DEFAULT_CAMERA, poll_interval: float = DEFAULT_POLL):
        self.bridge_url = bridge_url.rstrip("/")
        self.camera = camera
        self.poll_interval = poll_interval
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._seen_events: set[str] = set()
        self._last_poll = 0.0
        self._last_event_ts = 0.0

    def _api_get(self, path: str, params: str = "") -> Optional[dict]:
        url = f"{self.bridge_url}{path}"
        if params: url = f"{url}?{params}"
        try:
            req = urllib.request.Request(url, headers={"Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as resp:
                return json.loads(resp.read().decode("utf-8", errors="replace"))
        except Exception:
            return None

    def get_health(self) -> FrigateHealth:
        if _sim_mode():
            return FrigateHealth(
                available=True,
                container_up=True,
                cameras={self.camera: {}},
                uptime_s=3600,
                detection_fps=5.0,
            )
        stats = self._api_get("/api/stats")
        cameras = self._api_get("/api/cameras")
        return FrigateHealth(available=bool(stats), container_up=bool(stats),
                             cameras=cameras if isinstance(cameras, dict) else {},
                             uptime_s=int(stats.get("system",{}).get("uptime",0)) if stats else 0,
                             detection_fps=float(stats.get("detection",{}).get("fps",0.0)) if stats else 0.0)

    def get_recent_events(self, after: float = 0.0, limit: int = 10) -> list[FrigateEvent]:
        if _sim_mode():
            return [e for e in _sim_events(self.camera, limit) if e.started_at > after]
        params = f"cameras={self.camera}&limit={limit}"
        if after > 0: params += f"&after={int(after)}"
        data = self._api_get("/api/events", params)
        events = []
        if not data or not isinstance(data, list): return events
        for ev in data:
            try:
                started = float(ev.get("started_at", 0)) or time.time()
                box = ev.get("box") if isinstance(ev.get("box"), dict) else {}
                events.append(FrigateEvent(
                    event_id=ev.get("id", str(time.time())),
                    camera=ev.get("camera", self.camera),
                    label=ev.get("label", "unknown"),
                    score=float(ev.get("score", 0.0)),
                    started_at=started,
                    ended_at=float(ev.get("ended_at")) if ev.get("ended_at") else None,
                    region=tuple(ev.get("region", [0, 0, 0, 0])),
                    snapshot_url=ev.get("snapshot", ""),
                    box=box,
                ))
                events[-1].box = ev.get("box") if isinstance(ev.get("box"), dict) else {}
            except (TypeError, ValueError): continue
        return sorted(events, key=lambda e: e.started_at)

    def start(self):
        self._running = True
        self._thread = threading.Thread(target=self._poll_loop, daemon=True, name="gaia-fridge-poll")
        self._thread.start()
        log.info(f"FrigateBridge démarré ({self.bridge_url}, cam={self.camera}, poll={self.poll_interval}s)")

    def stop(self):
        self._running = False
        log.info("FrigateBridge arrêté")

    def status(self) -> dict:
        return {"ok": self._running, "bridge_url": self.bridge_url, "camera": self.camera,
                "poll": self.poll_interval, "last_poll": self._last_poll, "last_event": self._last_event_ts}

    def _poll_loop(self):
        while self._running:
            try: self._tick()
            except Exception as e: log.debug(f"[V1450] tick err: {e}")
            time.sleep(self.poll_interval)

    def _tick(self):
        self._last_poll = time.time()
        h = self.get_health()
        self._emit("frigate.health", {"available": h.available, "cameras": list(h.cameras.keys()),
                                       "uptime_s": h.uptime_s, "detection_fps": h.detection_fps, "ts": self._last_poll})
        if not h.available: return
        for ev in self.get_recent_events(after=self._last_event_ts, limit=20):
            if ev.event_id in self._seen_events: continue
            self._seen_events.add(ev.event_id)
            self._last_event_ts = max(self._last_event_ts, ev.started_at)
            t = "frigate.event.end" if ev.ended_at else "frigate.event.new"
            self._emit(t, {"event_id": ev.event_id, "camera": ev.camera, "label": ev.label,
                           "score": ev.score, "started_at": ev.started_at, "ended_at": ev.ended_at,
                           "snapshot_url": ev.snapshot_url, "box": ev.box, "ts": time.time()})

    def _emit(self, event_type: str, payload: dict):
        try:
            from kernel.eventbus import get_bus
            get_bus().emit(event_type, payload)
        except Exception: pass
        log.debug(f"[V1450] emit {event_type}: {payload.get('label','?')[:20]}")

    def start_webhook_server(self, port: int = 5001):
        from http.server import HTTPServer, BaseHTTPRequestHandler
        bridge = self
        class H(BaseHTTPRequestHandler):
            def do_POST(self):
                try:
                    l = int(self.headers.get("Content-Length", 0))
                    b = json.loads(self.rfile.read(l).decode("utf-8", errors="replace"))
                    bridge._emit("frigate.webhook", b)
                    self.send_response(200); self.end_headers(); self.wfile.write(b'{"ok":true}')
                except Exception: self.send_response(500); self.end_headers()
        srv = HTTPServer(("0.0.0.0", port), H)
        threading.Thread(target=srv.serve_forever, daemon=True, name=f"fridge-wb-{port}").start()
        log.info(f"[V1450] Webhook server :{port}/webhook/frigate")

def get_fridge_bridge(bridge_url: str = None, camera: str = None) -> FrigateBridge:
    return FrigateBridge(bridge_url or DEFAULT_BRIDGE_URL, camera or DEFAULT_CAMERA)

def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "--once"
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(message)s")
    b = FrigateBridge()
    if cmd == "--once":
        h = b.get_health()
        print(f"[V1450] Bridge : {b.bridge_url}\n[V1450] Cam    : {b.camera}")
        print(f"[V1450] Available: {h.available}\n[V1450] Cameras: {list(h.cameras.keys()) if h.cameras else '[]'}")
        print(f"[V1450] FPS    : {h.detection_fps:.1f}")
        ev = b.get_recent_events(after=0, limit=5)
        print(f"[V1450] Events: {len(ev)}")
        for e in ev: print(f"  • [{e.label} {e.score:.2f}] cam={e.camera}")
        return 0
    elif cmd == "daemon":
        b.start(); print(f"FrigateBridge daemon — {b.bridge_url} (Ctrl+C)"); 
        try:
            while b._running: time.sleep(1)
        except KeyboardInterrupt: b.stop()
        return 0
    elif cmd == "health":
        h = b.get_health()
        print(json.dumps({"available": h.available, "cameras": list(h.cameras.keys()), "uptime_s": h.uptime_s, "fps": h.detection_fps}, indent=2))
        return 0 if h.available else 1
    print("Usage: frigate_bridge.py [--once|daemon|health]"); return 1

if __name__ == "__main__": sys.exit(main())
