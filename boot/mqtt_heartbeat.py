"""Service noyau pour le heartbeat MQTT optionnel Gaia."""
from __future__ import annotations

from core import mqtt_heartbeat
from kernel import KernelService, get_ipc


class MqttHeartbeatService(KernelService):
    """Branche le heartbeat MQTT au cycle de vie du noyau."""

    _abstract = False
    name = "mqtt_heartbeat"
    depends = ["config"]

    def on_init(self) -> None:
        self._result = mqtt_heartbeat.status()

    def on_start(self) -> None:
        self._result = mqtt_heartbeat.start()
        get_ipc().register_api(
            self.name,
            {
                "status": mqtt_heartbeat.status,
                "publish_once": mqtt_heartbeat.publish_once,
            },
        )
        self.bus.emit("mqtt_heartbeat.ready", self._result)

    def on_stop(self) -> None:
        mqtt_heartbeat.stop(timeout=3.0)
        get_ipc().unregister_api(self.name)
