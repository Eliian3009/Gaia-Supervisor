"""ui/frigate_api.py — Thread Qt pour l'API Frigate."""
from __future__ import annotations

import json
import logging
import urllib.request
from typing import Optional

from PyQt6.QtCore import QTimer, QThread, pyqtSlot, pyqtSignal
from PyQt6.QtGui import QImage
from PyQt6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply

log = logging.getLogger("gaia.ui.frigate_api")

DEFAULT_CAMERA = "usb"
DEFAULT_FRIDGE_URL = "http://127.0.0.1:5000"
SNAPSHOT_URL = "/api/camera_{cam}/latest.jpg"
HEALTH_URL = "/api/stats"
EVENTS_URL = "/api/events?cameras=usb&size=10&after=0"
POLL_INTERVAL_MS = 2000
HTTP_TIMEOUT = 3


class FrigateAPI(QThread):
    """Thread Qt — fetch snapshot + events depuis l'API Frigate."""

    snapshot_ready = pyqtSignal(QImage)
    events_updated = pyqtSignal(list)
    health_updated = pyqtSignal(dict)

    def __init__(self, base_url: str, camera: str) -> None:
        super().__init__()
        self.base_url = base_url.rstrip("/")
        self.camera = camera
        self._running = False
        self._timer: Optional[QTimer] = None
        self._manager: Optional[QNetworkAccessManager] = None

    def start(self) -> None:
        self._running = True
        self._timer = QTimer()
        self._timer.timeout.connect(self._fetch_all)
        self._timer.start(POLL_INTERVAL_MS)
        self._manager = QNetworkAccessManager()
        log.info(f"FrigateAPI — polling {self.base_url}/cam={self.camera} every {POLL_INTERVAL_MS}ms")

    def stop(self) -> None:
        self._running = False
        if self._timer:
            self._timer.stop()
        if self._manager:
            self._manager.deleteLater()

    @pyqtSlot()
    def _fetch_all(self) -> None:
        if not self._running:
            return
        self._fetch_snapshot()
        self._fetch_health()
        self._fetch_events()

    def _fetch_snapshot(self) -> None:
        try:
            url = f"{self.base_url}/api/camera_{self.camera}/latest.jpg"
            req = QNetworkRequest(url)
            reply = self._manager.get(req)
            reply.finished.connect(lambda r=reply: self._on_snapshot(r))
        except Exception as exc:
            log.debug(f"[V1600] snapshot fetch: {exc}")

    def _on_snapshot(self, reply: QNetworkReply) -> None:
        if reply.error() != QNetworkReply.NetworkError.NoError:
            reply.deleteLater()
            return
        data = reply.readAll()
        img = QImage.fromData(bytes(data))
        if not img.isNull():
            self.snapshot_ready.emit(img)
        reply.deleteLater()

    def _fetch_health(self) -> None:
        try:
            with urllib.request.urlopen(f"{self.base_url}{HEALTH_URL}", timeout=HTTP_TIMEOUT) as resp:
                health = json.loads(resp.read().decode("utf-8", errors="replace"))
                self.health_updated.emit(health)
        except Exception as exc:
            log.debug(f"[V1600] health fetch: {exc}")

    def _fetch_events(self) -> None:
        try:
            with urllib.request.urlopen(f"{self.base_url}{EVENTS_URL.format(cam=self.camera)}", timeout=HTTP_TIMEOUT) as resp:
                events = json.loads(resp.read().decode("utf-8", errors="replace"))
                if isinstance(events, list):
                    self.events_updated.emit(events)
        except Exception as exc:
            log.debug(f"[V1600] events fetch: {exc}")
