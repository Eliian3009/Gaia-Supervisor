"""Heartbeat MQTT optionnel pour l’état non sensible des appareils Gaia.

TRUST=0 : le service est désactivé par défaut, ne publie aucun secret et utilise
uniquement l’hôte, le port et le préfixe de sujet fournis par ``gaia_common``.
L’import de ``paho-mqtt`` reste paresseux afin de préserver le mode offline.
"""
from __future__ import annotations

import ipaddress
import json
import re
import threading
import time
from typing import Any

from core import gaia_common as gc

_stop_event = threading.Event()
_thread: threading.Thread | None = None
_HOSTNAME_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9.-]{0,251}[A-Za-z0-9])?$")
_TOPIC_SEGMENT_RE = re.compile(r"^[A-Za-z0-9._-]+$")


def _strict_enabled(value: Any) -> bool:
    if not isinstance(value, bool):
        raise ValueError("mqtt_enabled doit être un booléen")
    return value


def _private_host(value: Any) -> str:
    host = str(value or "").strip()
    if not host or "://" in host or "@" in host or any(ord(c) < 32 for c in host):
        raise ValueError("mqtt_host invalide")
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        if not _HOSTNAME_RE.fullmatch(host) or host.lower() != "localhost":
            raise ValueError("mqtt_host doit être privé ou localhost")
    else:
        if not (address.is_private or address.is_loopback):
            raise ValueError("mqtt_host public interdit")
    return host


def _topic(value: Any, name: Any) -> tuple[str, str]:
    prefix = str(value or "").strip("/")
    device = str(name or "").strip()
    segments = prefix.split("/") if prefix else []
    if (
        not segments
        or any(not _TOPIC_SEGMENT_RE.fullmatch(segment) for segment in segments)
        or not _TOPIC_SEGMENT_RE.fullmatch(device)
    ):
        raise ValueError("sujet MQTT invalide")
    return prefix, device


def _settings() -> dict[str, Any]:
    enabled = _strict_enabled(gc.cfg("mqtt_enabled", False))
    if not enabled:
        return {"enabled": False}
    try:
        port = int(gc.cfg("mqtt_port", 1883))
        interval = float(gc.cfg("mqtt_interval", 30.0))
    except (TypeError, ValueError) as exc:
        raise ValueError("port ou intervalle MQTT invalide") from exc
    if not 1 <= port <= 65535 or not 0.01 <= interval <= 86400.0:
        raise ValueError("port ou intervalle MQTT hors limites")
    host = _private_host(gc.cfg("mqtt_host", "127.0.0.1"))
    prefix, device = _topic(
        gc.cfg("mqtt_topic_prefix", "gaia/heartbeat"),
        gc.cfg("self_name", "gaia-device"),
    )
    return {
        "enabled": True,
        "host": host,
        "port": port,
        "prefix": prefix,
        "device": device,
        "interval": interval,
    }


def build_payload(now: float | None = None) -> dict[str, Any]:
    """Construit le statut public minimal d’un appareil Gaia."""
    return {
        "name": str(gc.cfg("self_name", "gaia-device")),
        "role": str(gc.cfg("self_role", "unknown")),
        "profile": str(gc.cfg("device_profile", "auto")),
        "kind": str(gc.cfg("node_kind", "client")),
        "status": "online",
        "ts": float(time.time() if now is None else now),
    }


def _publish(host: str, port: int, topic: str, payload: dict[str, Any]) -> None:
    """Publie une fois avec paho-mqtt, chargé seulement après activation."""
    try:
        from paho.mqtt.publish import single
    except ImportError as exc:
        raise RuntimeError("paho-mqtt indisponible") from exc

    single(
        topic,
        payload=json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
        hostname=host,
        port=port,
        qos=0,
        retain=False,
    )


def publish_once(now: float | None = None) -> dict[str, Any]:
    """Publie un heartbeat si l’option est activée, sinon retourne un no-op sûr."""
    try:
        settings = _settings()
    except ValueError as exc:
        return gc.err(
            str(exc), code="mqtt_config", enabled=False, published=False
        )
    if not settings["enabled"]:
        return gc.ok(enabled=False, published=False)

    payload = build_payload(now=now)
    topic = f"{settings['prefix']}/{settings['device']}"

    try:
        _publish(settings["host"], settings["port"], topic, payload)
    except Exception as exc:
        gc.log_event("mqtt_heartbeat", f"publication indisponible : {exc}", "warning")
        return gc.err(
            "heartbeat MQTT indisponible",
            code="mqtt_unavailable",
            enabled=True,
            published=False,
        )

    return gc.ok(enabled=True, published=True, topic=topic)


def _run() -> None:
    """Boucle interne bornée par un événement d’arrêt."""
    while not _stop_event.is_set():
        publish_once()
        try:
            settings = _settings()
            interval = settings.get("interval", 30.0)
        except ValueError:
            return
        _stop_event.wait(interval)


def start() -> dict[str, Any]:
    """Démarre le heartbeat périodique si MQTT est explicitement activé."""
    global _thread
    try:
        settings = _settings()
    except ValueError as exc:
        return gc.err(str(exc), code="mqtt_config", enabled=False, running=False)
    if not settings["enabled"]:
        return gc.ok(enabled=False, running=False)
    if _thread is not None and _thread.is_alive():
        return gc.ok(enabled=True, running=True, already=True)

    _stop_event.clear()
    _thread = threading.Thread(target=_run, name="gaia-mqtt-heartbeat", daemon=True)
    _thread.start()
    return gc.ok(enabled=True, running=True)


def stop(timeout: float = 3.0) -> dict[str, Any]:
    """Demande l’arrêt et attend le thread pendant un délai borné."""
    global _thread
    _stop_event.set()
    current = _thread
    if current is not None:
        current.join(timeout=max(0.0, float(timeout)))
    running = bool(current is not None and current.is_alive())
    if not running:
        _thread = None
    return gc.ok(running=running)


def status() -> dict[str, Any]:
    """Retourne l’état local sans connexion réseau."""
    try:
        settings = _settings()
    except ValueError as exc:
        return gc.err(str(exc), code="mqtt_config", enabled=False, running=False)
    return gc.ok(
        enabled=bool(settings["enabled"]),
        running=bool(_thread is not None and _thread.is_alive()),
    )


def _run() -> None:
    """Boucle interne bornée par un événement d’arrêt."""
    while not _stop_event.is_set():
        publish_once()
        try:
            settings = _settings()
            interval = settings.get("interval", 30.0)
        except ValueError:
            return
        _stop_event.wait(interval)


def start() -> dict[str, Any]:
    """Démarre le heartbeat périodique si MQTT est explicitement activé."""
    global _thread
    try:
        settings = _settings()
    except ValueError as exc:
        return gc.err(str(exc), code="mqtt_config", enabled=False, running=False)
    if not settings["enabled"]:
        return gc.ok(enabled=False, running=False)
    if _thread is not None and _thread.is_alive():
        return gc.ok(enabled=True, running=True, already=True)

    _stop_event.clear()
    _thread = threading.Thread(target=_run, name="gaia-mqtt-heartbeat", daemon=True)
    _thread.start()
    return gc.ok(enabled=True, running=True)


def stop(timeout: float = 3.0) -> dict[str, Any]:
    """Demande l’arrêt et attend le thread pendant un délai borné."""
    global _thread
    _stop_event.set()
    current = _thread
    if current is not None:
        current.join(timeout=max(0.0, float(timeout)))
    running = bool(current is not None and current.is_alive())
    if not running:
        _thread = None
    return gc.ok(running=running)


def status() -> dict[str, Any]:
    """Retourne l’état local sans connexion réseau."""
    try:
        settings = _settings()
    except ValueError as exc:
        return gc.err(str(exc), code="mqtt_config", enabled=False, running=False)
    return gc.ok(
        enabled=bool(settings["enabled"]),
        running=bool(_thread is not None and _thread.is_alive()),
    )
