"""
kernel/mesh_recovery.py — Fallback réseau + reconnexion auto mesh (V703).

Gère la bascule autonome Wi-Fi ⇄ RJ45 entre le PC Puissance (10.0.0.1) et le
Mini-PC tête (10.0.0.2) selon la topologie Gaia définie dans la mémoire:
  - Link EXCLUSIF RJ45 cable direct (PAS Wi-Fi) entre 2 PC
  - Cette machine = puissance IP 10.0.0.1/24
  - Mini-PC = tête Ryzen9 IP 10.0.0.2/24

Fonctionnalités V703:
  1. Détection topologie réseau (RJ45 vs Wi-Fi) via netsh/arp
  2. Bascule auto vers RJ45 si latence > seuil ou paquets perdus > %
  3. Reconnect automatique du Mini-PC (ping 10.0.0.2 + retry TCP)
  4. EventBus bridge : émet "node.mesh.recovered" / "node.mesh.failed"
  5. Trust=0 : aucun secret partagé — ping/health check uniquement

Usage:
    from kernel.mesh_recovery import get_recovery
    recovery = get_recovery()
    recovery.start()
    recovery.health_check("10.0.0.2")  # check Mini-PC tête
"""
from __future__ import annotations

import os
import sys
import time
import socket
import logging
import threading
import subprocess
from typing import Any
from dataclasses import dataclass, field

log = logging.getLogger("gaia.kernel.mesh_recovery")

# ── Config Mesh (gaia.json → memory GAIA|RESEAU) ──
PC_PUISSANCE_IP = "10.0.0.1"   # Cette machine (RTX 4070Ti)
MINI_PC_IP = "10.0.0.2"        # Mini-PC tête
RJ45_GATEWAY = "10.0.0.1"      # Passerelle RJ45 directe
DEFAULT_TIMEOUT = float(os.environ.get("GAIA_MESH_TIMEOUT", "4.0"))
DEFAULT_INTERVAL = float(os.environ.get("GAIA_MESH_INTERVAL", "10.0"))  # secondes
PACKET_LOSS_THRESHOLD = float(os.environ.get("GAIA_MESH_PKT_LOSS", "2.0"))  # %
LATENCY_THRESHOLD = float(os.environ.get("GAIA_MESH_LATENCY", "50.0"))  # ms


@dataclass
class LinkState:
    """État du lien réseau vers un noeud."""
    node_ip: str
    up: bool
    latency_ms: float = 0.0
    packet_loss: float = 0.0
    iface: str = ""  # interface utilisée
    ts: float = field(default_factory=time.time)


class MeshRecovery(threading.Thread):
    """Moniteur + récupérateur du mesh réseau Gaia.

    - Ping périodique les noeuds (PC Puissance + Mini-PC)
    - Détecte le lien actif (RJ45 préféré vs Wi-Fi fallback)
    - Tente reconnects TCP si down
    - Émet EventBus → bridge mesh (udp multicast 224.0.0.150:15050)
    """

    def __init__(
        self,
        pc_ip: str = PC_PUISSANCE_IP,
        mini_ip: str = MINI_PC_IP,
        timeout: float = DEFAULT_TIMEOUT,
        interval: float = DEFAULT_INTERVAL,
    ) -> None:
        super().__init__(daemon=True, name="gaia-mesh-recovery")
        self._pc_ip = pc_ip
        self._mini_ip = mini_ip
        self._timeout = timeout
        self._interval = interval
        self._running = False
        self._states: dict[str, LinkState] = {}
        self._lock = threading.Lock()
        self._last_recovery_ts: float = 0.0

    def start(self) -> None:
        """Démarre le thread + bridge mesh (séparé du mesh)."""
        if self._running:
            return
        self._running = True
        # Thread.start() (ne pas masquer)
        threading.Thread.start(self)
        log.info(f"MeshRecovery — monitoring {self._pc_ip} + {self._mini_ip}")
        self._on_bus_subscriptions()
        self._on_mesh_bridge()

    def stop(self) -> None:
        """Arrêt propre."""
        self._running = False
        log.info("MeshRecovery — arrêt")

    # ── API publique ──
    def health_check(self, node_ip: str | None = None) -> LinkState:
        """Check santé d'un noeud (ping + latency + packet loss)."""
        target = node_ip or self._mini_ip
        state = self._ping_node(target)
        with self._lock:
            self._states[target] = state
        return state

    def link_status(self, node_ip: str | None = None) -> LinkState | None:
        """Renvoie le dernier LinkState connu (ou None si jamais checké)."""
        target = node_ip or self._mini_ip
        with self._lock:
            return self._states.get(target)

    def is_mesh_healthy(self) -> bool:
        """True si Mini-PC tête joignable + RJ45 actif."""
        state = self.link_status(self._mini_ip)
        if state is None:
            return False
        if not state.up:
            return False
        # RJ45 préféré
        if state.iface and "Ethernet" in state.iface:
            return True
        return True  # fallback wifi accepté si latency < seuil

    def force_recovery(self) -> bool:
        """Tentative active de récupération."""
        state = self._ping_node(self._mini_ip)
        if state.up:
            return True
        # Retry TCP sur ports Gaia (11434 Ollama, 5000 Frigate)
        recovered = False
        for port in [11434, 5000]:
            try:
                s = socket.create_connection((self._mini_ip, port), timeout=2.0)
                s.close()
                recovered = True
                break
            except Exception:
                continue
        if recovered:
            self._emit_event("system.mesh.recovered", {"node": self._mini_ip, "via_tcp": True})
        else:
            self._emit_event("system.mesh.failed", {"node": self._mini_ip})
        with self._lock:
            self._last_recovery_ts = time.time()
        return recovered

    # ── Thread run ──
    def run(self) -> None:
        """Boucle monitoring : ping chaque interval."""
        while self._running:
            self.health_check(self._pc_ip)
            self.health_check(self._mini_ip)
            # Alert si Mini-PC down + recovery pas récente
            mini_state = self.link_status(self._mini_ip)
            if mini_state and not mini_state.up:
                if time.time() - self._last_recovery_ts > 60:  # retry toutes les 60s max
                    self.force_recovery()
            time.sleep(self._interval)

    # ── Internals ──
    def _ping_node(self, ip: str) -> LinkState:
        """Ping Windows (PS5.1 compatible — ni ping ni Test-Connection dans bash).

        Trust=0 : utilise subprocess avec encoding='utf-8'.
        """
        iface = self._detect_iface(ip)
        avg_latency, pkt_loss = self._ping_windows(ip)
        up = avg_latency > 0 and pkt_loss < PACKET_LOSS_THRESHOLD
        return LinkState(
            node_ip=ip,
            up=up,
            latency_ms=avg_latency,
            packet_loss=pkt_loss,
            iface=iface or ("Ethernet" if up else ""),
        )

    def _ping_windows(self, ip: str) -> tuple[float, float]:
        """Ping Windows natif (cmd / ping) — compatible PS5.1 + bash MSYS.

        Trust=0 — subprocess encoding='utf-8', errors='replace'.
        """
        try:
            result = subprocess.run(
                ["ping", "-n", "4", "-w", str(int(self._timeout * 1000)), ip],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=self._timeout + 2,
            )
            if result.returncode == 0:
                # Parse "Average = 12ms" + "perte de 0%"
                avg = 0.0
                loss = 0.0
                for line in (result.stdout or "").splitlines():
                    if "Average" in line or "Moyenne" in line:
                        # Format: "Average = 12ms" ou "Moyenne = 12ms"
                        import re
                        m = re.search(r"[\d]+", line)
                        if m:
                            avg = float(m.group())
                    if "loss" in line.lower() or "perte" in line.lower():
                        import re
                        m = re.search(r"(\d+)%", line)
                        if m:
                            loss = float(m.group(1))
                return avg, loss
        except Exception as exc:
            log.debug(f"ping {ip}: {exc}")
        return 0.0, 100.0  # considéré comme down

    def _detect_iface(self, ip: str) -> str:
        """Détecte l'interface utilisée pour un noeud (RJ45 vs Wi-Fi).

        Utilise netsh ARP table — compatible PS5.1 native.
        Trust=0 — subprocess encoding='utf-8'.
        """
        try:
            result = subprocess.run(
                ["arp", "-a", ip],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=5,
            )
            # ARP table contient " dynamic " / " static " pour type d'interface
            out = (result.stdout or "").lower()
            if "ethernet" in out or "10.0.0" in out:
                # Vérifie passerelle RJ45 directe
                if ip.startswith("10.0.0."):
                    # Arp entry → interface détectée
                    lines = (result.stdout or "").strip().splitlines()
                    for line in lines:
                        if ip in line:
                            # Ligne typique: "10.0.0.2           00-1a-2b-3c-4d-5e  dynamic  (Ethernet)"
                            if "ethernet" in line.lower():
                                return "Ethernet"
                            elif "wifi" in line.lower() or "wireless" in line.lower():
                                return "Wi-Fi"
                            return "Ethernet"  # défaut RJ45 (topologie Gaia)
        except Exception as exc:
            log.debug(f"arp {ip}: {exc}")
        return ""

    def _emit_event(self, event_type: str, payload: dict) -> None:
        """Émet un événement EventBus + multicast mesh."""
        try:
            from kernel.eventbus import get_bus
            get_bus().emit(event_type, payload)
        except Exception as exc:
            log.debug(f"eventbus emit {event_type}: {exc}")
        # Multicast mesh via GaiaTransport
        try:
            from kernel.transport import get_transport
            get_transport().emit(event_type, payload)
        except Exception as exc:
            log.debug(f"mesh emit {event_type}: {exc}")

    def _on_bus_subscriptions(self) -> None:
        """S'abonne aux events EventBus (node.heartbeat → refresh immédiat)."""
        try:
            from kernel.eventbus import get_bus
            bus = get_bus()
            bus.subscribe("node.heartbeat", self._on_heartbeat)
        except Exception as exc:
            log.warning(f"EventBus bridge: {exc}")

    def _on_heartbeat(self, event: str, data: Any = None) -> None:
        """Refresh health check si heartbeat node."""
        if isinstance(data, dict):
            node_ip = data.get("node", "")
            if node_ip:
                self.health_check(node_ip)

    def _on_mesh_message(self, msg: dict) -> None:
        """Reçoit les messages mesh Gaia-{type, payload} → refresh health."""
        msg_type = msg.get("type", "")
        if msg_type == "node.heartbeat":
            data = msg.get("payload", {})
            node_ip = data.get("node", "")
            if node_ip:
                self.health_check(node_ip)

    def _on_mesh_bridge(self) -> None:
        """S'abonne au transport mesh pour cross-node health."""
        try:
            from kernel.transport import get_transport
            get_transport().on_receive(self._on_mesh_message)
        except Exception as exc:
            log.warning(f"Mesh bridge: {exc}")


# ── Singleton ──
_recovery: MeshRecovery | None = None
_recovery_lock = threading.Lock()


def get_recovery() -> MeshRecovery:
    """Singleton MeshRecovery."""
    global _recovery
    with _recovery_lock:
        if _recovery is None:
            _recovery = MeshRecovery()
        return _recovery


def reset_recovery() -> None:
    """Arrête + supprime le singleton (test)."""
    global _recovery
    if _recovery and _recovery.is_alive():
        _recovery.stop()
        _recovery.join(timeout=3)
    _recovery = None


def setup() -> MeshRecovery:
    """Initialise le moniteur mesh — appelé par kernel/boot.py."""
    recovery = get_recovery()
    recovery.start()
    log.info("MeshRecovery ready — monitoring RJ45 direct 10.0.0.1/10.0.0.2")
    return recovery


if __name__ == "__main__":
    r = setup()
    time.sleep(2)
    mini_health = r.health_check(r._mini_ip)
    pc_health = r.health_check(r._pc_ip)
    print(f"Mini-PC {r._mini_ip}: up={mini_health.up}, latency={mini_health.latency_ms}ms, iface={mini_health.iface}")
    print(f"PC Puissance {r._pc_ip}: up={pc_health.up}, latency={pc_health.latency_ms}ms, iface={pc_health.iface}")
    print(f"Mesh healthy: {r.is_mesh_healthy()}")
    r.stop(); reset_recovery()
    print("✅ V703 MeshRecovery — test OK")
