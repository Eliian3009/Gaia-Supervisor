"""
kernel/transport.py — Transport réseau entre nœuds Gaia (Volume 3).

Communication fiable Puissance (10.0.0.1) ↔ Mini-PC (10.0.0.2) :
  - HTTP léger stdlib (ThreadingHTTPServer + urllib), zéro dépendance externe
  - Heartbeat périodique avec détection de perte de lien
  - Outbox persistée (state/transport_outbox.json) + replay après reconnexion
  - Format de message standardisé {id, type, payload, ts} (kernel/eventbus)

NORME : aucun IP/port/chemin en dur — tout passe par gaia_common (gc.cfg /
gc.path), avec défauts locaux documentés (ex: gc.cfg('peer_ip', '10.0.0.2')).
Les défauts ne sont que des valeurs de repli ; la source de vérité est
D:\\Gaia\\config\\gaia.json.

Clés de config (gc.cfg) :
    peer_ip            IP du nœud pair (défaut 10.0.0.2 = Mini-PC)
    peer_port          port HTTP du pair (défaut 8701)
    transport_port     port d'écoute local (défaut 8701)
    transport_host     adresse d'écoute locale (défaut 0.0.0.0)
    heartbeat_interval période heartbeat en s (défaut 5.0)
    heartbeat_timeout  silence avant déclaration de perte de lien (défaut 15.0)
    transport_outbox_max  taille max de l'outbox (défaut 5000)
"""

from __future__ import annotations

import json
import os
import socket
import threading
import time
from enum import Enum
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable, List, Optional

try:
    from .eventbus import make_message, parse_message
except ImportError:  # import direct (tests top-level) : module seul
    from eventbus import make_message, parse_message

try:
    import gaia_common as _gc
except Exception:  # pragma: no cover — fallback silencieux (module testable seul)
    _gc = None

try:
    import state_store as _ss  # persistance fiable outbox (Volume 7)
except Exception:  # pragma: no cover — module testable seul
    _ss = None


class LinkState(Enum):
    """État du lien réseau vers le nœud pair."""
    UNKNOWN = "unknown"
    UP = "up"
    DOWN = "down"


class PeerTransport:
    """Transport fiable vers le nœud pair : serveur local + client heartbeat.

    Chaque nœud du cluster lance son propre PeerTransport :
      - un serveur HTTP local reçoit /heartbeat et /message du pair,
      - un thread heartbeat POST /heartbeat au pair toutes les `heartbeat_interval`
        secondes et bascule link UP/DOWN selon `heartbeat_timeout` de silence,
      - `send()` écrit le message dans l'outbox persistée AVANT l'envoi et ne l'en
        retire qu'après ACK du pair : tout message non traité est rejoué
        automatiquement à la reconnexion (replay Volume 3).

    Thread-safe : toutes les mutations d'état sont sous RLock.
    """

    def __init__(self, bus: Any = None, *, peer_ip: Optional[str] = None,
                 peer_port: Optional[int] = None, listen_port: Optional[int] = None,
                 listen_host: Optional[str] = None,
                 heartbeat_interval: Optional[float] = None,
                 heartbeat_timeout: Optional[float] = None,
                 outbox_path: Optional[str] = None,
                 node_name: Optional[str] = None):
        self._bus = bus
        # Config 100% via gaia_common (aucun IP/port/chemin en dur)
        self.peer_ip = peer_ip or self._cfg("peer_ip", "10.0.0.2")
        self.peer_port = int(peer_port or self._cfg("peer_port", 8701))
        self.listen_port = int(listen_port or self._cfg("transport_port", 8701))
        self.listen_host = listen_host or self._cfg("transport_host", "0.0.0.0")
        self.heartbeat_interval = float(
            heartbeat_interval or self._cfg("heartbeat_interval", 5.0))
        self.heartbeat_timeout = float(
            heartbeat_timeout or self._cfg("heartbeat_timeout", 15.0))
        self.node_name = node_name or self._cfg("node_name", socket.gethostname())
        # Timeout HTTP court : le heartbeat reste réactif sur lien mort
        self._http_timeout = min(3.0, max(1.0, self.heartbeat_interval))
        self._outbox_max = int(self._cfg("transport_outbox_max", 5000))
        if outbox_path is None:
            outbox_path = str(self._state_dir() / "transport_outbox.json")
        self.outbox_path = Path(outbox_path)

        self._lock = threading.RLock()
        self._stop = threading.Event()
        self._server: Optional[ThreadingHTTPServer] = None
        self._server_thread: Optional[threading.Thread] = None
        self._heartbeat_thread: Optional[threading.Thread] = None
        self.link = LinkState.UNKNOWN
        self.last_seen: float = 0.0
        self.sent: int = 0
        self.received: int = 0
        self._outbox: List[dict] = []

    # ── Config helpers (gaia_common avec repli sûr) ──────────────

    @staticmethod
    def _cfg(key: str, default: Any) -> Any:
        if _gc is not None and hasattr(_gc, "cfg"):
            try:
                return _gc.cfg(key, default)
            except Exception:
                pass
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

    # ── Cycle de vie ────────────────────────────────────────────

    def start(self) -> "PeerTransport":
        """Démarre le serveur local + le thread heartbeat (idempotent)."""
        self._stop = threading.Event()  # permet un redémarrage propre
        self._load_outbox()
        self._start_server()
        self._heartbeat_thread = threading.Thread(
            target=self._heartbeat_loop, name="transport-heartbeat", daemon=True)
        self._heartbeat_thread.start()
        self._emit("transport.started", self.status())
        return self

    def stop(self):
        """Arrêt propre : heartbeat arrêté, serveur fermé, outbox persistée."""
        self._stop.set()
        if self._server is not None:
            try:
                self._server.shutdown()
            except Exception:
                pass
            try:
                self._server.server_close()
            except Exception:
                pass
        if self._heartbeat_thread is not None and self._heartbeat_thread.is_alive():
            self._heartbeat_thread.join(timeout=2.0)
        self._save_outbox()  # les messages non ACKés survivent au redémarrage

    # ── API publique ────────────────────────────────────────────

    def send(self, msg_type: str, payload: Any = None, *,
             persist: bool = True, timeout: Optional[float] = None) -> str:
        """Envoie un message structuré au pair. Retourne son id.

        Fiabilité : le message est écrit dans l'outbox persistée AVANT l'envoi
        et n'en est retiré qu'après ACK du pair. Si le lien est down, il reste
        dans l'outbox et sera rejoué automatiquement à la reconnexion.
        """
        msg = make_message(msg_type, payload)
        with self._lock:
            if persist:
                self._outbox.append(msg)
                self._trim_outbox_locked()
                self._save_outbox()
            ok = False
            if self.link != LinkState.DOWN:
                ok = self._http_post("/message", msg, timeout=timeout)
            if ok:
                self._remove_from_outbox_locked(msg["id"])
                self._save_outbox()
                self.sent += 1
        self._emit("transport.sent",
                   {"id": msg["id"], "type": msg_type, "ok": ok})
        return msg["id"]

    def status(self) -> dict:
        """État complet du transport (link, compteurs, outbox)."""
        with self._lock:
            return {
                "ok": True,
                "transport": "http",
                "node": self.node_name,
                "peer": f"{self.peer_ip}:{self.peer_port}",
                "listen": f"{self.listen_host}:{self.listen_port}",
                "link": self.link.value,
                "last_seen": round(self.last_seen, 1) if self.last_seen else None,
                "sent": self.sent,
                "received": self.received,
                "outbox": len(self._outbox),
                "heartbeat_interval": self.heartbeat_interval,
                "heartbeat_timeout": self.heartbeat_timeout,
            }

    # ── Serveur HTTP local ──────────────────────────────────────

    def _start_server(self):
        # Sous-classe bindée : BaseRequestHandler.__init__ n'accepte pas de
        # kwarg supplémentaire, on injecte `transport` via l'attribut de classe.
        handler_cls = type(
            "_TransportHandlerBound", (_TransportHandler,),
            {"transport": self})
        self._server = ThreadingHTTPServer(
            (self.listen_host, self.listen_port), handler_cls)
        self._server.daemon_threads = True
        self._server_thread = threading.Thread(
            target=self._server.serve_forever, name="transport-http", daemon=True)
        self._server_thread.start()

    def _on_heartbeat_received(self):
        """Le pair nous ping : on note sa dernière activité."""
        with self._lock:
            self.last_seen = time.time()

    def _on_message_received(self, msg: dict):
        """Message reçu du pair → dispatch sur le bus local."""
        with self._lock:
            self.received += 1
        self._emit(msg.get("type", "transport.message"), msg.get("payload"))

    # ── Heartbeat & détection de perte de lien ──────────────────

    def _heartbeat_loop(self):
        while not self._stop.is_set():
            self._tick_heartbeat()
            self._stop.wait(self.heartbeat_interval)

    def _tick_heartbeat(self):
        ok = self._http_post("/heartbeat",
                             {"node": self.node_name, "ts": time.time()})
        now = time.time()
        with self._lock:
            if ok:
                self.last_seen = now
                if self.link != LinkState.UP:
                    self._set_link_locked(LinkState.UP)
            elif self.link == LinkState.UP and (
                    now - self.last_seen) >= self.heartbeat_timeout:
                self._set_link_locked(LinkState.DOWN)

    def _set_link_locked(self, state: LinkState):
        """Transition d'état du lien (doit être appelé sous lock)."""
        changed = self.link != state
        self.link = state
        if not changed:
            return
        peer = f"{self.peer_ip}:{self.peer_port}"
        if state == LinkState.UP:
            self._emit("link.up",
                       {"peer": peer, "outbox": len(self._outbox)})
            self._replay_outbox_locked()  # reconnexion → replay des non traités
        elif state == LinkState.DOWN:
            self._emit("link.down",
                       {"peer": peer, "since": self.last_seen})

    # ── Envoi HTTP & outbox (replay) ────────────────────────────

    def _http_post(self, path: str, data: dict,
                   timeout: Optional[float] = None) -> bool:
        """POST JSON vers le pair. Retourne True seulement sur HTTP 200."""
        import urllib.request
        url = f"http://{self.peer_ip}:{self.peer_port}{path}"
        body = json.dumps(data).encode("utf-8")
        req = urllib.request.Request(
            url, data=body, method="POST",
            headers={"Content-Type": "application/json; charset=utf-8"})
        try:
            with urllib.request.urlopen(
                    req, timeout=timeout or self._http_timeout) as resp:
                if resp.status != 200:
                    return False
                resp.read()
                return True
        except Exception:
            return False

    def _replay_outbox_locked(self):
        """Renvoie les messages non traités (appelé à la reconnexion)."""
        if not self._outbox:
            return
        pending = list(self._outbox)
        for msg in pending:
            if self._http_post("/message", msg):
                self._remove_from_outbox_locked(msg["id"])
        self._save_outbox()
        self._emit("transport.replayed",
                   {"count": len(pending) - len(self._outbox), "peer": self.peer_ip})

    def _remove_from_outbox_locked(self, msg_id: str):
        self._outbox = [m for m in self._outbox if m.get("id") != msg_id]

    def _trim_outbox_locked(self):
        """Borne la taille de l'outbox (FIFO, les plus vieux partent en premier)."""
        while len(self._outbox) > self._outbox_max:
            self._outbox.pop(0)

    # ── Persistance outbox (state/transport_outbox.json, atomique) ──

    def _load_outbox(self):
        """Recharge l'outbox via core/state_store (absent/corrompu → vide)."""
        try:
            data = _ss.read_json(self.outbox_path, default=None) if _ss else None
            if isinstance(data, dict):
                self._outbox = [m for m in data.get("messages", [])
                                if isinstance(m, dict) and m.get("id")]
            else:
                self._outbox = []  # absent/corrompu → outbox vide
        except Exception:
            self._outbox = []

    def _save_outbox(self):
        """Écriture atomique via core/state_store (tmp + rename, Volume 7)."""
        try:
            if _ss is not None:
                _ss.write_json(self.outbox_path, {"messages": self._outbox})
        except Exception:
            pass  # le transport ne plante jamais sur un souci d'écriture

    # ── Divers ──────────────────────────────────────────────────

    def _emit(self, event: str, data: Any):
        if self._bus is not None:
            try:
                self._bus.emit(event, data)
            except Exception:
                pass


class _TransportHandler(BaseHTTPRequestHandler):
    """Handler HTTP du transport : routes POST /heartbeat et /message."""

    transport: Optional[PeerTransport] = None

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0) or 0)
            raw = self.rfile.read(length) if length else b""
        except Exception:
            raw = b""
        body = raw.decode("utf-8", errors="replace")
        tr = self.transport
        if tr is None:
            self._reply({"ok": False, "error": "transport non initialisé"}, code=500)
            return
        if self.path == "/heartbeat":
            tr._on_heartbeat_received()
            self._reply({"ok": True, "ts": time.time(), "node": tr.node_name})
        elif self.path == "/message":
            msg = parse_message(body)
            if msg is None:
                self._reply({"ok": False, "error": "message invalide"}, code=400)
                return
            tr._on_message_received(msg)
            self._reply({"ok": True, "id": msg.get("id")})
        else:
            self._reply({"ok": False, "error": f"route inconnue: {self.path}"},
                        code=404)

    def _reply(self, data: dict, code: int = 200):
        payload = json.dumps(data).encode("utf-8")
        try:
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
        except Exception:
            pass  # socket fermé côté client : rien à répondre

    def log_message(self, *args):  # silence le serveur HTTP stdlib
        pass


# ── Singleton thread-safe (même pattern que get_bus / get_ipc) ──
_transport: Optional[PeerTransport] = None
_transport_lock = threading.Lock()


def get_transport(bus: Any = None, **kwargs) -> PeerTransport:
    """Retourne le transport singleton (création paresseuse, thread-safe).

    Exemple :
        from kernel.transport import get_transport
        tr = get_transport(bus=get_bus())
        tr.start()
        tr.send("vision.ready", {"camera": "ok"})
    """
    global _transport
    with _transport_lock:
        if _transport is None:
            _transport = PeerTransport(bus=bus, **kwargs)
        return _transport


def get_transport_if_exists() -> Optional[PeerTransport]:
    """Retourne le transport singleton SANS le créer (None si jamais instancié).

    Utilisé par kernel/node (ping via heartbeat) et le dispatcher Volume 5 :
    permet de lire l'état du lien sans effet de bord quand le kernel n'a pas
    démarré le transport.
    """
    return _transport


def reset_transport():
    """Réinitialise le singleton (principalement pour les tests)."""
    global _transport
    with _transport_lock:
        if _transport is not None:
            try:
                _transport.stop()
            except Exception:
                pass
        _transport = None
