"""Fleet app — Orca-style parallel goals."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel, json_dumps


class FleetPanel(BaseAppPanel):
    APP_ID = "fleet"
    TITLE = "Fleet"
    DESCRIPTION = "Orca-style multi-goals (SIM worktrees)."
    ICON = "🐋"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.summary = QLabel("Fleet orchestrator")
        self.summary.setObjectName("muted")
        self.body_layout.addWidget(self.summary)
        self.goals = QPlainTextEdit()
        self.goals.setPlaceholderText("Un objectif par ligne…")
        self.goals.setMaximumHeight(120)
        self.body_layout.addWidget(self.goals)
        row = QHBoxLayout()
        spawn = QPushButton("Spawn")
        spawn.setObjectName("primary")
        spawn.clicked.connect(self._spawn)
        row.addWidget(spawn)
        st = QPushButton("Status")
        st.clicked.connect(self.refresh)
        row.addWidget(st)
        self.body_layout.addLayout(row)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.body_layout.addWidget(self.output, 1)

    def _spawn(self) -> None:
        from modules.orca_orchestrator import spawn_fleet
        lines = [ln.strip() for ln in self.goals.toPlainText().splitlines() if ln.strip()]
        self._show(spawn_fleet(lines or ["status cluster", "brief world"]))

    def refresh(self) -> None:
        from modules.orca_orchestrator import fleet_status
        self._show(fleet_status())

    def _show(self, res: dict) -> None:
        self.output.setPlainText(json_dumps(res))
        run = res.get("run") or {}
        self.emit_preview(f"run={run.get('id', '?')} goals={len(run.get('goals') or res.get('latest') or [])}")
        self.set_status("OK" if res.get("ok") else res.get("error", "err"), error=not res.get("ok"))
