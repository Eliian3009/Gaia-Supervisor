"""Tool terminal app panel."""
from __future__ import annotations

import json

from PyQt6.QtWidgets import QHBoxLayout, QLineEdit, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel, json_dumps


class TerminalPanel(BaseAppPanel):
    APP_ID = "terminal"
    TITLE = "Terminal"
    DESCRIPTION = "Appel arbitraire d'un outil ToolRegistry avec arguments JSON."
    ICON = "⚙"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        row = QHBoxLayout()
        self.tool_name = QLineEdit()
        self.tool_name.setPlaceholderText("nom_outil")
        row.addWidget(self.tool_name)
        run = QPushButton("Exécuter")
        run.clicked.connect(self._run)
        row.addWidget(run)
        self.body_layout.addLayout(row)
        self.args = QPlainTextEdit()
        self.args.setPlaceholderText('{"arg": "valeur"}')
        self.args.setMaximumHeight(120)
        self.body_layout.addWidget(self.args)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.body_layout.addWidget(self.output, 1)

    def _run(self) -> None:
        try:
            kwargs = json.loads(self.args.toPlainText() or "{}")
            if not isinstance(kwargs, dict):
                raise ValueError("Les arguments doivent etre un objet JSON")
        except Exception as exc:
            self.output.setPlainText(str(exc))
            self.set_status("JSON invalide", False)
            return
        res = self.call_tool(self.tool_name.text().strip(), **kwargs)
        self.output.setPlainText(json_dumps(res))
        self.set_status("Tool call", bool(res.get("ok")))

