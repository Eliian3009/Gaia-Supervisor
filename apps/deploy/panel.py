"""Deploy app — Openship (oblien) SIM."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel, json_dumps


class DeployPanel(BaseAppPanel):
    APP_ID = "deploy"
    TITLE = "Deploy"
    DESCRIPTION = "Openship self-host (SIM). Deploy mutatif Autopilot-only."
    ICON = "📦"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.summary = QLabel("Openship bridge")
        self.summary.setObjectName("muted")
        self.body_layout.addWidget(self.summary)
        self.project = QLineEdit("gaia-opal")
        self.body_layout.addWidget(self.project)
        row = QHBoxLayout()
        for label, handler in [("List", self._list), ("Status", self._status), ("Deploy", self._deploy)]:
            btn = QPushButton(label)
            btn.clicked.connect(handler)
            row.addWidget(btn)
        self.body_layout.addLayout(row)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.body_layout.addWidget(self.output, 1)

    def _list(self) -> None:
        from modules.openship_deploy import openship_list
        self._show(openship_list())

    def _status(self) -> None:
        from modules.openship_deploy import openship_status
        self._show(openship_status(self.project.text().strip() or "gaia-opal"))

    def _deploy(self) -> None:
        from modules.openship_deploy import openship_deploy
        # Manual UI path: temporarily allow if Autopilot ON; else show trust_blocked
        self._show(openship_deploy(self.project.text().strip() or "gaia-opal", note="from Opal UI"))

    def _show(self, res: dict) -> None:
        self.output.setPlainText(json_dumps(res))
        self.emit_preview(str(res.get("project") or res.get("error") or "deploy")[:200])
        self.set_status("OK" if res.get("ok") else res.get("error", "err"), error=not res.get("ok"))

    def refresh(self) -> None:
        self._list()
