"""Deploy app — Openship (réel SSH/rsync si cible configurée, sinon fallback honnête).

Mutation réelle = Autopilot loop only. Depuis l'UI : enqueue un goal
(Trust=0) plutôt que spoof du contexte agent_loop.
"""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel, json_dumps


class DeployPanel(BaseAppPanel):
    APP_ID = "deploy"
    TITLE = "Deploy"
    DESCRIPTION = "Openship self-host — deploy réel (SSH/rsync) si cible configurée. Deploy mutatif Autopilot-only."
    ICON = "📦"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.summary = QLabel(
            "Openship bridge — Deploy mutatif via Autopilot (enqueue), pas depuis ce bouton."
        )
        self.summary.setObjectName("muted")
        self.summary.setWordWrap(True)
        self.body_layout.addWidget(self.summary)
        self.project = QLineEdit("gaia-opal")
        self.body_layout.addWidget(self.project)
        row = QHBoxLayout()
        for label, handler in [
            ("List", self._list),
            ("Status", self._status),
            ("Enqueue deploy", self._enqueue_deploy),
            ("Try deploy (blocked)", self._deploy_probe),
        ]:
            btn = QPushButton(label)
            if label.startswith("Enqueue"):
                btn.setObjectName("primary")
            btn.clicked.connect(handler)
            row.addWidget(btn)
        self.body_layout.addLayout(row)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.body_layout.addWidget(self.output, 1)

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
        """Trust=0 UI path: queue a goal for Autopilot instead of mutating."""
        project = self.project.text().strip() or "gaia-opal"
        try:
            from core import autopilot as ap
            res = ap.enqueue_goal(f"openship_deploy project={project}", priority=8, meta={"app": "deploy"})
            if res.get("ok"):
                self.summary.setText(f"Goal enqueue — active Autopilot pour déployer «{project}».")
                self.open_app_requested.emit("autopilot")
            self._show(res)
        except Exception as e:
            self._show({"ok": False, "error": str(e), "code": "enqueue_fail"})

    def _deploy_probe(self) -> None:
        """Show trust_blocked clearly when called from manual UI."""
        try:
            from modules.openship_deploy import openship_deploy
            res = openship_deploy(self.project.text().strip() or "gaia-opal", note="from Opal UI")
            if res.get("code") == "trust_blocked":
                self.summary.setText(
                    "Trust=0 — deploy bloqué depuis l'UI. Utilise «Enqueue deploy» + Autopilot ON."
                )
            self._show(res)
        except Exception as e:
            self._show({"ok": False, "error": str(e)})

    def _show(self, res: dict) -> None:
        self.output.setPlainText(json_dumps(res))
        if res.get("code") == "trust_blocked":
            preview = res.get("error") or "Trust=0 blocked"
        else:
            preview = str(res.get("project") or res.get("goal") or res.get("error") or "deploy")[:200]
        self.emit_preview(preview)
        self.set_status("OK" if res.get("ok") else res.get("error", "err"), res.get("ok"))

    def refresh(self) -> None:
        self._list()
