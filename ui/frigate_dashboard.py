"""ui/frigate_dashboard.py — Widget PyQt6 live Frigate Dashboard (V1600).

Affiche en temps réel :
  - Snapshot caméra (RTSP :8554/usb → JPEG via Frigate :5000)
  - Heatmap détecteurs (person/cat/dog/car)
  - Statut présence + last detection
  - Health Frigate (fps / uptime)

Trust=0 — RTSP local, aucun token.
"""
from __future__ import annotations

import os
import sys
from typing import Optional

from PyQt6.QtCore import Qt, pyqtSlot
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QFrame,
)

from ui.frigate_api import FrigateAPI, DEFAULT_CAMERA, DEFAULT_FRIDGE_URL
from ui.heatmap_widget import HeatmapWidget
from ui.last_detection_badge import LastDetectionBadge


class FrigateDashboardWidget(QWidget):
    """Widget PyQt6 principal — Caméra live + heatmap + health."""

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

        header = QHBoxLayout()
        header.addWidget(QLabel("🎥 Camera " + self.camera))
        self._status = QLabel("📡 Connecting...", alignment=Qt.AlignmentFlag.AlignRight)
        self._status.setStyleSheet("QLabel { color: #00adb5; }")
        header.addWidget(self._status)
        layout.addLayout(header)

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

        row = QHBoxLayout()
        self._heatmap = HeatmapWidget()
        self._badge = LastDetectionBadge()
        row.addWidget(self._heatmap)
        row.addWidget(self._badge, alignment=Qt.AlignmentFlag.AlignTop)
        layout.addLayout(row)

        self._footer = QLabel("📊 Health: — fps — | uptime —", alignment=Qt.AlignmentFlag.AlignCenter)
        self._footer.setStyleSheet("QLabel { color: #8888aa; font: 400 10px 'Segoe UI'; }")
        layout.addWidget(self._footer)

    @pyqtSlot(QImage)
    def _on_snapshot(self, img: QImage) -> None:
        scaled = img.scaled(480, 270, aspectRatioMode=Qt.AspectRatioMode.KeepAspectRatio,
                             transformMode=Qt.TransformationMode.SmoothTransformation)
        self._img_label.setPixmap(QPixmap.fromImage(scaled))
        self._status.setText("📡 Live")
        self._status.setStyleSheet("QLabel { color: #4cc9f0; }")

    def _on_events(self, events: list[dict]) -> None:
        if events:
            self._heatmap.update_events(events)
            self._badge.update(events[0])

    def _on_health(self, health: dict) -> None:
        stats = health.get("detection", {})
        fps = stats.get("fps", 0.0) if isinstance(stats, dict) else 0
        system = health.get("system", {})
        uptime = system.get("uptime", 0) if isinstance(system, dict) else 0
        cam_count = len(health.get("cameras", {}))
        self._footer.setText(f"📊 Detection: {fps:.1f} fps | Caméras: {cam_count} | Uptime: {uptime}s")

    def closeEvent(self, event):
        self._api.stop()
        super().closeEvent(event)


if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication(sys.argv)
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
