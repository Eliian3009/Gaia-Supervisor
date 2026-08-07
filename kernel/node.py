"""
kernel/node.py — Registre de nœuds du cluster Gaia-OS.
Topo réelle : 2 PC liés par RJ45 uniquement (pc-puissance ↔ mini-pc).
"""

from __future__ import annotations

import platform
import subprocess
import threading
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class NodeRole(Enum):
    HEAD = "head"      # Mini-PC : capture, sensors, présence
    POWER = "power"    # PC Puissance : Ollama, compute lourd
    TOUCH = "touch"    # Interface Tactile : écran tactile, kiosk [Linux Nobara, i7 gen8, 16Go DDR4]
    VECTOR = "vector"  # Qdrant : base vectorielle (embeddings / RAG)
    VM = "vm"          # VM : kernel, Ga-ia, orchestration (legacy, non actif)
    UNKNOWN = "unknown"


class NodeState(Enum):
    UNKNOWN = "unknown"
    ONLINE = "online"
    OFFLINE = "offline"
    DEGRADED = "degraded"


@dataclass
class NodeCapabilities:
    """Capacités d'un nœud."""
    ollama: bool = False
    camera: bool = False
    face_reco: bool = False
    tts: bool = False
    stt: bool = False
    gpu: str = ""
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
    """Un nœud du cluster Gaia (lien RJ45 10.0.0.0/24)."""
    name: str
    ip: str
    role: NodeRole = NodeRole.UNKNOWN
    state: NodeState = NodeState.UNKNOWN
    capabilities: NodeCapabilities = field(default_factory=NodeCapabilities)
    last_seen: float = 0.0
    metadata: dict = field(default_factory=dict)
    gateway: str = "10.0.0.1"
    link: str = "rj45_only"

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
            "gateway": self.gateway,
            "link": self.link,
        }


def portable_ping(ip: str, timeout: float = 2.0) -> bool:
    """Ping portable Windows (`-n`) / Linux-macOS (`-c`)."""
    system = platform.system().lower()
    try:
        if system == "windows":
            cmd = ["ping", "-n", "1", "-w", str(int(timeout * 1000)), ip]
        else:
            # -W is seconds on Linux; macOS uses -W in ms — keep short count.
            cmd = ["ping", "-c", "1", "-W", str(max(1, int(timeout))), ip]
        result = subprocess.run(
            cmd, capture_output=True, encoding="utf-8", errors="replace", text=True, timeout=timeout + 1,
        )
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
        return False


class NodeRegistry:
    """Registre des nœuds avec auto-découverte et healthcheck RJ45."""

    CLUSTER_SUBNET = "10.0.0."
    GATEWAY = "10.0.0.1"
    LINK_POLICY = "rj45_only"

    def __init__(self):
        self._nodes: dict[str, Node] = {}
        self._lock = threading.Lock()
        self._running = False
        self._thread: Optional[threading.Thread] = None

    def configure_defaults(self):
        """Topo réelle : 2 PC, câble RJ45 direct, pas de VM."""
        with self._lock:
            self._nodes.clear()
            self._nodes["pc-puissance"] = Node(
                name="pc-puissance",
                ip="10.0.0.1",
                role=NodeRole.POWER,
                gateway=self.GATEWAY,
                link=self.LINK_POLICY,
                capabilities=NodeCapabilities(
                    ollama=True,
                    gpu="RTX 4070 Ti 12Go",
                    cpu_cores=16,
                ),
                metadata={"adapter": "RJ45 lien direct"},
            )
            self._nodes["mini-pc"] = Node(
                name="mini-pc",
                ip="10.0.0.2",
                role=NodeRole.HEAD,
                gateway=self.GATEWAY,
                link=self.LINK_POLICY,
                capabilities=NodeCapabilities(
                    camera=True,
                    face_reco=True,
                    gpu="Radeon 780M",
                    cpu_cores=16,
                ),
                metadata={"adapter": "Realtek 2.5GbE lien direct"},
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

    def _ping(self, ip: str, timeout: float = 2.0) -> bool:
        return portable_ping(ip, timeout=timeout)

    def _check_link_policy(self, node: Node) -> dict:
        """Garde RJ45 : IP doit être sur le subnet lien direct."""
        ok = node.ip.startswith(self.CLUSTER_SUBNET) and node.link == self.LINK_POLICY
        return {
            "rj45_only": ok,
            "gateway": node.gateway,
            "link": node.link,
            "subnet_ok": node.ip.startswith(self.CLUSTER_SUBNET),
        }

    def _check_ollama(self, ip: str, timeout: float = 2.0) -> bool:
        try:
            import urllib.request
            resp = urllib.request.urlopen(
                f"http://{ip}:11434/api/tags", timeout=timeout
            )
            return resp.status == 200
        except Exception:
            return False

    def healthcheck(self, name: str = None) -> dict:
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
        link = self._check_link_policy(node)
        reachable = self._ping(node.ip) if link["rj45_only"] else False
        result = {
            "name": node.name,
            "ip": node.ip,
            "role": node.role.value,
            "reachable": reachable,
            **link,
        }

        with self._lock:
            if reachable:
                node.state = NodeState.ONLINE
                node.last_seen = time.time()
            else:
                node.state = NodeState.OFFLINE

        if node.capabilities.ollama:
            result["ollama"] = self._check_ollama(node.ip) if reachable else False

        return result

    def start_auto_discovery(self, interval: float = 15.0):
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

    def status(self) -> dict:
        return {
            "nodes": len(self._nodes),
            "online": len(self.online()),
            "topology": "rj45_cluster",
            "core_nodes": ["pc-puissance", "mini-pc"],
            "gateway": self.GATEWAY,
            "link_policy": self.LINK_POLICY,
            "by_role": {
                role.value: len(self.by_role(role))
                for role in NodeRole
                if role != NodeRole.UNKNOWN
            },
            "list": [n.to_dict() for n in self._nodes.values()],
        }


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
