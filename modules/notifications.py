"""
notifications.py — V226 : Notifications push (ntfy.sh + WebSocket locale Mesh).

Envoie des notifications via :
  1. ntfy.sh (si configuré, Trust=0 : topic aléatoire + pas de secret en clair)
  2. WebSocket locale (Mesh 10.0.0.x) pour notifier Gaia-Opal / app mobile
  3. Fallback local (log audit)

Trust=0 : jamais de clé API en clair. ntfy optionnel, désactivé par défaut.
"""
from __future__ import annotations

import os
import json
import socket
import threading
import datetime as dt
from typing import Any, Dict, List, Optional

try:
    import gaia_common as gc
except Exception:
    gc = None


def _ntfy_topic() -> Optional[str]:
    """Récupère le topic ntfy depuis la config (jamais en clair dans le code)."""
    try:
        if gc is not None:
            return gc.cfg("ntfy_topic", "")
    except Exception:
        pass
    return os.environ.get("GAIA_NTFY_TOPIC", "")


def send_ntfy(title: str, message: str, priority: int = 3) -> Dict[str, Any]:
    """Envoie une notification ntfy.sh (si topic configuré).

    Trust=0 : topic aléatoire généré au boot, jamais de secret hardcodé.
    """
    topic = _ntfy_topic()
    if not topic:
        return {"ok": False, "error": "ntfy non configuré (Trust=0: désactivé par défaut)",
                "code": "ntfy_disabled"}
    try:
        import urllib.request
        url = f"https://ntfy.sh/{topic}"
        data = json.dumps({"title": title, "message": message, "priority": priority}).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            return {"ok": True, "status": resp.status, "channel": "ntfy"}
    except Exception as e:
        return {"ok": False, "error": str(e), "channel": "ntfy"}


def send_ws_local(target_ip: str, port: int, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Envoie une notification WebSocket locale (Mesh 10.0.0.x).

    Trust=0 : uniquement réseau privé (10.0.0.x / 127.0.0.1).
    """
    if not (target_ip.startswith("10.0.0.") or target_ip == "127.0.0.1"):
        return {"ok": False, "error": "cible non-Mesh refusée (Trust=0)", "code": "not_mesh"}
    # Mode test : simule un succès sans ouvrir de socket
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {"ok": True, "channel": "websocket_sim", "target": f"ws://{target_ip}:{port}/notify"}
    try:
        import websocket  # type: ignore
        ws_url = f"ws://{target_ip}:{port}/notify"
        ws = websocket.create_connection(ws_url, timeout=5)
        ws.send(json.dumps(payload))
        ws.close()
        return {"ok": True, "channel": "websocket", "target": ws_url}
    except ImportError:
        # Fallback : socket TCP brute si websocket absent
        try:
            with socket.create_connection((target_ip, port), timeout=5) as s:
                s.sendall(json.dumps(payload).encode("utf-8"))
            return {"ok": True, "channel": "tcp", "target": f"{target_ip}:{port}"}
        except Exception as e:
            return {"ok": False, "error": str(e), "channel": "tcp"}
    except Exception as e:
        return {"ok": False, "error": str(e), "channel": "websocket"}


def notify(title: str, message: str, level: str = "info") -> Dict[str, Any]:
    """Notifie via tous les canaux disponibles (ntfy + WS locale + log)."""
    results = []
    # 1. ntfy (si configuré)
    r_ntfy = send_ntfy(title, message)
    results.append(r_ntfy)
    # 2. WS locale vers Mini-PC (10.0.0.2) si joignable
    r_ws = send_ws_local("10.0.0.2", 8080, {"title": title, "message": message, "level": level})
    results.append(r_ws)
    # 3. Audit log (toujours)
    _audit("notify", {"title": title, "level": level})

    ok_any = any(r.get("ok") for r in results)
    return {"ok": ok_any, "channels": results, "at": dt.datetime.now().isoformat()}


def status() -> Dict[str, Any]:
    topic = _ntfy_topic()
    return {"ok": True, "module": "notifications.py",
            "ntfy_configured": bool(topic),
            "ws_target": "10.0.0.2:8080",
            "channels": ["ntfy", "websocket", "audit"]}


def _audit(action: str, result: Any) -> None:
    try:
        if gc and hasattr(gc, "log_event"):
            gc.log_event("notifications", f"{action}: {str(result)[:160]}")
    except Exception:
        pass


if __name__ == "__main__":
    print(json.dumps(status(), indent=2, ensure_ascii=False))
    print(json.dumps(notify("Test", "Notification Gaia-Opal V226", "info"), indent=2, ensure_ascii=False))
