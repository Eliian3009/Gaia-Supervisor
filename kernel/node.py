"""
kernel/node.py — Registre de nœuds du cluster Gaia-OS.
Découvre, enregistre et surveille les machines du réseau.
"""

import time
import json
import socket
import subprocess
import threading
import platform
from typing import Optional
from dataclasses import dataclass, field
from enum import Enum

# Configuration centralisée (source unique)
try:
    import gaia_common.config as gc
except Exception:  # pragma: no cover - fallback si config absente (tests)
    class _DummyGC:
        def cfg(self, key: str, default=None):
            return default
    gc = _DummyGC()  # type: ignore


class NodeRole(Enum):
    HEAD = "head"      # Mini-PC : capture, sensors, présence
    POWER = "power"    # PC Puissance : Ollama, compute lourd
    VM = "vm"          # VM : kernel, Ga-ia, orchestration
    UNKNOWN = "unknown"


class NodeState(Enum):
    UNKNOWN = "unknown"
    ONLINE = "online"
    OFFLINE = "offline"
    DEGRADED = "degraded"


@dataclass
class NodeCapabilities:
    """Capacités d'un nœud."""
    ollama: bool = False        # Peut héberger Ollama
    camera: bool = False        # A une caméra
    face_reco: bool = False     # Peut faire de la reconnaissance faciale
    tts: bool = False           # Synthèse vocale
    stt: bool = False           # Reconnaissance vocale
    gpu: str = ""              # Type de GPU (ex: "RTX 4070 Ti", "Radeon 780M")
    cpu_cores: int = 0
    ram_gb: float = 0.0
    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        # Les champs explicites priment sur extra pour éviter les collisions
        base = {
            "ollama": self.ollama,
            "camera": self.camera,
            "face_reco": self.face_reco,
            "tts": self.tts,
            "stt": self.stt,
            "gpu": self.gpu,
            "cpu_cores": self.cpu_cores,
            "ram_gb": self.ram_gb,
        }
        # N'ajoute extra que pour les clés non déjà présentes
        for k, v in self.extra.items():
            if k not in base:
                base[k] = v
        return base


@dataclass
class Node:
    """Un nœud du cluster Gaia."""
    name: str                 # ex: "mini-pc", "pc-puissance", "vm-gaia"
    ip: str                   # adresse IP sur le lien direct
    role: NodeRole = NodeRole.UNKNOWN
    state: NodeState = NodeState.UNKNOWN
    capabilities: NodeCapabilities = field(default_factory=NodeCapabilities)
    last_seen: float = 0.0
    metadata: dict = field(default_factory=dict)

    def is_online(self) -> bool:
        return self.state == NodeState.ONLINE

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "ip": self.ip,
            "role": self.role.value,
            "state": self.state.value,
            "capabilities": self.capabilities.to_dict(),
            "last_seen": round(self.last_seen, 1),
        }


class NodeRegistry:
    """Registre des nœuds avec auto-découverte et healthcheck."""

    def __init__(self):
        self._nodes: dict[str, Node] = {}
        self._lock = threading.RLock()  # RLock pour réentrance (healthcheck appelle _check_single)
        self._running = False
        self._thread: Optional[threading.Thread] = None

    # ── Configuration statique (les nœuds qu'on connaît) ──────────

    def configure_defaults(self):
        """Configure les nœuds par défaut du cluster Gaia depuis la config centrale."""
        with self._lock:
            # Lecture depuis gaia_common.config (clés: nodes.<name>.ip, .role, .caps.*)
            # Exemple attendu dans config.yaml :
            # nodes:
            #   pc-puissance:
            #     ip: "10.0.0.1"
            #     role: "power"
            #     caps: { ollama: true, gpu: "RTX 4070 Ti 12Go", cpu_cores: 16 }
            #   mini-pc:
            #     ip: "10.0.0.2"
            #     role: "head"
            #     caps: { camera: true, face_reco: true, gpu: "Radeon 780M", cpu_cores: 16 }
            nodes_cfg = gc.cfg("nodes", {}) if hasattr(gc, "cfg") else {}
            for name, nc in nodes_cfg.items():
                ip = nc.get("ip")
                if not ip:
                    continue
                role_val = nc.get("role", "unknown")
                try:
                    role = NodeRole(role_val)
                except ValueError:
                    role = NodeRole.UNKNOWN
                caps_dict = nc.get("caps", {})
                caps = NodeCapabilities(
                    ollama=caps_dict.get("ollama", False),
                    camera=caps_dict.get("camera", False),
                    face_reco=caps_dict.get("face_reco", False),
                    tts=caps_dict.get("tts", False),
                    stt=caps_dict.get("stt", False),
                    gpu=caps_dict.get("gpu", ""),
                    cpu_cores=int(caps_dict.get("cpu_cores", 0)),
                    ram_gb=float(caps_dict.get("ram_gb", 0.0)),
                    extra={k: v for k, v in caps_dict.items() if k not in {
                        "ollama", "camera", "face_reco", "tts", "stt", "gpu", "cpu_cores", "ram_gb"
                    }},
                )
                self._nodes[name] = Node(
                    name=name,
                    ip=ip,
                    role=role,
                    capabilities=caps,
                )

            # Fallback minimal si config vide (pour compat/démo) — IPs via config seulement
            if not self._nodes:
                # On ne met PAS d'IP en dur ici. Le déploiement DOIT fournir la config.
                pass

    def get(self, name: str) -> Optional[Node]:
        with self._lock:
            return self._nodes.get(name)

    def all(self) -> dict[str, Node]:
        with self._lock:
            return dict(self._nodes)

    def by_role(self, role: NodeRole) -> list[Node]:
        with self._lock:
            return [n for n in self._nodes.values() if n.role == role]

    def online(self) -> list[Node]:
        with self._lock:
            return [n for n in self._nodes.values() if n.is_online()]

    # ── Healthcheck ──────────────────────────────────────────────

    def _ping(self, ip: str, timeout: float = None) -> bool:
        """Ping cross-platform. Timeout via config (ping_timeout, def 2s)."""
        if timeout is None:
            timeout = float(gc.cfg("ping_timeout", 2.0))
        # Construction commande selon OS
        system = platform.system().lower()
        if system == "windows":
            cmd = ["ping", "-n", "1", "-w", str(int(timeout * 1000)), ip]
        else:
            # Linux/macOS: -c count, -W timeout en secondes (entier)
            cmd = ["ping", "-c", "1", "-W", str(int(timeout)), ip]
        try:
            result = subprocess.run(
                cmd,
                capture_output=True, text=True, timeout=timeout + 1,
            )
            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
            return False

    def _check_ollama(self, ip: str, timeout: float = None) -> bool:
        """Vérifie si Ollama répond sur un nœud. Port via config (ollama_port, def 11434)."""
        if timeout is None:
            timeout = float(gc.cfg("ping_timeout", 2.0))
        port = int(gc.cfg("ollama_port", 11434))
        try:
            import urllib.request
            resp = urllib.request.urlopen(
                f"http://{ip}:{port}/api/tags", timeout=timeout
            )
            return resp.status == 200
        except Exception:
            return False

    def healthcheck(self, name: str = None) -> dict:
        """Healthcheck d'un nœud ou de tous."""
        if name:
            node = self.get(name)
            if not node:
                return {"error": f"nœud '{name}' inconnu"}
            return self._check_single(node)

        # Copie sous verrou pour éviter RuntimeError si modification concurrente
        with self._lock:
            nodes_snapshot = dict(self._nodes)

        results = {}
        for node_name, node in nodes_snapshot.items():
            results[node_name] = self._check_single(node)
        return results

    def _check_single(self, node: Node) -> dict:
        """Vérifie un nœud : ping + services."""
        reachable = self._ping(node.ip)

        with self._lock:
            # Re-fetch au cas où le nœud aurait été supprimé entre-temps
            current = self._nodes.get(node.name)
            if current is not node:
                # Le nœud a changé/été remplacé — on met à jour celui qu'on a checké
                pass
            if reachable:
                node.state = NodeState.ONLINE
                node.last_seen = time.time()
            else:
                node.state = NodeState.OFFLINE

        result = {
            "name": node.name,
            "ip": node.ip,
            "role": node.role.value,
            "reachable": reachable,
        }

        # Vérifier les services spécifiques (hors verrou pour ne pas bloquer)
        if node.capabilities.ollama:
            result["ollama"] = self._check_ollama(node.ip)

        return result

    # ── Auto-discovery en continu ────────────────────────────────

    def start_auto_discovery(self, interval: float = None):
        """Démarre le thread de healthcheck périodique. Interval via config (discovery_interval, def 15s)."""
        with self._lock:
            if self._running:
                return
            if interval is None:
                interval = float(gc.cfg("discovery_interval", 15.0))
            self._running = True
            self._thread = threading.Thread(
                target=self._discovery_loop,
                args=(interval,),
                daemon=True,
                name="NodeRegistry-Discovery",
            )
            self._thread.start()

    def stop_auto_discovery(self):
        with self._lock:
            self._running = False
            thread = self._thread
        if thread and thread.is_alive():
            thread.join(timeout=5.0)

    def _discovery_loop(self, interval: float):
        while True:
            with self._lock:
                if not self._running:
                    break
            self.healthcheck()
            time.sleep(interval)

    # ── Status ───────────────────────────────────────────────────

    def status(self) -> dict:
        with self._lock:
            nodes_snapshot = dict(self._nodes)
        return {
            "nodes": len(nodes_snapshot),
            "online": len([n for n in nodes_snapshot.values() if n.is_online()]),
            "by_role": {
                role.value: len([n for n in nodes_snapshot.values() if n.role == role])
                for role in NodeRole
                if role != NodeRole.UNKNOWN
            },
            "list": [n.to_dict() for n in nodes_snapshot.values()],
        }


# Singleton
_registry: Optional[NodeRegistry] = None


def get_node_registry() -> NodeRegistry:
    global _registry
    if _registry is None:
        _registry = NodeRegistry()
        _registry.configure_defaults()
    return _registry


def reset_node_registry():
    global _registry
    if _registry is not None:
        _registry.stop_auto_discovery()
    _registry = None