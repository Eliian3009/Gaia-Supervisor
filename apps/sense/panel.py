"""Sense app — RuView présence réelle (fallback honnête SIM si pas de matériel)."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel, json_dumps


class SensePanel(BaseAppPanel):
    APP_ID = "sense"
    TITLE = "Sense"
    DESCRIPTION = "RuView présence WiFi réelle (CSI ESP32) — fallback SIM si matériel absent."
    ICON = "📡"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.summary = QLabel("CSI présence réelle (RuView) — fallback SIM si ESP32 absent")
        self.summary.setObjectName("muted")
        self.body_layout.addWidget(self.summary)
        self.room = QLineEdit("salon")
        self.claim = QLineEdit()
        self.claim.setPlaceholderText("Texte à lint (claim-check)…")
        self.body_layout.addWidget(self.room)
        self.body_layout.addWidget(self.claim)
        row = QHBoxLayout()
        for label, handler in [("Onboard", self._onboard), ("Présence (réel)", self._presence), ("Claim check", self._claim), ("Monitor", self._mon)]:
            btn = QPushButton(label)
            btn.clicked.connect(handler)
            row.addWidget(btn)
        self.body_layout.addLayout(row)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.body_layout.addWidget(self.output, 1)

    def _onboard(self) -> None:
        from modules.ruview_bridge import onboard
        self._show(onboard("docker-demo"))

    def _presence(self) -> None:
        from modules.ruview_bridge import presence
        self._show(presence(self.room.text().strip() or "salon"))

    def _claim(self) -> None:
        from modules.ruview_bridge import claim_check
        self._show(claim_check(self.claim.text()))

    def _mon(self) -> None:
        from modules.ruview_bridge import node_monitor
        self._show(node_monitor())

    def _show(self, res: dict) -> None:
        self.output.setPlainText(json_dumps(res))
        occ = res.get("occupied")
        preview = f"occupied={occ}" if occ is not None else res.get("next") or str(res.get("issues"))
        self.emit_preview(str(preview)[:200])
        self.set_status("OK" if res.get("ok") else "err", res.get("ok"))

    def refresh(self) -> None:
        self._presence()
