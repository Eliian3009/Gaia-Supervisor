"""Deploy app — Openship."""
from __future__ import annotations

from PyQt6.QtWidgets import QLineEdit

from apps.base import BaseAppPanel


class DeployPanel(BaseAppPanel):
    APP_ID = "deploy"
    TITLE = "Deploy"
    DESCRIPTION = "Openship — deploy via Autopilot (Trust=0 depuis l'UI)."
    ICON = "📦"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.project = QLineEdit("gaia-opal")
        self.project.setPlaceholderText("Nom du projet")
        self.body_layout.addWidget(self.project)
        self.add_action_row(
            [
                ("📋 List", self._list),
                ("📊 Status", self._status),
                ("🚀 Enqueue deploy", self._enqueue_deploy),
            ],
            [("Try deploy (blocked)", self._deploy_probe)],
        )
        self.install_simple_result_area("Enqueue un deploy puis activez Autopilot.")

    def _list(self) -> None:
        try:
            from modules.openship_deploy import openship_list

            self._show(openship_list())
        except Exception as e:
            self._show({"ok": False, "error": str(e)})

    def _status(self) -> None:
        try:
            from modules.openship_deploy import openship_status

            self._show(openship_status(self.project.text().strip() or "gaia-opal"))
        except Exception as e:
            self._show({"ok": False, "error": str(e)})

    def _enqueue_deploy(self) -> None:
        project = self.project.text().strip() or "gaia-opal"
        try:
            from core import autopilot as ap

            res = ap.enqueue_goal(
                f"openship_deploy project={project}", priority=8, meta={"app": "deploy"}
            )
            if res.get("ok"):
                self.open_app_requested.emit("autopilot")
            self._show(res)
        except Exception as e:
            self._show({"ok": False, "error": str(e), "code": "enqueue_fail"})

    def _deploy_probe(self) -> None:
        try:
            from modules.openship_deploy import openship_deploy

            self._show(openship_deploy(self.project.text().strip() or "gaia-opal", note="from Opal UI"))
        except Exception as e:
            self._show({"ok": False, "error": str(e)})

    def _show(self, res: dict) -> None:
        self.present_result("Deploy", res)

    def refresh(self) -> None:
        self._list()
