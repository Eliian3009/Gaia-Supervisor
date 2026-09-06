"""Contrat du wrapper KernelService pour le heartbeat MQTT."""
from __future__ import annotations
import pytest


@pytest.mark.network
def test_mqtt_boot_service_delegates_lifecycle(monkeypatch):
    from boot.mqtt_heartbeat import MqttHeartbeatService
    from core import mqtt_heartbeat

    calls = []
    monkeypatch.setattr(mqtt_heartbeat, "start", lambda: calls.append("start") or {"ok": True})
    monkeypatch.setattr(
        mqtt_heartbeat,
        "stop",
        lambda timeout=3.0: calls.append(("stop", timeout)) or {"ok": True},
    )

    service = MqttHeartbeatService()
    service.on_init()
    service.on_start()
    service.on_stop()

    assert calls == ["start", ("stop", 3.0)]
    assert service.name == "mqtt_heartbeat"
    assert service.depends == ["config"]
