"""
kernel/transport.py — Transport inter-nodes Gaia-OS (mesh RF45).

Connecte le EventBus local au mesh réseau (PC Puissance 10.0.0.1 ↔ Mini-PC 10.0.0.2)
via UDP multicast pour la diffusion des événements Gaia-{id, type, payload, ts}.

Trust=0 : aucun secret ne transite par le transport — seulement des événements
structurés (presence.detected, agenda.changed, backup.due, …).

Usage kernel (boot.py) :
    from kernel.transport import get_transport
    transport = get_transport()
    transport.start()        # écoute multicast
    transport.bridge_bus()   # EventBus local → multicast
"""
from __future__ import annotations

import json
import os
import socket
import threading
import time
import logging
from typing import Any, Optional

log = logging.getLogger("gaia.kernel.transport")

# ── Config Mesh ──
# Bind UDP = GAIA_TRANSPORT_PORT (défaut 15050). Ne PAS lire la clé JSON
# transport_port (8701 audit / peer_port) — ça remapperait silencieusement le Mini-PC.
DEFAULT_MULTICAST_GROUP = "224.0.0.150"  # Gaia multicast
DEFAULT_PORT = int(os.environ.get("GAIA_TRANSPORT_PORT", "15050"))
DEFAULT_TTL = 2  # local LAN only
SOCKET_RECV_TIMEOUT = 0.5  # s — boucle non-bloquante


def _make_msg(msg_type: str, payload: Any = None) -> dict:
    """Construit un message Gaia structuré."""
    from kernel.eventbus import make_message
    return make_message(msg_type, payload)


class GaiaTransport:
    """Transport UDP multicast inter-nodes Gaia-OS.

    - emit() : diffuse un message Gaia vers le mesh
    - start/stop() : gère l'écoute multicast sur thread daemon
    - bridge_bus() : relie le EventBus local au transport bidirectionnellement
    """

    def __init__(
        self,
        multicast_group: str = DEFAULT_MULTICAST_GROUP,
        port: int = DEFAULT_PORT,
        ttl: int = DEFAULT_TTL,
        *,
        node_name: str | None = None,
        peer_ip: str | None = None,
        peer_port: int | None = None,
        listen_port: int | None = None,
        **_kwargs: Any,
    ) -> None:
        # Bind UDP = `listen_port` (historique) ou `port` (défaut 15050).
        # `peer_port` (souvent 8701 JSON) n'est PAS le bind multicast.
        bind_port = int(listen_port) if listen_port is not None else port
        self._group = multicast_group
        self._port = bind_port
        self._ttl = ttl
        self.node_name = node_name or "gaia"
        self.peer_ip = peer_ip
        self.peer_port = peer_port
        self._sock_send: Optional[socket.socket] = None
        self._sock_recv: Optional[socket.socket] = None
        self._listen_thread: Optional[threading.Thread] = None
        self._running = False
        self._handlers: list = []
        self._lock = threading.Lock()
        self._last_seen: float = 0.0

    def status(self) -> dict:
        """État du lien pour observability / presets (pas le bind UDP)."""
        return {
            "ok": bool(self._running),
            "link": "up" if self._running else "down",
            "peer": f"{self.peer_ip}:{self.peer_port}" if self.peer_ip else None,
            "last_seen": self._last_seen,
            "node": self.node_name,
            "group": self._group,
            "port": self._port,
            "running": self._running,
        }

    def start(self) -> None:
        """Initialise les sockets réseau + démarre l'écoute."""
        if self._running:
            return
        self._running = True
        self._init_sockets()
        self._listen_thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._listen_thread.start()
        log.info("GaiaTransport — %s:%d écoute active", self._group, self._port)

    def stop(self) -> None:
        """Arrêt propre : ferme les sockets + join le thread d'écoute."""
        self._running = False
        for sock in (self._sock_recv, self._sock_send):
            if sock is not None:
                try:
                    sock.close()
                except Exception:
                    pass
        if self._listen_thread and self._listen_thread.is_alive():
            self._listen_thread.join(timeout=2)
        log.info("GaiaTransport — arrêt")

    def emit(self, msg_type: str, payload: Any = None) -> bool:
        """Diffuse un message Gaia vers le mesh (multicast)."""
        msg = _make_msg(msg_type, payload)
        if not self._sock_send:
            log.warning("emit() appelé avant start() — dispatch local seulement")
            self._dispatch(msg)
            return True
        try:
            data = json.dumps(msg, ensure_ascii=False, default=str).encode("utf-8")
            self._sock_send.sendto(data, (self._group, self._port))
            return True
        except Exception as exc:
            log.error("emit %s: %s", msg_type, exc)
            self._dispatch(msg)
            return False

    def send(self, msg_type: str, payload: Any = None, timeout: float = 3.0) -> str:
        """Alias preset_market / tests : emit + identifiant de message."""
        self.emit(msg_type, payload)
        return f"{msg_type}-{int(time.time() * 1000)}"

    def _dispatch(self, msg: dict) -> None:
        with self._lock:
            handlers = list(self._handlers)
        for handler in handlers:
            try:
                handler(msg)
            except Exception as exc:
                log.warning("handler: %s", exc)

    def on_receive(self, handler) -> None:
        """Enregistre un callback pour les messages reçus."""
        with self._lock:
            self._handlers.append(handler)

    def bridge_bus(self, bus=None) -> None:
        """Branche le EventBus local ↔ transport.

        - Multicast reçu → bus.emit(msg_type, payload)
        - bus.emit(event, data) → multicast émis
        """
        if bus is None:
            from kernel.eventbus import get_bus
            bus = get_bus()

        def _handler(msg: dict) -> None:
            try:
                bus.emit(msg.get("type", ""), msg.get("payload"))
            except Exception as exc:
                log.warning("bus.emit bridge: %s", exc)

        self.on_receive(_handler)

        def _bus_to_transport(event: str, data: Any = None) -> None:
            self.emit(event, data)

        bus.subscribe("*", _bus_to_transport)

    def _init_sockets(self) -> None:
        """Initialise le socket d'envoi (multicast TTL) et de réception (bind + membership)."""
        # Socket émetteur
        try:
            self._sock_send = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
            self._sock_send.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, self._ttl)
        except Exception as exc:
            log.error("Socket send init failed: %s", exc)
            self._sock_send = None

        # Socket récepteur
        try:
            self._sock_recv = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
            self._sock_recv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self._sock_recv.bind(("", self._port))
            group = socket.inet_aton(self._group)
            mreq = group + socket.inet_aton("0.0.0.0")  # join sur toutes les interfaces
            self._sock_recv.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)
            self._sock_recv.settimeout(SOCKET_RECV_TIMEOUT)
        except Exception as exc:
            log.error("Socket recv init failed: %s", exc)
            self._sock_recv = None

    def _listen_loop(self) -> None:
        """Boucle d'écoute non bloquante — dispatch les messages vers les handlers."""
        if self._sock_recv is None:
            return
        while self._running:
            try:
                data, _addr = self._sock_recv.recvfrom(8192)
                if not data:
                    continue
                msg = json.loads(data.decode("utf-8"))
                self._last_seen = time.time()
                with self._lock:
                    handlers = list(self._handlers)
                for handler in handlers:
                    try:
                        handler(msg)
                    except Exception as exc:
                        log.warning("handler %r on_recv: %s", getattr(handler, "__name__", handler), exc)
            except socket.timeout:
                continue
            except Exception as exc:
                if self._running:
                    log.debug("listen loop: %s", exc)


# ── Compat Symboles (kernel/__init__.py imports) ──
class LinkState:
    """État d'un lien réseau mesh (compat)."""
    UP = "up"
    DOWN = "down"
    DEGRADED = "degraded"

    def __init__(self, node_id: str, state: str = UP):
        self.node_id = node_id
        self.state = state


class PeerTransport(GaiaTransport):
    """Alias historique — mêmes kwargs que GaiaTransport (node_name, ports HTTP)."""


# ── Singleton ──
_transport: Optional[GaiaTransport] = None
_transport_lock = threading.Lock()


def get_transport() -> GaiaTransport:
    """Singleton GaiaTransport — un seul socket multicast par processus.

    Retourne un PeerTransport (sous-classe de GaiaTransport) pour la compat.
    """
    global _transport
    with _transport_lock:
        if _transport is None:
            _transport = PeerTransport()
        return _transport


def get_transport_if_exists() -> Optional[GaiaTransport]:
    """Singleton s'il est déjà créé — None sinon (preset_market)."""
    return _transport


def reset_transport() -> None:
    """Arrête + supprime le singleton (utile en test)."""
    global _transport
    if _transport is not None:
        _transport.stop()
    _transport = None


if __name__ == "__main__":
    t = get_transport()
    t.start()
    try:
        print(f"GaiaTransport — group={t._group}:{t._port}, running={t._running}")
        t.emit("system.heartbeat", {"node": "verify", "ts": time.time()})
        received: list = []
        t.on_receive(lambda msg: received.append(msg))
        time.sleep(1)
        print(f"Messages reçus: {received}")
    finally:
        t.stop()
