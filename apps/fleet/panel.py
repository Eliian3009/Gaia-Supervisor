"""Fleet app — Orca-style parallel goals."""
from __future__ import annotations

from PyQt6.QtWidgets import QPlainTextEdit

from apps.base import BaseAppPanel


class FleetPanel(BaseAppPanel):
    APP_ID = "fleet"
    TITLE = "Fleet"
    DESCRIPTION = "Objectifs parallèles — enqueue via Autopilot (Trust=0)."
    ICON = "🐋"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.goals = QPlainTextEdit()
        self.goals.setPlaceholderText("Un objectif par ligne…")
        self.goals.setMaximumHeight(100)
        self.body_layout.addWidget(self.goals)
        self.add_action_row(
            [("🚀 Enqueue fleet", self._enqueue), ("📊 Status", self.refresh)],
            [("Try spawn (blocked)", self._spawn_probe)],
        )
        self.install_simple_result_area("Enqueue des goals puis activez Autopilot.")

    def _lines(self) -> list[str]:
        lines = [ln.strip() for ln in self.goals.toPlainText().splitlines() if ln.strip()]
        return lines or ["status cluster", "brief world"]

    def _enqueue(self) -> None:
        try:
            from core import autopilot as ap

            goals = self._lines()
            res = ap.enqueue_goal(
                f"orca_spawn goals={goals}",
                priority=8,
                meta={"app": "fleet", "goals": goals},
            )
            if res.get("ok"):
                self.open_app_requested.emit("autopilot")
            self._show(res)
        except Exception as e:
            self._show({"ok": False, "error": str(e)})

    def _spawn_probe(self) -> None:
        try:
            from modules.orca_orchestrator import spawn_fleet

            self._show(spawn_fleet(self._lines()))
        except Exception as e:
            self._show({"ok": False, "error": str(e)})

    def refresh(self) -> None:
        try:
            from modules.orca_orchestrator import fleet_status

            self._show(fleet_status())
        except Exception as e:
            self._show({"ok": False, "error": str(e)})

    def _show(self, res: dict) -> None:
        self.present_result("Fleet", res)
