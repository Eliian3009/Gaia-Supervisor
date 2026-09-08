"""ui/last_detection_badge.py — Badge de dernière détection."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QLabel


class LastDetectionBadge(QLabel):
    """Badge couleur pour la dernière détection."""

    def __init__(self):
        super().__init__("— Aucune détection")
        self.setFixedHeight(24)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._apply_style("#555555")

    def update(self, detection: dict) -> None:
        label = (detection.get("label") or "unknown")
        score = float(detection.get("score", 0.0))
        ts = detection.get("started_at", 0)
        if isinstance(ts, (int, float)):
            from datetime import datetime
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
