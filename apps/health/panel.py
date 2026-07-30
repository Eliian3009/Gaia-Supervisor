"""apps/health/panel.py — Diagnostic matériel + présence + télémétrie."""
from __future__ import annotations

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QPlainTextEdit, QPushButton, QHBoxLayout

from apps.base import BaseAppPanel


class HealthPanel(BaseAppPanel):
    APP_ID = "health"
    APP_TITLE = "Santé"
    APP_DESCRIPTION = "Diagnostic hardware, présence, télémétrie (mode dégradé OK)"
    APP_ICON = "💚"

    def build_ui(self):
        self.out = QPlainTextEdit()
        self.out.setReadOnly(True)
        self.body_layout.addWidget(self.out, 1)

        row = QHBoxLayout()
        btn = QPushButton("🔎 Diagnostiquer")
        btn.setObjectName("primary")
        btn.clicked.connect(self.refresh)
        row.addWidget(btn)
        self.body_layout.addLayout(row)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self.refresh)
        self._timer.start(12000)
        self.refresh()

    def refresh(self):
        lines = []

        diag = self.call_tool("diagnose")
        if isinstance(diag, dict) and diag.get("ok") is False:
            lines.append(f"⚠ diagnose: {diag.get('error')}")
        else:
            data = diag.get("result", diag) if isinstance(diag, dict) else diag
            lines.append("══ Diagnostic matériel ══")
            lines.append(self.fmt_json(data, limit=1500))

        lines.append("")
        status = self.call_tool("get_status")
        if isinstance(status, dict) and status.get("ok") is False:
            lines.append(f"⚠ présence: {status.get('error')}")
        else:
            data = status.get("result", status) if isinstance(status, dict) else status
            lines.append("══ Présence ══")
            lines.append(self.fmt_json(data, limit=800))

        lines.append("")
        try:
            from telemetry import get_telemetry
            tel = get_telemetry()
            snap = tel.snapshot() if hasattr(tel, "snapshot") else (
                tel.status() if hasattr(tel, "status") else str(tel)
            )
            lines.append("══ Télémétrie ══")
            lines.append(self.fmt_json(snap, limit=800))
        except Exception as e:
            lines.append(f"· télémétrie indisponible: {e}")

        self.out.setPlainText("\n".join(lines))
        self.set_status("Santé actualisée")
