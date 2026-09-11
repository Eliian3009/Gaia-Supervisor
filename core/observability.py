"""core/observability.py — V145 : observabilité locale (2 nœuds temps réel).

Agrège l'état santé des DEUX nœuds du mesh (PC Puissance local + Mini-PC tête)
en un snapshot unique, rafraîchissable à chaud :

  - Local : modules/health_dash.snapshot() (face, voix, mémoire, domotique,
    agenda, matériel) + latence services (plugin_loader, intent_router, RAG).
  - Distant : sondage HTTP du Mini-PC via kernel.transport (heartbeat + ping)
    ou repli direct sur son endpoint /api/kernel/status si exposé.

Critère V145 : une coupure d'un service est visible en < 5 s dans l'UI.

Trust=0 : zéro dépendance réseau obligatoire (si le pair est down, le snapshot
le marque 'down' sans crasher), aucun chemin en dur (config peer_ip/peer_port).
"""
from __future__ import annotations

import http.client
import json
import os
import sys
import threading
import time
from typing import Any, Dict

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

# urllib.urlopen(timeout=) n'interrompt pas toujours le connect TCP Windows
# (ARP / SYN sans RST). On borne ici, et on court-circuite en test/sim.
_LIVE_CONNECT_CAP_S = 2.0
_OFFLINE_CONNECT_CAP_S = 0.25


def _offline_mode() -> bool:
    """pytest / GAIA_TEST_MODE / GAIA_SIM : aucun HTTP réel vers le mesh."""
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return True
    if os.environ.get("GAIA_SIM") == "1":
        return True
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return True
    return "pytest" in sys.modules


def _bounded_timeout(timeout: float, *, offline: bool | None = None) -> float:
    try:
        t = float(timeout)
    except (TypeError, ValueError):
        t = _LIVE_CONNECT_CAP_S
    if t <= 0:
        t = _OFFLINE_CONNECT_CAP_S
    cap = _OFFLINE_CONNECT_CAP_S if (offline if offline is not None else _offline_mode()) else _LIVE_CONNECT_CAP_S
    return min(t, cap)


def _offline_peer_stub() -> Dict[str, Any]:
    """Pair 'down' sans socket — pytest / GAIA_TEST_MODE / GAIA_SIM."""
    ip = (str(_cfg("peer_ip", "10.0.0.2") or "")).strip() or "10.0.0.2"
    try:
        port = int(_cfg("peer_port", 8701) or 8701)
    except (TypeError, ValueError):
        port = 8701
    return {
        "ok": False,
        "peer": ip,
        "port": port,
        "state": "down",
        "note": "test/sim: probe HTTP court-circuité",
    }


def _get_transport():
    try:
        from kernel.transport import get_transport_if_exists
        return get_transport_if_exists()
    except Exception:
        return None


def _http_heartbeat(ip: str, port: int, timeout: float) -> Dict[str, Any]:
    """GET /heartbeat avec timeout connect effectif (thread join, fiable Windows)."""
    box: Dict[str, Any] = {}

    def _run() -> None:
        try:
            conn = http.client.HTTPConnection(str(ip), int(port), timeout=timeout)
            try:
                conn.request("GET", "/heartbeat")
                resp = conn.getresponse()
                raw = resp.read(65536)
                if resp.status >= 400:
                    raise OSError(f"HTTP {resp.status}")
                box["body"] = json.loads(raw.decode("utf-8", errors="replace"))
            finally:
                conn.close()
        except Exception as exc:
            box["error"] = exc

    th = threading.Thread(target=_run, daemon=True, name="gaia-peer-http")
    th.start()
    th.join(float(timeout) + 0.25)
    if th.is_alive():
        raise TimeoutError(f"peer {ip}:{port} connect timeout {timeout}s")
    if "error" in box:
        raise box["error"]
    return box.get("body") or {}


def _cfg(key: str, default: Any = "") -> Any:
    if gc is not None and hasattr(gc, "cfg"):
        try:
            return gc.cfg(key, default)
        except Exception:
            pass
    return default


def local_snapshot() -> Dict[str, Any]:
    """État santé local (health_dash.snapshot + latences)."""
    snap = {"ok": False, "score": 0, "etat": "indisponible", "systems": {}, "latencies": {}}
    try:
        from modules.health_dash import snapshot as hd_snapshot
        s = hd_snapshot()
        if isinstance(s, dict):
            snap.update({k: s.get(k) for k in ("score", "etat", "systems")})
            snap["ok"] = True
    except Exception as exc:
        snap["error"] = f"health_dash: {exc}"
    # latences des services clés (critère : coupure visible < 5 s)
    lat = {}
    t0 = time.perf_counter()
    try:
        from core import plugin_loader
        plugin_loader.discover()
        lat["plugin_loader"] = round((time.perf_counter() - t0) * 1000, 1)
    except Exception:
        lat["plugin_loader"] = -1
    t0 = time.perf_counter()
    try:
        from core.intent_router import get_router
        r = get_router()
        r.route("test")
        lat["intent_router"] = round((time.perf_counter() - t0) * 1000, 1)
    except Exception:
        lat["intent_router"] = -1
    snap["latencies"] = lat
    return snap


def peer_status(peer_ip: str = "", peer_port: int = 0, timeout: float = 2.0,
                transport: Any = None) -> Dict[str, Any]:
    """Sonde le nœud distant via kernel.transport (heartbeat HTTP)."""
    ip = (peer_ip or str(_cfg("peer_ip", "10.0.0.2") or "")).strip() or "10.0.0.2"
    port = int(peer_port or _cfg("peer_port", 8701) or 8701)
    out = {"ok": False, "peer": ip, "port": port, "state": "down"}
    offline = _offline_mode()
    timeout = _bounded_timeout(timeout, offline=offline)
    try:
        if transport is not None:
            tr = transport
        elif offline:
            # Config mesh (ex. 10.0.0.2:8701) : pas d'HTTP — urllib timeout
            # n'est pas fiable sur Windows (connect SYN/ARP).
            return _offline_peer_stub()
        else:
            tr = _get_transport()
        if tr is None:
            out["note"] = "transport non démarré — ping direct"
            body = _http_heartbeat(ip, port, timeout)
            out["ok"] = True
            out["state"] = "online"
            out["node"] = body.get("node", ip)
            out["latency_ms"] = None
            return out
        # transport démarré : sonde le lien (dernier heartbeat reçu)
        st = tr.status()
        link = str(st.get("link", "down")).lower()
        out["ok"] = link in ("up", "online")
        out["state"] = "online" if out["ok"] else "down"
        out["node"] = tr.node_name
        out["peer_target"] = st.get("peer")
        out["last_seen_age_s"] = round(max(0.0, time.time() - float(st.get("last_seen", 0) or 0)), 1)
        return out
    except Exception as exc:
        out["error"] = str(exc)[:120]
        return out


def snapshot(include_peer: bool = True) -> Dict[str, Any]:
    """Snapshot observabilité complet : local + pair distant.

    En pytest / GAIA_TEST_MODE / GAIA_SIM, include_peer=True n'ouvre pas de
    socket (stub down) — évite le hang Windows dans SystemPanel.refresh().
    """
    t0 = time.perf_counter()
    out: Dict[str, Any] = {
        "ts": time.time(),
        "ok": True,
        "local": local_snapshot(),
        "elapsed_ms": None,
    }
    if include_peer:
        if _offline_mode():
            out["peer"] = _offline_peer_stub()
        else:
            out["peer"] = peer_status()
    out["elapsed_ms"] = round((time.perf_counter() - t0) * 1000, 1)
    # état global : 0 = tout vert, 1 = dégradé, 2 = critique (down local)
    local_ok = out["local"].get("ok", False)
    peer_ok = out.get("peer", {}).get("ok", False)
    if not local_ok:
        out["global"] = "critique"
    elif not peer_ok:
        out["global"] = "degrade"
    else:
        out["global"] = "nominal"
    return out


def services_status() -> Dict[str, Any]:
    """Liste des services surveillés + état (pour le panneau Système)."""
    s = local_snapshot()
    systems = s.get("systems", {})
    rows = []
    for name, info in systems.items():
        ok = bool(info.get("ok") or info.get("configured"))
        rows.append({"service": name, "ok": ok, "detail": info})
    return {"ok": True, "services": rows, "latencies": s.get("latencies", {})}


def status() -> Dict[str, Any]:
    return {"module": "observability.py", "peer_default": str(_cfg("peer_ip", "10.0.0.2"))}


if __name__ == "__main__":
    print(json.dumps(snapshot(), indent=2, default=str))
