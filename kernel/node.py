"""
kernel/node.py — Registre de nœuds du cluster Gaia-OS (Volume 4).

Topologie RÉELLE (source de vérité) : 2 nœuds physiques liés par RJ45 direct :
  - pc-puissance (10.0.0.1, role=compute) : PC Puissance, GPU RTX 4070 Ti,
    héberge Ollama + inference IA (compute lourd)
  - mini-pc (10.0.0.2, role=head) : Mini-PC Ryzen 9 + Radeon 780M,
    capture caméra, reconnaissance faciale, présence

vm-gaia a été SUPPRIMÉ définitivement — ne jamais le réintroduire.
Critère Volume 4 : 2 nœuds EXACTS, 0 entrée fantôme.

NORME : aucun IP/port/chemin en dur — tout vient de gaia_common (gc.cfg /
gc.path), avec défauts locaux documentés (ex: gc.cfg('peer_ip', '10.0.0.2')).
Les défauts ne sont que des valeurs de repli ; la source de vérité est
D:\\Gaia\\config\\gaia.json.

Clés de config (gc.cfg) :
    self_name        nom du nœud local (défaut pc-puissance)
    self_ip          IP du nœud local (défaut 10.0.0.1)
    self_role        rôle du nœud local (défaut compute)
    peer_name        nom du nœud pair (défaut mini-pc)
    peer_ip          IP du nœud pair (défaut 10.0.0.2)
    peer_role        rôle du nœud pair (défaut head si self=compute, sinon compute)
    compute_gpu / compute_cpu_cores / compute_ram_gb   capacités Puissance
    head_gpu / head_cpu_cores / head_ram_gb            capacités Mini-PC
    ping_timeout       timeout ping en s (défaut 2.0, cf. gaia_common)
    ollama_port        port Ollama du nœud compute (défaut 11434)
    nodes_state_file   nom du fichier d'état persisté (défaut nodes.json)

Persistance : state/nodes.json (gc.path('state')) — rechargé au boot
(configure_defaults), réécrit à chaque changement d'état via
core/state_store (écriture atomique + versionnage, Volume 7).
"""

from __future__ import annotations

import os
import platform
import subprocess
import threading
import time
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Optional

try:
    import gaia_common as _gc
except Exception:  # pragma: no cover — fallback silencieux (module testable seul)
    _gc = None

try:
    import state_store as _ss  # persistance fiable (Volume 7)
except Exception:  # pragma: no cover — module testable seul
    _ss = None


class NodeRole(Enum):
    HEAD = "head"      # Mini-PC : capture, sensors, présence
    COMPUTE = "compute"  # PC Puissance : Ollama, compute lourd (ex-"power")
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
    gateway: str = ""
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
    """Registre des nœuds (Volume 4) : 2 nœuds exacts, ping, status, persistance."""

    LINK_POLICY = "rj45_only"

    def __init__(self):
        self._nodes: dict[str, Node] = {}
        self._lock = threading.Lock()
        self._running = False
        self._thread: Optional[threading.Thread] = None

    # ── Config helpers (gaia_common avec repli sûr, pattern kernel/transport) ──

    @staticmethod
    def _cfg(key: str, default: Any) -> Any:
        if _gc is not None and hasattr(_gc, "cfg"):
            try:
                return _gc.cfg(key, default)
            except Exception:
                pass
        return default

    @staticmethod
    def _int_cfg(key: str, default: int) -> int:
        try:
            return int(NodeRegistry._cfg(key, default))
        except (TypeError, ValueError):
            return default

    @staticmethod
    def _float_cfg(key: str, default: float) -> float:
        try:
            return float(NodeRegistry._cfg(key, default))
        except (TypeError, ValueError):
            return default

    @staticmethod
    def _state_dir() -> Path:
        """state/ sous GAIA_BASE (gc.path) — jamais de chemin en dur."""
        if _gc is not None and hasattr(_gc, "path"):
            try:
                return _gc.path("state")
            except Exception:
                pass
        base = os.environ.get("GAIA_BASE", str(Path.cwd()))
        return Path(base) / "state"

    def _nodes_file(self) -> Path:
        return self._state_dir() / str(self._cfg("nodes_state_file", "nodes.json"))

    # ── Topologie (Volume 4 : exactement 2 nœuds, 0 entrée fantôme) ──────────

    def configure_defaults(self):
        """Topo réelle : 2 PC physiques, câble RJ45 direct, pas de VM.

        Tout IP/rôle/capacité vient de gaia_common (gc.cfg) ; les défauts des
        appels cfg() sont les valeurs de repli documentées (correctes sur le PC
        Puissance ; sur le Mini-PC, gaia.json définit self_* / peer_*).
        L'état runtime persisté (state/nodes.json) est rechargé ensuite.
        """
        self_ip = str(self._cfg("self_ip", "10.0.0.1"))
        peer_ip = str(self._cfg("peer_ip", "10.0.0.2"))
        self_role = str(self._cfg("self_role", "compute"))
        peer_role = str(self._cfg(
            "peer_role",
            "head" if self_role == "compute" else "compute"))
        self_name = str(self._cfg("self_name", "pc-puissance"))
        peer_name = str(self._cfg("peer_name", "mini-pc"))
        # Passerelle du cluster = le nœud compute (Puissance), RJ45 direct
        gateway = self_ip if self_role == "compute" else peer_ip

        with self._lock:
            self._nodes.clear()
            self._nodes[self_name] = Node(
                name=self_name,
                ip=self_ip,
                role=self._role_of(self_role),
                gateway=gateway,
                link=self.LINK_POLICY,
                capabilities=self._capabilities_for(self_role),
                metadata={"adapter": "RJ45 lien direct"},
            )
            self._nodes[peer_name] = Node(
                name=peer_name,
                ip=peer_ip,
                role=self._role_of(peer_role),
                gateway=gateway,
                link=self.LINK_POLICY,
                capabilities=self._capabilities_for(peer_role),
                metadata={"adapter": "RJ45 lien direct"},
            )
        self._load_persisted()

    @staticmethod
    def _role_of(role: str) -> NodeRole:
        try:
            return NodeRole(role)
        except ValueError:
            return NodeRole.UNKNOWN

    def _capabilities_for(self, role: str) -> NodeCapabilities:
        """Capacités par rôle, avec overrides config {role}_gpu/_cpu_cores/_ram_gb."""
        if role == "compute":
            return NodeCapabilities(
                ollama=True,
                gpu=str(self._cfg("compute_gpu", "RTX 4070 Ti 12Go")),
                cpu_cores=self._int_cfg("compute_cpu_cores", 16),
                ram_gb=self._float_cfg("compute_ram_gb", 0.0),
            )
        if role == "head":
            return NodeCapabilities(
                camera=True,
                face_reco=True,
                gpu=str(self._cfg("head_gpu", "Radeon 780M")),
                cpu_cores=self._int_cfg("head_cpu_cores", 16),
                ram_gb=self._float_cfg("head_ram_gb", 16.0),
            )
        return NodeCapabilities()

    # ── API Volume 4 : list / ping / status ────────────────────────────────

    def list(self) -> list[dict]:
        """Les 2 nœuds exacts du cluster, sous forme de dicts."""
        with self._lock:
            return [n.to_dict() for n in self._nodes.values()]

    def get(self, name: str) -> Optional[Node]:
        return self._nodes.get(name)

    def all(self) -> dict[str, Node]:
        return dict(self._nodes)

    def by_role(self, role: NodeRole) -> list[Node]:
        return [n for n in self._nodes.values() if n.role == role]

    def online(self) -> list[Node]:
        return [n for n in self._nodes.values() if n.is_online()]

    def ping(self, name: str, timeout: Optional[float] = None) -> dict:
        """Ping un nœud : lien transport (heartbeat Volume 3) si dispo, sinon ICMP.

        Retourne {ok, name, ip, role, alive, method, state, last_seen} avec
        method = "transport" (heartbeat du pair) ou "icmp".
        """
        node = self._nodes.get(name)
        if node is None:
            return {"ok": False, "error": f"nœud '{name}' inconnu"}
        t = float(timeout if timeout is not None
                  else self._cfg("ping_timeout", 2.0))

        link = self._transport_link_for(node.ip)
        if link is not None:
            alive = link[0] == "up"
            method = "transport"
        else:
            alive = self._ping(node.ip, timeout=t)
            method = "icmp"

        with self._lock:
            prev = node.state
            node.state = NodeState.ONLINE if alive else NodeState.OFFLINE
            if alive:
                node.last_seen = time.time()
            changed = node.state != prev
        if changed:
            self._persist()  # état mis à jour → persistance sur changement

        return {
            "ok": True,
            "name": node.name,
            "ip": node.ip,
            "role": node.role.value,
            "alive": alive,
            "method": method,
            "state": node.state.value,
            "last_seen": round(node.last_seen, 1) if node.last_seen else None,
        }

    def status(self, name: Optional[str] = None) -> dict:
        """Statut agrégé du cluster, ou d'un nœud précis (alive + capacités).

        - status()          → agrégat {nodes, online, by_role, list, ...}
        - status('mini-pc') → {ok, name, ip, role, state, alive,
                                last_seen, gateway, link, capabilities}
        """
        if name:
            node = self._nodes.get(name)
            if node is None:
                return {"ok": False, "error": f"nœud '{name}' inconnu"}
            if node.state == NodeState.UNKNOWN:
                self.ping(name)  # premier état connu : mesure en direct
            return {
                "ok": True,
                "name": node.name,
                "ip": node.ip,
                "role": node.role.value,
                "state": node.state.value,
                "alive": node.is_online(),
                "last_seen": round(node.last_seen, 1) if node.last_seen else None,
                "gateway": node.gateway,
                "link": node.link,
                "capabilities": node.capabilities.to_dict(),
            }

        self_ip = str(self._cfg("self_ip", "10.0.0.1"))
        return {
            "nodes": len(self._nodes),
            "online": len(self.online()),
            "topology": "rj45_2nodes",
            "core_nodes": sorted(self._nodes.keys()),
            "gateway": self_ip,
            "link_policy": self.LINK_POLICY,
            "by_role": {
                role.value: len(self.by_role(role))
                for role in NodeRole
                if role != NodeRole.UNKNOWN
            },
            "list": self.list(),
        }

    # ── Ping ICMP / lien transport / healthcheck ───────────────────────────

    def _ping(self, ip: str, timeout: float = 2.0) -> bool:
        return portable_ping(ip, timeout=timeout)

    def _transport_link_for(self, node_ip: str) -> Optional[tuple]:
        """(link, last_seen) du transport heartbeat s'il est dispo pour ce pair.

        N'instancie PAS le transport (singleton existant uniquement) : sans
        effet de bord quand le kernel n'a pas démarré le transport.
        """
        try:
            from .transport import get_transport_if_exists, LinkState
            tr = get_transport_if_exists()
            if (tr is not None and tr.peer_ip == node_ip
                    and tr.link != LinkState.UNKNOWN):
                return tr.link.value, tr.last_seen
        except Exception:
            pass
        return None

    def _check_link_policy(self, node: Node) -> dict:
        """Garde RJ45 : IP doit être sur le subnet lien direct (dérivé de self_ip)."""
        subnet = self._self_subnet()
        ok = node.ip.startswith(subnet) and node.link == self.LINK_POLICY
        return {
            "rj45_only": ok,
            "gateway": node.gateway,
            "link": node.link,
            "subnet_ok": node.ip.startswith(subnet),
        }

    def _self_subnet(self) -> str:
        self_ip = str(self._cfg("self_ip", "10.0.0.1"))
        parts = self_ip.split(".")
        return ".".join(parts[:3]) + "." if len(parts) == 4 else "10.0.0."

    def _check_ollama(self, ip: str, timeout: float = 2.0) -> bool:
        port = int(self._cfg("ollama_port", 11434))
        try:
            import urllib.request
            resp = urllib.request.urlopen(
                f"http://{ip}:{port}/api/tags", timeout=timeout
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
            prev = node.state
            if reachable:
                node.state = NodeState.ONLINE
                node.last_seen = time.time()
            else:
                node.state = NodeState.OFFLINE
            changed = node.state != prev
        if changed:
            self._persist()

        if node.capabilities.ollama:
            result["ollama"] = self._check_ollama(node.ip) if reachable else False

        return result

    # ── Découverte dynamique (V110 : Edge Farm, N nœuds) ──────────────────

    def add_node(self, name: str, ip: str, role: str = "unknown",
                 capabilities: Optional[NodeCapabilities] = None,
                 gateway: str = "", link: str = "rj45_only") -> Node:
        """Ajoute un nœud à chaud (Edge Farm). RJ45-only : IP doit être sur le
        subnet lien direct ; sinon ValueError (garde rj45_only respectée).

        Retourne le Node créé. Persiste l'état.
        """
        if not name or not ip:
            raise ValueError("name et ip requis")
        subnet = self._self_subnet()
        if not ip.startswith(subnet):
            raise ValueError(
                f"IP {ip} hors subnet RJ45 {subnet}* (garde rj45_only)"
            )
        with self._lock:
            if name in self._nodes:
                # mise à jour en place si déjà présent
                node = self._nodes[name]
                node.ip = ip
                node.role = self._role_of(role)
                if capabilities is not None:
                    node.capabilities = capabilities
                if gateway:
                    node.gateway = gateway
                node.link = link
            else:
                node = Node(
                    name=name,
                    ip=ip,
                    role=self._role_of(role),
                    capabilities=capabilities or NodeCapabilities(),
                    gateway=gateway or self._gateway_default(),
                    link=link,
                    metadata={"adapter": "RJ45 lien direct", "discovered": True},
                )
                self._nodes[name] = node
        self._persist()
        return node

    def remove_node(self, name: str) -> bool:
        """Retire un nœud (sauf les 2 nœuds canoniques : pc-puissance / mini-pc)."""
        with self._lock:
            node = self._nodes.get(name)
            if node is None:
                return False
            if not node.metadata.get("discovered", False):
                # nœud canonique (Volume 4) — interdit de retirer
                raise ValueError(
                    f"nœud canonique '{name}' non retirable (topologie fixe)"
                )
            del self._nodes[name]
        self._persist()
        return True

    def _gateway_default(self) -> str:
        self_ip = str(self._cfg("self_ip", "10.0.0.1"))
        self_role = str(self._cfg("self_role", "compute"))
        return self_ip if self_role == "compute" else str(self._cfg("peer_ip", "10.0.0.2"))

    def discover_rj45(self, timeout: float = 0.8, max_nodes: int = 16) -> list[Node]:
        """Découverte RJ45 : scan du subnet lien direct (dérivé de self_ip),
        ping ICMP sur chaque IP, ajoute les hôtes vivants inconnus.

        Ne scanne JAMAIS le Wi-Fi (garde rj45_only). Retourne la liste des
        nouveaux nœuds découverts. Idempotent (ré-exécutable sans doublon).
        """
        subnet = self._self_subnet()
        base = subnet + "%d"
        found: list[Node] = []
        scanned = 0
        for i in range(1, 255):
            if scanned >= max_nodes * 4:  # borne de sécurité scan
                break
            ip = base % i
            # skip self + déjà connus
            with self._lock:
                if any(n.ip == ip for n in self._nodes.values()):
                    continue
            if self._ping(ip, timeout=timeout):
                scanned += 1
                name = f"node-{ip.split('.')[-1]}"
                try:
                    node = self.add_node(name, ip, role="unknown")
                    found.append(node)
                except ValueError:
                    continue  # hors politique (ne devrait pas arriver sur subnet)
            else:
                scanned += 1
        return found

    def dispatch_by_capability(self, capability: str) -> Optional[Node]:
        """Routage Edge Farm (fondation V111 offload) : retourne le 1er nœud
        en ligne possédant `capability` (ex: 'ollama', 'camera', 'face_reco').

        Ordre : nœuds en ligne d'abord, puis par rôle compute (Puissance) en
        priorité pour le compute lourd. Retourne None si aucun ne matche.
        """
        candidates = [
            n for n in self.online()
            if getattr(n.capabilities, capability, False)
        ]
        if not candidates:
            return None
        # priorité compute > head > autres
        candidates.sort(key=lambda n: 0 if n.role == NodeRole.COMPUTE else (1 if n.role == NodeRole.HEAD else 2))
        return candidates[0]

    # ── Découverte périodique ──────────────────────────────────────────────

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

    # ── Persistance (state/nodes.json, atomique) ───────────────────────────

    def _load_persisted(self):
        """Recharge l'état runtime (state/last_seen) depuis state/nodes.json.

        Ne restaure QUE les 2 nœuds canoniques : toute entrée inconnue du
        fichier est ignorée (0 entrée fantôme, vm-gaia exclu).
        Lecture via core/state_store : fichier absent/corrompu → topologie
        canonique seule (avertissement loggé par state_store).
        """
        try:
            if _ss is None:
                return
            data = _ss.read_json(self._nodes_file(), default=None)
            if not isinstance(data, dict):
                return  # absent/corrompu → topologie canonique seule
            for entry in data.get("nodes", []):
                node = self._nodes.get(entry.get("name"))
                if node is None:
                    continue  # entrée fantôme → ignorée
                if entry.get("state") in ("online", "offline", "degraded"):
                    node.state = NodeState(entry["state"])
                try:
                    node.last_seen = float(entry.get("last_seen") or 0.0)
                except (TypeError, ValueError):
                    node.last_seen = 0.0
        except Exception:
            pass  # fichier corrompu/absent → topologie canonique seule

    def _persist(self):
        """Écriture atomique de state/nodes.json via core/state_store."""
        try:
            if _ss is None:
                return
            _ss.write_json(
                self._nodes_file(),
                {"saved_at": round(time.time(), 1), "nodes": self.list()},
            )
        except Exception:
            pass  # le registre ne plante jamais sur un souci d'écriture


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
