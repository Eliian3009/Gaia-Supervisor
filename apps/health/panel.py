"""Health app panel."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel


class HealthPanel(BaseAppPanel):
    APP_ID = "health"
    TITLE = "Santé"
    DESCRIPTION = "Diagnostic matériel, présence et télémétrie si disponible."
    ICON = "💚"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        row = QHBoxLayout()
        for label, handler in [
            ("Diagnose", self._diagnose),
            ("Presence", self._presence),
            ("Telemetry", self._telemetry),
            ("Snapshot santé", self._snapshot),
        ]:
            btn = QPushButton(label)
            btn.clicked.connect(handler)
            row.addWidget(btn)
        self.body_layout.addLayout(row)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.body_layout.addWidget(self.output, 1)

    def refresh(self) -> None:
        self._diagnose()

    def _show(self, title: str, res: dict) -> None:
        self.show_tool_result(res, title=title, output=self.output)

    def _diagnose(self) -> None:
        self._show("Diagnostic matériel", self.call_tool("diagnose"))

    def _presence(self) -> None:
        self._show("Presence", self.call_tool("get_status"))

    def _snapshot(self) -> None:
        self._show("Snapshot santé", self.call_tool("health_snapshot"))

    def _telemetry(self) -> None:
        try:
            import telemetry

            summary = telemetry.get_telemetry().get_summary()
            res = {"ok": True, "result": summary if summary is not None else {"summary": "(vide)"}}
        except Exception as exc:
            res = {"ok": False, "error": str(exc)}
        self._show("Telemetry", res)
