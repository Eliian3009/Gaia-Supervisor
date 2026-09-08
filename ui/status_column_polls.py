"""ui/status_column_polls.py — Logique de polling pour StatusColumn."""
from __future__ import annotations

import logging
from typing import Callable

from ui.status_collectors import (
    collect_resources, format_nodes, format_devices, format_network,
    format_usb, format_mail, fetch_monitoring, socket_ok,
)

logger = logging.getLogger("status_column_polls")


class StatusColumnPolls:
    """Gestionnaires de polling pour StatusColumn."""

    def __init__(self, ping_fn: Callable, monitor_host: str, monitor_port: int):
        self._ping = ping_fn
        self._monitor_host = monitor_host
        self._monitor_port = monitor_port

    def poll_autopilot(self, gui_apply: Callable) -> None:
        on = False
        try:
            from core import autopilot as ap
            on = bool(ap.is_enabled())
        except Exception:
            pass
        gui_apply("apply_autopilot", on)

    def poll_resources(self, gui_apply: Callable) -> None:
        gui_apply("apply_resources", collect_resources())

    def poll_nodes(self, gui_apply: Callable) -> None:
        gui_apply("apply_nodes", format_nodes(self._ping, socket_ok))

    def poll_devices_network(self, gui_apply: Callable) -> None:
        gui_apply("apply_devices", format_devices())
        gui_apply("apply_network", format_network())

    def poll_usb(self, gui_apply: Callable) -> None:
        gui_apply("apply_usb", format_usb())

    def poll_mail(self, gui_apply: Callable) -> None:
        gui_apply("apply_mail", format_mail())

    def poll_monitoring(self, gui_apply: Callable) -> None:
        health = fetch_monitoring(self._monitor_host, self._monitor_port)
        gui_apply("apply_monitoring", health)
