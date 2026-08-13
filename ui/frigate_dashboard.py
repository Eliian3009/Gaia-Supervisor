#!/usr/bin/env python3
"""
ui/frigate_dashboard.py — Widget PyQt6 live Frigate Dashboard (V1600).

Affiche en temps réel :
  - Snapshot caméra (RTSP :8554/usb → JPEG via Frigate :5000)
  - Heatmap détecteurs (person/cat/dog/car)
  - Statut présence + last detection
  - Health Frigate (fps / uptime)

Trust=0 — RTSP local, aucun token.

Usage :
    from ui.frigate_dashboard import FrigateDashboardWidget
    w = FrigateDashboardWidget(cam_url="http://127.0.0.1:5000/api/.../snapshot/img")
"""
import os
import sys
import time
import json
import logging
import threading
import urllib.request
import urllib.error
from typing import Any, Optional
from datetime import datetime

from PyQt6.QtCore import Qt, QTimer, QSize, pyqtSignal, QThread, pyqtSlot
from PyQt6.QtGui import QPixmap, QImage, QPainter, QColor, QFont, QPen, QBrush
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QFrame,
    QGridLayout, QSizePolicy, QGraphicsOpacityEffect
)
from PyQt6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply

log = logging.getLogger("gaia.ui.frigate_dashboard")

# ── Config ──
DEFAULT_CAMERA = "usb"
DEFAULT_FRIDGE_URL = "http://127.0.0.1:5000"
# Snapshot endpoint (latest.jpg = dernière frame avec annotations)
SNAPSHOT_URL = "/api/camera_{cam}/latest.jpg"
HEALTH_URL = "/api/stats"
EVENTS_URL = "/api/events?cameras=usb&size=10&after=0"
POLL_INTERVAL_MS = 2000  # 2s (caméra + events)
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


class HeatmapWidget(QWidget):
    """Heatmap simple des dernières détections (bbox overlay)."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setFixedSize(220, 160)
        self._events: list[dict] = []
        self._last_detection: Optional[dict] = None

    @pyqtSlot(list)
    def update_events(self, events: list[dict]) -> None:
        self._events = events[:6]  # last 6
        if events:
            self._last_detection = events[0]
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        # Background dark
        painter.fillRect(self.rect(), QColor("#1a1a2e"))
        # Title
        painter.setPen(QPen(QColor("#e94560")))
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        painter.drawText(10, 16, "V1600 Heatmap")
        # Draw bbox heatmap
        if self._events:
            w, h = 200, 130
            x0, y0 = 10, 30
            painter.setPen(QPen(QColor("#0f3460"), 1))
            painter.drawRect(x0, y0, w, h)
            colors = {"person": "#e94560", "cat": "#00adb5", "dog": "#00adb5", "bird": "#4cc9f0", "car": "#f8961e"}
            for i, ev in enumerate(self._events[:6]):
                label = (ev.get("label") or "unknown")
                c = QColor(colors.get(label, "#533478"))
                painter.setBrush(QBrush(c))
                # Fake heatmap (dégradé par confiance)
                score = float(ev.get("score", 0.5))
                box_w = int(w * 0.3 * (0.5 + score / 2))
                box_h = int(h * 0.2 * (0.5 + score / 2))
                bx = x0 + int(w * 0.1) + (i * 25 % int(w - box_w))
                by = y0 + int(h * 0.1) + (i * 18 % int(h - box_h))
                painter.drawRoundedRect(bx, by, box_w, box_h, 4, 4)
                painter.setPen(QPen(c.darker(150)))
                painter.setFont(QFont("Segoe UI", 7))
                painter.drawText(bx + 2, by + 10, f"{label[:6]} {score:.1f}")
        else:
            painter.setPen(QPen(QColor("#533478")))
            painter.setFont(QFont("Segoe UI", 8))
            painter.drawText(20, 100, "No detections")


class LastDetectionBadge(QLabel):
    """Badge couleur pour la dernière détection."""

    def __init__(self) -> None:
        super().__init__("— Aucune détection")
        self.setFixedHeight(24)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._apply_style("#555555")

    def update(self, detection: dict) -> None:
        label = (detection.get("label") or "unknown")
        score = float(detection.get("score", 0.0))
        ts = detection.get("started_at", 0)
        if isinstance(ts, (int, float)):
            ts_str = datetime.utcfromtimestamp(ts).strftime("%H:%M:%S")
        else:
            ts_str = "--:--"
        colors = {"person": "#e94560", "cat": "#00adb5", "dog": "#00adb5", "bird": "#4cc9f0", "car": "#f8961e"}
        c = colors.get(label, "#533478")
        self.setText(f"🟢 {label} ({score:.0%}) — {ts_str}")
        self._apply_style(c)

    def _apply_style(self, bg: str) -> None:
        self.setStyleSheet(f"""
            QLabel {{
                background-color: {bg};
                color: #f8f9fa;
                border-radius: 4px;
                font: 400 11px 'Segoe UI';
                padding: 2px 8px;
            }}
        """)


class FrigateDashboardWidget(QWidget):
    """Widget PyQt6 principal — Caméra live + heatmap + health.

    Trust=0 — RTSP local, polling Frigate API (127.0.0.1:5000).
    """

    def __init__(
        self,
        cam_url: str = DEFAULT_FRIDGE_URL,
        camera: str = DEFAULT_CAMERA,
        width: int = 520,
        height: int = 380,
    ) -> None:
        super().__init__()
        self.cam_url = cam_url
        self.camera = camera
        self._setup_ui(width, height)

        # Thread réseau
        self._api = FrigateAPI(cam_url, camera)
        self._api.snapshot_ready.connect(self._on_snapshot)
        self._api.events_updated.connect(self._on_events)
        self._api.health_updated.connect(self._on_health)
        self._api.start()

    def _setup_ui(self, w: int, h: int) -> None:
        self.setFixedWidth(w)
        self.setFixedHeight(h)
        self.setObjectName("FrigateDashboard")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        # Header
        header = QHBoxLayout()
        header.addWidget(QLabel("🎥 Camera " + self.camera))
        self._status = QLabel("📡 Connecting...", alignment=Qt.AlignmentFlag.AlignRight)
        self._status.setStyleSheet("QLabel { color: #00adb5; }")
        header.addWidget(self._status)
        layout.addLayout(header)

        # Snapshot (live camera)
        self._img_label = QLabel("📷 Aucun snapshot")
        self._img_label.setFixedSize(480, 270)
        self._img_label.setStyleSheet("""
            QLabel {
                background-color: #0f3460;
                border: 1px dashed #533478;
                border-radius: 4px;
                color: #555555;
                alignment: AlignCenter;
            }
        """)
        self._img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._img_label)

        # Heatmap + badge (row)
        row = QHBoxLayout()
        self._heatmap = HeatmapWidget()
        self._badge = LastDetectionBadge()
        row.addWidget(self._heatmap)
        row.addWidget(self._badge, alignment=Qt.AlignmentFlag.AlignTop)
        layout.addLayout(row)

        # Footer: health summary
        self._footer = QLabel("📊 Health: — fps — | uptime —", alignment=Qt.AlignmentFlag.AlignCenter)
        self._footer.setStyleSheet("QLabel { color: #8888aa; font: 400 10px 'Segoe UI'; }")
        layout.addWidget(self._footer)

    @pyqtSlot(QImage)
    def _on_snapshot(self, img: QImage) -> None:
        # Scale to label (480x270)
        scaled = img.scaled(480, 270, aspectRatioMode=Qt.AspectRatioMode.KeepAspectRatio,
                             transformMode=Qt.TransformMode.SmoothTransformation)
        self._img_label.setPixmap(QPixmap.fromImage(scaled))
        self._status.setText("📡 Live")
        self._status.setStyleSheet("QLabel { color: #4cc9f0; }")

    @pyqtSlot(list)
    def _on_events(self, events: list[dict]) -> None:
        if events:
            self._heatmap.update_events(events)
            self._badge.update(events[0])

    @pyqtSlot(dict)
    def _on_health(self, health: dict) -> None:
        stats = health.get("detection", {})
        fps = stats.get("fps", 0.0) if isinstance(stats, dict) else 0
        system = health.get("system", {})
        uptime = system.get("uptime", 0) if isinstance(system, dict) else 0
        cam_count = len(health.get("cameras", {}))
        self._footer.setText(f"📊 Detection: {fps:.1f} fps | Caméras: {cam_count} | Uptime: {uptime}s")

    def closeEvent(self, event):  # noqa: N802
        self._api.stop()
        super().closeEvent(event)


# ── Test standalone ──
if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication(sys.argv)
    # Apply brown grain theme (Gaia)
    app.setStyleSheet("""
        #FrigateDashboard {
            background-color: #1a1a2e;
            border: 1px solid #0f3460;
            border-radius: 8px;
        }
    """)
    w = FrigateDashboardWidget(
        cam_url=os.environ.get("GAIA_FRIDGE_URL", "http://127.0.0.1:5000"),
        camera=os.environ.get("GAIA_CAMERA", "usb"),
    )
    w.setWindowTitle("Gaia-Opal V1600 — Frigate Dashboard")
    w.show()
    print("[V1600] FrigateDashboard — PyQt6 ready (cam URL :5000, heatmap + events)")
    sys.exit(app.exec())
