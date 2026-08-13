"""
ui/monitoring_dashboard.py — Widget PyQt6 monitoring temps réel (V900.2).

Affiche CPU/RAM/GPU/mesh (10s de refresh) via EventBus polling de kernel.monitoring.
Trust=0 : données hardware seulement (aucun secret exposé).

Intégration dans GaiaExpertShell (sidebar "Health" ou rail-contextuel):

    from ui.monitoring_dashboard import MonitoringDashboard
    dashboard = MonitoringDashboard()
    layout.addWidget(dashboard)
    dashboard.refresh()  # manuel
"""
from __future__ import annotations

import os
import time
import json
import threading
import logging
from typing import Any, Optional
from dataclasses import dataclass

from PyQt6.QtCore import Qt, QTimer, QUrl
from PyQt6.QtGui import QPalette, QColor, QFont
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QGridLayout, QProgressBar,
)
from PyQt6.QtNetwork import QNetworkAccessManager

log = logging.getLogger("gaia.ui.monitoring_dashboard")

# ── Config (gaia.json → gc.cfg) ──
MONITOR_HOST = os.environ.get("GAIA_MONITOR_HOST", "127.0.0.1")
MONITOR_PORT = int(os.environ.get("GAIA_MONITOR_PORT", "5500"))
REFRESH_INTERVAL_MS = int(os.environ.get("GAIA_DASHBOARD_REFRESH_MS", "10000"))  # 10s


@dataclass
class HealthSnapshot:
    """Snapshot métriques système (Trust=0)."""
    ts: float
    hostname: str
    cpu_percent: float
    ram_percent: float
    ram_used_mb: int
    disk_percent: float
    gpu_util: float
    gpu_mem_percent: float
    gpu_available: bool
    mesh_nodes: int
    mesh_status: str


class MetricBar(QProgressBar):
    """Barre de progression couleur (verte/jaune/rouge selon seuils)."""

    def __init__(self, label: str, parent=None, max_val: float = 100.0) -> None:
        super().__init__(parent)
        self.setTextVisible(True)
        self.setFormat(f"{label}: %v%")
        self.setMaximum(int(max_val))
        self.setFixedHeight(16)
        self._apply_color("green")

    def _apply_color(self, color: str) -> None:
        pal = self.palette()
        pal.setColor(QPalette.ColorRole.FullyRendered, QColor(color))
        pal.setColor(QPalette.ColorRole.Chunk, QColor(color))
        self.setPalette(pal)
        self.setStyleSheet(
            f"QProgressBar {{ text-align: center; border: 1px solid #444; }} "
            f"QProgressBar::chunk {{ background-color: {color}; }}"
        )

    def update_color(self, value: float) -> None:
        """Couleur dynamique : vert (<60) / jaune (<85) / rouge (>85)."""
        if value < 60:
            self._apply_color("green")
        elif value < 85:
            self._apply_color("yellow")
        else:
            self._apply_color("red")


class MetricRow(QWidget):
    """Ligne horizontale : Label + Value + Barre."""

    def __init__(self, title: str, parent=None) -> None:
        super().__init__(parent)
        self._layout = QHBoxLayout(self)
        self._layout.setContentsMargins(2, 2, 2, 2)
        self._title = QLabel(title)
        self._title.setMinimumWidth(120)
        self._title.setFont(QFont("Monospace", 9))
        self._value = QLabel("—")
        self._bar = MetricBar("", self)
        self._bar.setFixedWidth(120)
        self._layout.addWidget(self._title)
        self._layout.addWidget(self._value)
        self._layout.addWidget(self._bar)

    def set_value(self, value: float, unit: str = "%") -> None:
        self._value.setText(f"{value}{unit}")
        self._bar.setValue(int(value))
        self._bar.update_color(value)


class MonitoringDashboard(QWidget):
    """Widget dashboard temps réel — CPU/RAM/GPU/mesh.

    Polling HTTP /metrics/json (kernel.monitoring) via QTimer.
    Trust=0 — données hardware seulement.
    """

    def __init__(self, host: str = MONITOR_HOST, port: int = MONITOR_PORT, parent=None) -> None:
        super().__init__(parent)
        self._host = host
        self._port = port
        self._net = QNetworkAccessManager(self)
        self._last_snapshot: HealthSnapshot | None = None
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(12, 12, 12, 12)
        self._build_ui()
        self._timer = QTimer(self)
        self._timer.timeout.connect(self.refresh)
        self._timer.start(REFRESH_INTERVAL_MS)

    def _build_ui(self) -> None:
        """Construit le layout : header + métriques + mesh status."""
        # Header
        header = QHBoxLayout()
        self._title = QLabel("Gaia-Opal — Health Dashboard")
        self._title.setFont(QFont("Monospace", 11, QFont.Weight.Bold))
        self._status_dot = QLabel("●")
        self._status_dot.setStyleSheet("color: green;")
        header.addWidget(self._title)
        header.addWidget(self._status_dot)
        header.addStretch()
        self._ts_label = QLabel("Dernière: —")
        self._ts_label.setStyleSheet("color: #888; font-size: 10px;")
        header.addWidget(self._ts_label)
        self._layout.addLayout(header)

        # Séparateur
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setFrameShadow(QFrame.Shadow.Sunken)
        self._layout.addWidget(sep)

        # Métriques (grid)
        grid = QGridLayout()
        self._rows: dict[str, MetricRow] = {}
        metrics = [
            ("CPU", "cpu_percent", QColor(100, 200, 255)),
            ("RAM", "ram_percent", QColor(100, 200, 100)),
            ("Disk", "disk_percent", QColor(255, 180, 80)),
            ("GPU Util", "gpu_util", QColor(80, 180, 255)),
            ("GPU Mem", "gpu_mem_percent", QColor(80, 255, 180)),
        ]
        for i, (label, attr, color) in enumerate(metrics):
            row = MetricRow(label)
            self._rows[attr] = row
            grid.addWidget(row, i, 0)
        self._layout.addLayout(grid)

        # Status mesh
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.HLine)
        sep2.setFrameShadow(QFrame.Shadow.Sunken)
        self._layout.addWidget(sep2)
        self._mesh_label = QLabel("Mesh: —")
        self._mesh_label.setStyleSheet("padding: 4px;")
        self._layout.addWidget(self._mesh_label)

        # Hostname (Trust=0)
        self._host_label = QLabel(f"Node: {self._host}")
        self._host_label.setStyleSheet("color: #aaa; font-size: 9px;")
        self._layout.addWidget(self._host_label)
        self._layout.addStretch()

    def refresh(self) -> None:
        """Récupère /health + /metrics/json (async HTTP)."""
        try:
            from urllib.request import urlopen
            health_url = f"http://{self._host}:{self._port}/health"
            metrics_url = f"http://{self._host}:{self._port}/metrics/json"
            # /health
            try:
                with urlopen(health_url, timeout=3) as resp:
                    health = json.loads(resp.read().decode("utf-8"))
            except Exception:
                self._status_dot.setStyleSheet("color: red;")
                self._ts_label.setText("Dernière: unreachable")
                return
            # /metrics/json
            try:
                with urlopen(metrics_url, timeout=3) as resp:
                    m = json.loads(resp.read().decode("utf-8"))
            except Exception:
                m = {}

            self._status_dot.setStyleSheet("color: green;")
            self._update_metrics(m)
        except Exception as exc:
            log.debug(f"refresh: {exc}")
            self._status_dot.setStyleSheet("color: yellow;")

    def _update_metrics(self, m: dict[str, Any]) -> None:
        """Met à jour les MetricRow + mesh status."""
        try:
            ts = m.get("ts", time.time())
            ts_str = time.strftime("%H:%M:%S", time.localtime(ts))
            self._ts_label.setText(f"Dernière: {ts_str}")

            # CPU/RAM/Disk/GPU
            cpu = float(m.get("cpu_percent", 0))
            ram = float(m.get("ram_percent", 0))
            disk = float(m.get("disk_percent", 0))
            gpu_util = float(m.get("gpu_util", 0))
            gpu_mem = float(m.get("gpu_mem_percent", 0))

            self._rows["cpu_percent"].set_value(cpu)
            self._rows["ram_percent"].set_value(ram)
            self._rows["disk_percent"].set_value(disk)
            self._rows["gpu_util"].set_value(gpu_util)
            self._rows["gpu_mem_percent"].set_value(gpu_mem)

            # Mesh status
            mesh_nodes = m.get("mesh_nodes", 0)
            mesh_status = m.get("mesh_status", "unknown")
            mesh_color = {"healthy": "green", "partial": "yellow", "down": "red"}.get(mesh_status, "gray")
            self._mesh_label.setText(
                f"Mesh: {mesh_status} ({mesh_nodes}/2 nodes)"
            )
            self._mesh_label.setStyleSheet(
                f"color: {mesh_color}; font-weight: bold; padding: 4px;"
            )

            self._last_snapshot = HealthSnapshot(
                ts=ts,
                hostname=m.get("hostname", "unknown"),
                cpu_percent=cpu,
                ram_percent=ram,
                ram_used_mb=int(m.get("ram_used_mb", 0)),
                disk_percent=disk,
                gpu_util=gpu_util,
                gpu_mem_percent=gpu_mem,
                gpu_available=bool(m.get("gpu_available", False)),
                mesh_nodes=int(mesh_nodes),
                mesh_status=mesh_status,
            )
        except Exception as exc:
            log.warning(f"_update_metrics: {exc}")

    def set_manual_host(self, host: str, port: int) -> None:
        """Override host/port monitoring (pour debug/mini-PC)."""
        self._host = host
        self._port = port


if __name__ == "__main__":
    # Test headless — création widget sans QApplication full
    import pytest
    pytest.skip("Requires QApplication — run in expert_shell context")
