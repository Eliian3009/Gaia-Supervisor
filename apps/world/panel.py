"""World app — WorldMonitor briefs réels (flux RSS configurés, cache offline sinon)."""
from __future__ import annotations

from PyQt6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel, json_dumps


class WorldPanel(BaseAppPanel):
    APP_ID = "world"
    TITLE = "World"
    DESCRIPTION = "Briefs WorldMonitor réels (RSS) — cache offline si réseau absent."
    ICON = "🌍"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.summary = QLabel("Intel feed local")
        self.summary.setObjectName("muted")
        self.body_layout.addWidget(self.summary)
        row = QHBoxLayout()
        self.cat = QComboBox()
        self.cat.addItems(["world", "tech", "energy"])
        row.addWidget(self.cat)
        self.country = QLineEdit()
        self.country.setPlaceholderText("pays (opt)")
        row.addWidget(self.country)
        btn = QPushButton("Brief")
        btn.setObjectName("primary")
        btn.clicked.connect(self._brief)
        row.addWidget(btn)
        cache = QPushButton("Cache")
        cache.clicked.connect(self._cache)
        row.addWidget(cache)
        self.body_layout.addLayout(row)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.body_layout.addWidget(self.output, 1)

    def _brief(self) -> None:
        from modules.worldmonitor_feed import brief
        c = self.country.text().strip() or None
        res = brief(self.cat.currentText(), country=c)
        self._show(res)

    def _cache(self) -> None:
        from modules.worldmonitor_feed import cache_status
        self._show(cache_status())

    def _show(self, res: dict) -> None:
        self.output.setPlainText(json_dumps(res))
        self.emit_preview((res.get("brief") or self.summary.text())[:220])
        self.set_status("OK" if res.get("ok") else "err", res.get("ok"))

    def refresh(self) -> None:
        self._brief()
