"""Contrats TRUST=0 du heartbeat MQTT interappareils."""
from __future__ import annotations

import json
import pytest


@pytest.mark.network
def test_disabled_by_default_never_imports_mqtt(monkeypatch):
    import core.gaia_common as gc
    from core import mqtt_heartbeat

    monkeypatch.setattr(gc, "cfg", lambda key, default=None: False if key == "mqtt_enabled" else default)

    result = mqtt_heartbeat.publish_once()

    assert result["ok"] is True
    assert result["enabled"] is False
    assert result["published"] is False


@pytest.mark.network
def test_payload_contains_only_non_sensitive_status(monkeypatch):
    import core.gaia_common as gc
    from core.mqtt_heartbeat import build_payload

    values = {
        "device_profile": "tablet",
        "self_name": "tablet-client",
        "self_role": "client",
        "node_kind": "client",
    }
    monkeypatch.setattr(gc, "cfg", lambda key, default=None: values.get(key, default))

    payload = build_payload(now=1234.5)

    assert payload == {
        "name": "tablet-client",
        "role": "client",
        "profile": "tablet",
        "kind": "client",
        "status": "online",
        "ts": 1234.5,
    }
    encoded = json.dumps(payload).lower()
    assert "token" not in encoded
    assert "secret" not in encoded
    assert "password" not in encoded


@pytest.mark.network
def test_enabled_publish_uses_configured_private_route(monkeypatch):
    import core.gaia_common as gc
    from core import mqtt_heartbeat

    values = {
        "mqtt_enabled": True,
        "mqtt_host": "10.0.0.1",
        "mqtt_port": 1883,
        "mqtt_topic_prefix": "gaia/heartbeat",
        "device_profile": "minipc",
        "self_name": "mini-pc",
        "self_role": "head",
        "node_kind": "canonical",
    }
    monkeypatch.setattr(gc, "cfg", lambda key, default=None: values.get(key, default))

    seen = {}

    def fake_publish(host, port, topic, payload):
        seen.update(host=host, port=port, topic=topic, payload=payload)

    monkeypatch.setattr(mqtt_heartbeat, "_publish", fake_publish)

    result = mqtt_heartbeat.publish_once(now=42.0)

    assert result["ok"] is True
    assert result["published"] is True
    assert seen["host"] == "10.0.0.1"
    assert seen["port"] == 1883
    assert seen["topic"] == "gaia/heartbeat/mini-pc"
    assert seen["payload"]["ts"] == 42.0


@pytest.mark.network
def test_string_false_is_rejected_without_publish(monkeypatch):
    import core.gaia_common as gc
    from core import mqtt_heartbeat

    monkeypatch.setattr(
        gc,
        "cfg",
        lambda key, default=None: "false" if key == "mqtt_enabled" else default,
    )
    monkeypatch.setattr(
        mqtt_heartbeat,
        "_publish",
        lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("publication interdite")),
    )

    result = mqtt_heartbeat.publish_once()

    assert result["ok"] is False
    assert result["code"] == "mqtt_config"
    assert result["published"] is False


@pytest.mark.network
def test_invalid_mqtt_values_fail_closed_without_exception(monkeypatch):
    import core.gaia_common as gc
    from core import mqtt_heartbeat

    cases = [
        {"mqtt_port": "abc"},
        {"mqtt_port": 0},
        {"mqtt_port": 65536},
        {"mqtt_host": "https://broker.example"},
        {"mqtt_host": "8.8.8.8"},
        {"mqtt_host": "host\nname"},
        {"mqtt_topic_prefix": "gaia/+/heartbeat"},
        {"mqtt_topic_prefix": "gaia/#"},
        {"self_name": "mini-pc/bad"},
        {"mqtt_interval": 0},
    ]

    base = {
        "mqtt_enabled": True,
        "mqtt_host": "10.0.0.1",
        "mqtt_port": 1883,
        "mqtt_topic_prefix": "gaia/heartbeat",
        "mqtt_interval": 30.0,
        "device_profile": "minipc",
        "self_name": "mini-pc",
        "self_role": "head",
        "node_kind": "canonical",
    }
    for override in cases:
        values = {**base, **override}
        monkeypatch.setattr(gc, "cfg", lambda key, default=None, values=values: values.get(key, default))
        monkeypatch.setattr(
            mqtt_heartbeat,
            "_publish",
            lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("publication interdite")),
        )

        result = mqtt_heartbeat.publish_once()

        assert result["ok"] is False, override
        assert result["code"] == "mqtt_config", override
        assert result["published"] is False, override


@pytest.mark.network
def test_start_is_noop_when_disabled(monkeypatch):
    import core.gaia_common as gc
    from core import mqtt_heartbeat

    monkeypatch.setattr(gc, "cfg", lambda key, default=None: False if key == "mqtt_enabled" else default)

    result = mqtt_heartbeat.start()

    assert result["ok"] is True
    assert result["running"] is False
    assert mqtt_heartbeat.status()["running"] is False


@pytest.mark.network
def test_periodic_loop_can_start_and_stop(monkeypatch):
    import core.gaia_common as gc
    from core import mqtt_heartbeat

    monkeypatch.setattr(gc, "cfg", lambda key, default=None: {
        "mqtt_enabled": True,
        "mqtt_interval": 0.01,
    }.get(key, default))
    monkeypatch.setattr(mqtt_heartbeat, "publish_once", lambda: {"ok": True, "published": True})

    started = mqtt_heartbeat.start()
    stopped = mqtt_heartbeat.stop(timeout=1.0)

    assert started["ok"] is True
    assert started["running"] is True
    assert stopped["ok"] is True
    assert stopped["running"] is False
