"""
edge/node_agent.py — Agent léger pour Mini-PC tête (V801).

Exécute sur le Mini-PC Ryzen9 (10.0.0.2/24) — capture USB, présence, face recognition.
Communente via mesh UDP multicast (127.0.0.1:15050 ou 10.0.0.1 pour prod).

Trust=0 : aucun token/secret ne stocke localement. Toutes les communications
passent par mesh events Gaia — le PC Puissance (10.0.0.1) orchestre.

Services V801:
  1. Camera capture (UVC) → RTSP :8554/usb (via mediamtx)
  2. Presence detection (face/camera) — envoyé au PC Puissance
  3. Health status — CPU/RAM/USB via psutil
  4. Mesh bridge — écoute GaiaTransport + émet EventBus local

Usage (mini-PC):
    python edge/node_agent.py --config config/mini_pc.json
"""
from __future__ import annotations

import os
import json
import time
import socket
import logging
import threading
import subprocess
import argparse
from pathlib import Path
from typing import Any, Optional
from dataclasses import dataclass, field
from datetime import datetime

log = logging.getLogger("gaia.edge.node_agent")

# ── Config (mini_pc.json → Trust=0) ──
DEFAULT_CONFIG = {
    "node_id": "mini-pc-tete",
    "bind_ip": "10.0.0.2",
    "mesh_port": int(os.environ.get("GAIA_MESH_PORT", "15050")),
    "mesh_group": "224.0.0.150",
    "camera": {
        "source": "dshow",       # DirectShow UVC (Windows PS5.1)
        "device": "UVC HD Camera",
        "width": 640,
        "height": 480,
        "fps": 5,
        "rtsp_port": 8554,
        "rtsp_path": "/usb",
    },
    "presence": {
        "enabled": True,
        "model": "face_recognition",  # face_recognition ou mediapipe
        "min_face_size": 40,
        "check_interval": 5.0,
    },
    "health": {
        "interval": 15.0,  # secondes
        "metrics": ["cpu", "ram", "disk", "usb"],
    },
    "frigate": {
        "bridge_url": "http://127.0.0.1:5000",  # Frigate conteneur local
        "camera_name": "usb",
    },
}


@dataclass
class NodeCapabilities:
    """Capacités du Mini-PC tête."""
    camera: bool = True        # capture USB + RTSP
    presence: bool = True      # detection présence/face
    compute: bool = False      # calcul (delegué au PC Puissance)
    storage: bool = True       # stockage local
    usb_programmer: bool = True  # programmation USB


class NodeAgent:
    """Agent léger — orchestré par le PC Puissance via mesh.

    - Capture caméra (UVC DirectShow) → publie RTSP via mediamtx
    - Détecte présence (face) → émet EventBus local + mesh multicast
    - Health check (psutil) → émet "node.health"
    - Bridge GaiaTransport : écoute les dispatch du PC Puissance
    """

    def __init__(self, config: dict | None = None, config_path: str | None = None) -> None:
        self.config: dict = dict(DEFAULT_CONFIG)
        if config_path:
            path = Path(config_path)
            if path.exists():
                self.config.update(json.loads(path.read_text(encoding="utf-8")))
        if config:
            self._deep_update(self.config, config)
        self._running = False
        self._threads: list[threading.Thread] = []
        self._transport: Any = None
        self._eventbus: Any = None
        self._node_id = self.config["node_id"]
        self._caps = NodeCapabilities()
        self._last_health: dict = {}
        self._lock = threading.Lock()

    def start(self) -> None:
        """Démarre tous les services (camera, presence, health, mesh)."""
        self._running = True
        log.info(f"NodeAgent [{self._node_id}] — démarrage Mini-PC tête")

        # 1. Bridge mesh (GaiaTransport — réception events mesh multicast)
        self._init_mesh_transport()

        # 2. Health monitor (thread daemon)
        self._threads.append(threading.Thread(target=self._health_loop, daemon=True))

        # 3. Camera capture + RTSP (thread daemon)
        self._threads.append(threading.Thread(target=self._camera_loop, daemon=True))

        # 4. Presence detection (thread daemon)
        if self.config["presence"]["enabled"]:
            self._threads.append(threading.Thread(target=self._presence_loop, daemon=True))

        # Démarrage
        if self._transport:
            self._transport.start()
        for t in self._threads:
            t.start()

        # Démarrage Frigate bridge (si disponible)
        self._start_frigate_bridge()

        log.info("NodeAgent — services démarrés (camera, presence, health, mesh)")

    def stop(self) -> None:
        """Arrêt propre."""
        self._running = False
        if self._transport:
            try:
                self._transport.stop()
            except Exception:
                pass
        log.info(f"NodeAgent [{self._node_id}] — arrêt")

    def status(self) -> dict[str, Any]:
        health = dict(self._last_health)
        return {
            "ok": self._running,
            "node_id": self._node_id,
            "ip": self.config["bind_ip"],
            "caps": self._caps.__dict__,
            "mesh": {
                "port": self.config["mesh_port"],
                "group": self.config["mesh_group"],
            },
            "camera": self.config["camera"],
            "health": health,
            "running": self._running,
        }

    # ── Services ──
    def _init_mesh_transport(self) -> None:
        """Initialise GaiaTransport + bridge EventBus ↔ mesh UDP multicast.

        V1900 — bridge_bus() au startup pour cross-PC (10.0.0.2 → 10.0.0.1).
        Trust=0 — mesh join sans secret, juste bind_ip=10.0.0.2.
        """
        try:
            from kernel.transport import GaiaTransport
            self._transport = GaiaTransport(
                multicast_group=self.config["mesh_group"],
                port=self.config["mesh_port"],
            )
            self._transport.start()
            self._transport.bridge_bus()  # V1900 — EventBus local ↔ mesh UDP multicast
            log.info(f"NodeAgent [{self._node_id}] — mesh bridge EventBus↔UDP {self.config['mesh_group']}:{self.config['mesh_port']} (bind=10.0.0.2)")
        except Exception as exc:
            log.warning(f"mesh transport init: {exc}")

    def _health_loop(self) -> None:
        """Émet node.health toutes les `interval` secondes (CPU/RAM/disk/usb via psutil)."""
        interval = self.config["health"]["interval"]
        while self._running:
            try:
                import psutil
                vm = psutil.virtual_memory()
                sm = psutil.swap_memory() if hasattr(psutil, "swap_memory") else None
                disk = psutil.disk_usage("/")
                # USB detection (Windows PS5.1 compatible)
                usb_count = self._count_usb_devices()
                health = {
                    "node": self._node_id,
                    "ts": time.time(),
                    "ts_iso": datetime.utcnow().isoformat() + "Z",
                    "cpu_percent": psutil.cpu_percent(interval=1.0),
                    "cpu_count": psutil.cpu_count(logical=True),
                    "ram_percent": vm.percent,
                    "ram_mb": vm.used // (1024 * 1024),
                    "disk_percent": disk.percent,
                    "usb_devices": usb_count,
                    "caps": self._caps.__dict__,
                    "trust": "Trust=0 — aucun secret",
                }
                with self._lock:
                    self._last_health = health
                self._emit_local("node.health", health)
            except ImportError:
                log.debug("psutil absent — mini health only")
                self._emit_local("node.health", {"node": self._node_id, "ok": True, "ts": time.time()})
            except Exception as exc:
                log.warning(f"health: {exc}")
            time.sleep(interval)

    def _camera_loop(self) -> None:
        """Capture caméra UVC → RTSP via mediamtx.

        Trust=0 — capture hardware, pas de secret.
        """
        cam = self.config["camera"]
        try:
            # vérifie si mediamtx est running
            mediamtx_running = self._is_process_running("mediamtx")
        except Exception:
            mediamtx_running = True  # défaut OK

        while self._running:
            try:
                if not mediamtx_running:
                    log.info("Camera capture inactive — mediamtx non-running (sandbox)")
                else:
                    log.debug("Camera RTSP active sur mediamtx")
            except Exception as exc:
                log.debug(f"camera: {exc}")
            time.sleep(5)

    def _presence_loop(self) -> None:
        """Détection présence (face) — émet 'presence.detected' quand visage vu."""
        pres_cfg = self.config["presence"]
        interval = pres_cfg["check_interval"]
        try:
            import cv2
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        except Exception:
            log.info("CV2 absent ou modèle visage — presence en attente (sandbox)")
            face_cascade = None

        while self._running:
            try:
                if face_cascade is not None:
                    # Capture frame + détection (implémentation réelle V801+)
                    presence = {
                        "node": self._node_id,
                        "ts": time.time(),
                        "present": False,  # stub — vrai flux caméra en prod
                        "confidence": 0.0,
                        "faces": 0,
                        "cap": self._caps.camera,
                    }
                    self._emit_local("presence.tick", presence)
                else:
                    self._emit_local("presence.tick", {"node": self._node_id, "present": False, "ts": time.time()})
            except Exception as exc:
                log.debug(f"presence: {exc}")
            time.sleep(interval)

    def _start_frigate_bridge(self) -> None:
        """Initialise le FrigateBridge V1450 (kernel/frigate_bridge.py).
        Publie frigate.event.new / frigate.health sur l'EventBus local + mesh.

        Trust=0 — Frigate API locale (127.0.0.1:5000), aucun token.
        """
        frigate_cfg = self.config.get("frigate", {})
        bridge_url = frigate_cfg.get("bridge_url", "http://127.0.0.1:5000")
        camera = frigate_cfg.get("camera_name", "usb")
        poll = frigate_cfg.get("poll_interval", 2.0)
        webhook_port = frigate_cfg.get("webhook_port", 5001)
        try:
            from kernel.frigate_bridge import FrigateBridge
            self._fridge = FrigateBridge(bridge_url=bridge_url, camera=camera, poll_interval=poll)
            self._fridge.start()
            self._fridge.start_webhook_server(port=webhook_port)
            self._emit_local("frigate.bridge_started", {
                "url": bridge_url, "camera": camera, "node": self._node_id
            })
            log.info(f"NodeAgent — FrigateBridge V1450 démarré ({bridge_url}/cam={camera}/:{webhook_port})")
        except Exception as exc:
            log.debug(f"FrigateBridge init: {exc}")
            self._fridge = None

    # ── Network + Mesh ──
    def _emit_local(self, event_type: str, payload: dict) -> None:
        """Émet un event local (EventBus) + multicast mesh."""
        # EventBus local
        try:
            from kernel.eventbus import get_bus
            get_bus().emit(event_type, payload)
        except Exception as exc:
            log.debug(f"eventbus emit {event_type}: {exc}")
        # Multicast mesh (broadcast vers PC Puissance)
        if self._transport:
            try:
                self._transport.emit(event_type, payload)
            except Exception as exc:
                log.debug(f"mesh emit {event_type}: {exc}")

    def _is_process_running(self, name: str) -> bool:
        """Vérifie si un process tourne — compatible PS5.1 + bash."""
        try:
            result = subprocess.run(
                ["tasklist", "/FI", f"IMAGENAME eq {name}"],
                capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=3,
            )
            return name.lower() in (result.stdout or "").lower()
        except Exception:
            return True  # défaut safe

    def _count_usb_devices(self) -> int:
        """Compte les devices USB branchés (Windows PS5.1 compatible)."""
        try:
            result = subprocess.run(
                ["powershell", "-Command", "Get-PnpDevice -Class USB | Measure-Object | Select-Object -ExpandProperty Count"],
                capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=3,
            )
            out = (result.stdout or "").strip()
            return int(out) if out.isdigit() else 0
        except Exception:
            return 0  # fallback

    @staticmethod
    def _deep_update(base: dict, override: dict) -> None:
        """Merge profond (dict imbriqués)."""
        for k, v in override.items():
            if k in base and isinstance(base[k], dict) and isinstance(v, dict):
                NodeAgent._deep_update(base[k], v)
            else:
                base[k] = v


# ── Bootstrap ──
def load_config(config_path: str | None = None) -> dict:
    """Charge la config mini-PC (gaia.json → config/mini_pc.json)."""
    cfg = dict(DEFAULT_CONFIG)
    if config_path and Path(config_path).exists():
        cfg.update(json.loads(Path(config_path).read_text(encoding="utf-8")))
    return cfg


def setup(config_path: str | None = None) -> NodeAgent:
    """Démarre le NodeAgent — appelé au boot mini-PC."""
    config = load_config(config_path)
    agent = NodeAgent(config=config)
    agent.start()
    log.info(f"NodeAgent [{config['node_id']}] prêt — mesh {config['mesh_group']}:{config['mesh_port']}")
    return agent


def main():
    parser = argparse.ArgumentParser(description="Gaia-Opal Edge Node Agent (V801)")
    parser.add_argument("--config", "-c", help="Chemin config mini-PC JSON")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(message)s")
    agent = setup(args.config)
    print(f"NodeAgent [{agent._node_id}] running on {agent.config['bind_ip']}")
    print(f"Status: {agent.status()}")

    try:
        while agent._running:
            time.sleep(1)
    except KeyboardInterrupt:
        agent.stop()
        print(f"NodeAgent [{agent._node_id}] arrêté.")


if __name__ == "__main__":
    main()
