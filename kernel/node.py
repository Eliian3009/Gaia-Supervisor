"""
kernel/node.py — Registre de nœuds du cluster Gaia-OS.
Découvre, enregistre et surveille les machines du réseau.
"""

import time
import json
import socket
import subprocess
import threading
from typing import Optional
from dataclasses import dataclass, field
from enum import Enum


class NodeRole(Enum):
    HEAD = "head"      # Mini-PC : capture, sensors, présence
    POWER = "power"    # PC Puissance : Ollama, compute lourd
    TOUCH = "touch"    # Interface Tactile : écran tactile, kiosk [Linux Nobara, i7 gen8, 16Go DDR4]
    VECTOR = "vector"  # Qdrant : base vectorielle (embeddings / RAG)
    VM = "vm"          # VM : kernel, Ga-ia, orchestration (legacy, non utilisé)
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
        return {
            "ollama": self.ollama,
            "camera": self.camera,
            "face_reco": self.face_reco,
            "tts": self.tts,
            "stt": self.stt,
            "gpu": self.gpu,
            "cpu_cores": self.cpu_cores,
            "ram_gb": self.ram_gb,
            **self.extra,
        }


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
        self._lock = threading.Lock()
        self._running = False
        self._thread: Optional[threading.Thread] = None

    # ── Configuration statique (les nœuds qu'on connaît) ──────────

    def configure_defaults(self):
        """Configure les nœuds par défaut du cluster Gaia."""
        with self._lock:
            # PC Puissance (Ollama + compute)
            self._nodes["pc-puissance"] = Node(
                name="pc-puissance",
                ip="10.0.0.1",
                role=NodeRole.POWER,
                capabilities=NodeCapabilities(
                    ollama=True,
                    gpu="RTX 4070 Ti 12Go",
                    cpu_cores=16,
                ),
            )
            # Mini-PC (tête : capture, sensors)
            self._nodes["mini-pc"] = Node(
                name="mini-pc",
                ip="10.0.0.2",
                role=NodeRole.HEAD,
                capabilities=NodeCapabilities(
                    camera=True,
                    face_reco=True,
                    gpu="Radeon 780M",
                    cpu_cores=16,
                ),
            )
            # Interface Tactile (kiosk) [Linux Nobara, i7 gen8, 16Go DDR4]
            self._nodes["interface-tactile"] = Node(
                name="interface-tactile",
                ip="10.0.0.3",  # IP réservée pour l'interface tactile
                role=NodeRole.TOUCH,
                capabilities=NodeCapabilities(
                    cpu_cores=8,
                    ram_gb=16.0,
                    gpu="Intel UHD (i7 gen8)",
                ),
            )
            # Qdrant : base vectorielle (embeddings / RAG)
            self._nodes["qdrant"] = Node(
                name="qdrant",
                ip="10.0.0.4",  # IP réservée pour Qdrant
                role=NodeRole.VECTOR,
                capabilities=NodeCapabilities(
                    cpu_cores=4,
                ),
            )

    def get(self, name: str) -> Optional[Node]:
        return self._nodes.get(name)

    def all(self) -> dict[str, Node]:
        return dict(self._nodes)

    def by_role(self, role: NodeRole) -> list[Node]:
        return [n for n in self._nodes.values() if n.role == role]

    def online(self) -> list[Node]:
        return [n for n in self._nodes.values() if n.is_online()]

    # ── Healthcheck ──────────────────────────────────────────────

    def _ping(self, ip: str, timeout: float = 2.0) -> bool:
        """Ping un hôte (Windows : -n 1)."""
        try:
            result = subprocess.run(
                ["ping", "-n", "1", "-w", str(int(timeout * 1000)), ip],
                capture_output=True, timeout=timeout + 1,
            )
            # decode tolerant (le ping Windows renvoie des octets non-UTF8)
            out = (result.stdout or b"").decode("utf-8", errors="replace")
            return result.returncode == 0 and "TTL" in out.upper()
        except (subprocess.TimeoutExpired, FileNotFoundError, UnicodeDecodeError):
            return False

    def _check_ollama(self, ip: str, timeout: float = 2.0) -> bool:
        """Vérifie si Ollama répond sur un nœud."""
        try:
            import urllib.request
            resp = urllib.request.urlopen(
                f"http://{ip}:11434/api/tags", timeout=timeout
            )
            return resp.status == 200
        except Exception:
            return False

    def healthcheck(self, name: str = None) -> dict:
        """Healthcheck d'un nœud ou de tous."""
        if name:
            node = self._nodes.get(name)
            if not node:
                return {"error": f"nœud '{name}' inconnu"}
            return self._check_single(node)

        results = {}
        for node_name, node in self._nodes.items():
            results[node_name] = self._check_single(node)
        return results

    def _check_single(self, node: Node) -> dict:
        """Vérifie un nœud : ping + services."""
        result = {
            "name": node.name,
            "ip": node.ip,
            "role": node.role.value,
            "reachable": self._ping(node.ip),
        }

        with self._lock:
            if result["reachable"]:
                node.state = NodeState.ONLINE
                node.last_seen = time.time()
            else:
                node.state = NodeState.OFFLINE

        # Vérifier les services spécifiques
        if node.capabilities.ollama:
            result["ollama"] = self._check_ollama(node.ip)

        return result

    # ── Auto-discovery en continu ────────────────────────────────

    def start_auto_discovery(self, interval: float = 15.0):
        """Démarre le thread de healthcheck périodique."""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(
            target=self._discovery_loop,
            args=(interval,),
            daemon=True,
        )
        self._thread.start()

    def stop_auto_discovery(self):
        self._running = False

    def _discovery_loop(self, interval: float):
        while self._running:
            self.healthcheck()
            time.sleep(interval)

    # ── Status ───────────────────────────────────────────────────

    def status(self) -> dict:
        return {
            "nodes": len(self._nodes),
            "online": len(self.online()),
            "by_role": {
                role.value: len(self.by_role(role))
                for role in NodeRole
                if role != NodeRole.UNKNOWN
            },
            "list": [n.to_dict() for n in self._nodes.values()],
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
    registry and registry.stop_auto_discovery()
    _registry = None
