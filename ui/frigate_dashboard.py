#!/usr/bin/env python3
"""
ui/frigate_dashboard.py — Widget PyQt6 live Frigate Dashboard (V1600).

Affiche en temps réel :
  - Snapshot caméra (Frigate API latest.jpg)
  - Heatmap bbox réelles (person/cat/dog/car)
  - Statut présence + dernière détection
  - Santé Frigate (fps / uptime)

Sources données :
  1. EventBus (frigate.event.*) si kernel/frigate_bridge actif — prioritaire
  2. Polling API Frigate (fallback)

Trust=0 — RTSP local, aucun token cloud.
"""
from __future__ import annotations

import json
import logging
import os
import sys
import urllib.request
from datetime import datetime, timezone
from typing import Any, Optional

from PyQt6.QtCore import QObject, Qt, QTimer, QUrl, pyqtSignal, pyqtSlot
from PyQt6.QtGui import QBrush, QColor, QFont, QImage, QPainter, QPen, QPixmap
from PyQt6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest
from PyQt6.QtWidgets import QApplication, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from ui.frigate_config import event_box, frigate_base_url, frigate_camera

log = logging.getLogger("gaia.ui.frigate_dashboard")

POLL_INTERVAL_MS = 2000
HTTP_TIMEOUT = 3
LABEL_COLORS = {
    "person": "#e94560",
    "cat": "#00adb5",
    "dog": "#00adb5",
    "bird": "#4cc9f0",
    "car": "#f8961e",
}


class FrigatePoller(QObject):
    """Polling Frigate sur le thread GUI (QTimer + QNetworkAccessManager)."""

    snapshot_ready = pyqtSignal(QImage)
    events_updated = pyqtSignal(list)
    health_updated = pyqtSignal(dict)

    def __init__(self, base_url: str, camera: str, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)
        self.base_url = base_url.rstrip("/")
        self.camera = camera
        self._manager = QNetworkAccessManager(self)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self.fetch_all)
        self._running = False

    def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._timer.start(POLL_INTERVAL_MS)
        self.fetch_all()
        log.info(
            "FrigatePoller — %s cam=%s every %sms",
            self.base_url,
            self.camera,
            POLL_INTERVAL_MS,
        )

    def stop(self) -> None:
        self._running = False
        self._timer.stop()

    @pyqtSlot()
    def fetch_all(self) -> None:
        if not self._running:
            return
        self._fetch_snapshot()
        self._fetch_health()
        self._fetch_events()

    def _fetch_snapshot(self) -> None:
        url = f"{self.base_url}/api/{self.camera}/latest.jpg"
        reply = self._manager.get(QNetworkRequest(QUrl(url)))
        reply.finished.connect(lambda r=reply: self._on_snapshot(r))

    def _on_snapshot(self, reply: QNetworkReply) -> None:
        try:
            if reply.error() == QNetworkReply.NetworkError.NoError:
                img = QImage.fromData(bytes(reply.readAll()))
                if not img.isNull():
                    self.snapshot_ready.emit(img)
        except Exception as exc:
            log.debug("[V1600] snapshot: %s", exc)
        finally:
            reply.deleteLater()

    def _fetch_health(self) -> None:
        try:
            with urllib.request.urlopen(
                f"{self.base_url}/api/stats", timeout=HTTP_TIMEOUT
            ) as resp:
                self.health_updated.emit(
                    json.loads(resp.read().decode("utf-8", errors="replace"))
                )
        except Exception as exc:
            log.debug("[V1600] health: %s", exc)

    def _fetch_events(self) -> None:
        url = (
            f"{self.base_url}/api/events"
            f"?cameras={self.camera}&limit=10"
        )
        try:
            with urllib.request.urlopen(url, timeout=HTTP_TIMEOUT) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="replace"))
                if isinstance(data, list):
                    self.events_updated.emit(data)
        except Exception as exc:
            log.debug("[V1600] events: %s", exc)


class HeatmapWidget(QWidget):
    """Heatmap des dernières détections — bbox normalisées Frigate."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setFixedSize(220, 160)
        self._events: list[dict] = []

    @pyqtSlot(list)
    def update_events(self, events: list[dict]) -> None:
        self._events = events[:6]
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor("#1a1208"))
        painter.setPen(QPen(QColor("#f09040")))
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        painter.drawText(10, 16, "Frigate — détections")

        w, h = 200, 130
        x0, y0 = 10, 30
        painter.setPen(QPen(QColor("#6b4428"), 1))
        painter.drawRect(x0, y0, w, h)

        if not self._events:
            painter.setPen(QPen(QColor("#d4a882")))
            painter.setFont(QFont("Segoe UI", 8))
            painter.drawText(20, 100, "Aucune détection")
            return

        for ev in self._events:
            label = str(ev.get("label") or "unknown")
            score = float(ev.get("score", 0.5))
            bx_n, by_n, bw_n, bh_n = event_box(ev)
            c = QColor(LABEL_COLORS.get(label, "#533478"))
            bx = x0 + int(bx_n * w)
            by = y0 + int(by_n * h)
            box_w = max(8, int(bw_n * w))
            box_h = max(8, int(bh_n * h))
            painter.setBrush(QBrush(c))
            painter.setPen(QPen(c.darker(150)))
            painter.drawRoundedRect(bx, by, box_w, box_h, 4, 4)
            painter.setFont(QFont("Segoe UI", 7))
            painter.drawText(bx + 2, by + 10, f"{label[:6]} {score:.0%}")


class LastDetectionBadge(QLabel):
    """Badge couleur pour la dernière détection."""

    def __init__(self) -> None:
        super().__init__("— Aucune détection")
        self.setFixedHeight(28)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._apply_style("#555555")

    def set_detection(self, detection: dict) -> None:
        label = str(detection.get("label") or "unknown")
        score = float(detection.get("score", 0.0))
        ts = detection.get("started_at", 0)
        if isinstance(ts, (int, float)) and ts > 0:
            ts_str = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%H:%M:%S")
        else:
            ts_str = "--:--"
        c = LABEL_COLORS.get(label, "#533478")
        self.setText(f"🟢 {label} ({score:.0%}) — {ts_str}")
        self._apply_style(c)

    def _apply_style(self, bg: str) -> None:
        self.setStyleSheet(
            f"""
            QLabel {{
                background-color: {bg};
                color: #faf0e4;
                border-radius: 4px;
                font: 400 11px 'Segoe UI';
                padding: 2px 8px;
            }}
            """
        )


class FrigateDashboardWidget(QWidget):
    """Dashboard V1600 — caméra live + heatmap + santé Frigate."""

    def __init__(
        self,
        cam_url: str | None = None,
        camera: str | None = None,
        width: int = 520,
        height: int = 400,
        use_eventbus: bool = True,
        use_poller: bool = True,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)
        self._base_url = (cam_url or frigate_base_url()).rstrip("/")
        self.camera = camera or frigate_camera()
        self._use_eventbus = use_eventbus
        self._use_poller = use_poller
        self._bus_unsubs: list[Any] = []
        self._poller: Optional[FrigatePoller] = None
        self._setup_ui(width, height)

        if self._use_poller:
            self._poller = FrigatePoller(self._base_url, self.camera, self)
            self._poller.snapshot_ready.connect(self._on_snapshot)
            self._poller.events_updated.connect(self._on_events)
            self._poller.health_updated.connect(self._on_health)
            self._poller.start()

        if self._use_eventbus:
            self._subscribe_eventbus()

    def _setup_ui(self, w: int, h: int) -> None:
        self.setMinimumWidth(min(w, 400))
        self.setMinimumHeight(min(h, 320))
        self.setObjectName("FrigateDashboard")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        header = QHBoxLayout()
        header.addWidget(QLabel(f"🎥 Frigate · {self.camera}"))
        self._status = QLabel("📡 Connexion…", alignment=Qt.AlignmentFlag.AlignRight)
        self._status.setStyleSheet("QLabel { color: #d4a882; }")
        header.addWidget(self._status)
        layout.addLayout(header)

        self._img_label = QLabel("📷 En attente du snapshot Frigate")
        self._img_label.setMinimumSize(400, 225)
        self._img_label.setStyleSheet(
            """
            QLabel {
                background-color: #181008;
                border: 1px dashed #6b4428;
                border-radius: 4px;
                color: #d4a882;
            }
            """
        )
        self._img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._img_label)

        row = QHBoxLayout()
        self._heatmap = HeatmapWidget()
        self._badge = LastDetectionBadge()
        row.addWidget(self._heatmap)
        row.addWidget(self._badge, alignment=Qt.AlignmentFlag.AlignTop)
        layout.addLayout(row)

        self._footer = QLabel("📊 Santé Frigate — en attente", alignment=Qt.AlignmentFlag.AlignCenter)
        self._footer.setStyleSheet("QLabel { color: #d4a882; font: 400 10px 'Segoe UI'; }")
        layout.addWidget(self._footer)

    def _subscribe_eventbus(self) -> None:
        try:
            from kernel.eventbus import get_bus

            bus = get_bus()

            def _on_new(_event: str, payload: dict) -> None:
                if not isinstance(payload, dict):
                    return
                if payload.get("camera", self.camera) != self.camera:
                    return
                ev = {
                    "id": payload.get("event_id"),
                    "label": payload.get("label"),
                    "score": payload.get("score"),
                    "started_at": payload.get("started_at"),
                    "box": payload.get("box"),
                }
                self._on_events([ev])

            def _on_health(_event: str, payload: dict) -> None:
                if not isinstance(payload, dict):
                    return
                self._on_health(
                    {
                        "detection": {"fps": payload.get("detection_fps", 0)},
                        "system": {"uptime": payload.get("uptime_s", 0)},
                        "cameras": {c: {} for c in (payload.get("cameras") or [])},
                    }
                )

            bus.subscribe("frigate.event.new", _on_new)
            bus.subscribe("frigate.health", _on_health)
            self._bus_unsubs.append(("frigate.event.new", _on_new))
            self._bus_unsubs.append(("frigate.health", _on_health))
            self._status.setText("📡 EventBus")
        except Exception as exc:
            log.debug("[V1600] EventBus indisponible: %s", exc)

    @pyqtSlot(QImage)
    def _on_snapshot(self, img: QImage) -> None:
        target = self._img_label.size()
        scaled = img.scaled(
            max(target.width(), 400),
            max(target.height(), 225),
            aspectRatioMode=Qt.AspectRatioMode.KeepAspectRatio,
            transformMode=Qt.TransformMode.SmoothTransformation,
        )
        self._img_label.setPixmap(QPixmap.fromImage(scaled))
        self._status.setText("📡 Live")
        self._status.setStyleSheet("QLabel { color: #f09040; }")

    @pyqtSlot(list)
    def _on_events(self, events: list[dict]) -> None:
        if events:
            self._heatmap.update_events(events)
            self._badge.set_detection(events[0])

    @pyqtSlot(dict)
    def _on_health(self, health: dict) -> None:
        stats = health.get("detection", {})
        fps = stats.get("fps", 0.0) if isinstance(stats, dict) else 0
        system = health.get("system", {})
        uptime = system.get("uptime", 0) if isinstance(system, dict) else 0
        cam_count = len(health.get("cameras", {}) or {})
        self._footer.setText(
            f"📊 Détection {fps:.1f} fps · {cam_count} caméra(s) · uptime {uptime}s"
        )

    def closeEvent(self, event) -> None:  # noqa: N802
        if self._poller is not None:
            self._poller.stop()
        if self._bus_unsubs:
            try:
                from kernel.eventbus import get_bus

                bus = get_bus()
                for topic, handler in self._bus_unsubs:
                    bus.unsubscribe(topic, handler)
            except Exception:
                pass
        super().closeEvent(event)


if __name__ == "__main__":
    app = QApplication.instance() or QApplication(sys.argv)
    app.setStyleSheet(
        """
        #FrigateDashboard {
            background-color: #120c08;
            border: 1px solid #6b4428;
            border-radius: 8px;
        }
        """
    )
    widget = FrigateDashboardWidget()
    widget.setWindowTitle("Gaia-Opal V1600 — Frigate Dashboard")
    widget.resize(520, 420)
    widget.show()
    print("[V1600] FrigateDashboard prêt —", frigate_base_url())
    sys.exit(app.exec())
