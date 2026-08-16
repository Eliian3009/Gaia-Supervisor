"""Autopilot app — vue simple : Activer · Objectif · Statut."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPushButton

from apps.base import BaseAppPanel


class AutopilotPanel(BaseAppPanel):
    APP_ID = "autopilot"
    TITLE = "Autopilot"
    DESCRIPTION = "Mode autonome — file d'objectifs, audit, kill-switch."
    ICON = "🚀"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        self.summary = QLabel("Autopilot OFF — confirmation requise (Trust=0).")
        self.summary.setObjectName("muted")
        self.summary.setWordWrap(True)
        self.body_layout.addWidget(self.summary)

        self.add_action_row(
            [("▶ Activer", self._on), ("⏹ Désactiver", self._off), ("📋 Statut", self.refresh)],
            [("Kill-switch", self._kill), ("Audit", self._audit), ("Tick", self._tick)],
            tooltip_map={
                "▶ Activer": "Activer le mode Autopilot (file d'objectifs)",
                "⏹ Désactiver": "Désactiver le mode Autopilot",
                "📋 Statut": "Afficher le statut de l'Autopilot",
                "Kill-switch": "Arrêt d'urgence de l'Autopilot (tout stopper)",
                "Audit": "Consulter le journal d'audit de l'Autopilot",
                "Tick": "Exécuter un cycle manuel (tick) de l'Autopilot",
            },
        )

        form = QHBoxLayout()
        self.goal_edit = QLineEdit()
        self.goal_edit.setPlaceholderText("Objectif pour Autopilot…")
        form.addWidget(self.goal_edit, 1)
        add = QPushButton("Ajouter objectif")
        add.setObjectName("primary")
        add.setToolTip("Ajouter un objectif a la file d'autopilot")
        add.clicked.connect(self._enqueue)
        form.addWidget(add)
        self.body_layout.addLayout(form)

        self.install_simple_result_area("Activez consciemment — Autopilot exécute des objectifs pour vous.")

    def refresh(self) -> None:
        try:
            from core import autopilot as ap

            res = {"ok": True, "result": ap.status()}
            en = res["result"].get("effective_enabled")
            self.summary.setText(
                f"Autopilot {'ON' if en else 'OFF'} · "
                f"file={res['result'].get('queue_len', 0)} · "
                f"policy={res['result'].get('policy', '—')}"
            )
            self.present_result("Statut Autopilot", res)
        except Exception as exc:
            self.set_status(str(exc), False)

    def _on(self) -> None:
        from core import autopilot as ap

        res = ap.enable(15)
        self._show(res, "Autopilot activé")
        if res.get("ok") and res.get("effective_enabled"):
            try:
                from modules.agent_loop import start_autonomy_thread

                start_autonomy_thread("head")
            except Exception as exc:
                self.set_status(f"thread: {exc}", False)
        else:
            self.summary.setText(
                f"Autopilot non activé — {res.get('error') or res.get('code') or 'kill-switch'}"
            )
        self.refresh()

    def _off(self) -> None:
        from core import autopilot as ap

        self._show(ap.disable(), "Autopilot désactivé")
        self.refresh()

    def _kill(self) -> None:
        from core import autopilot as ap

        self._show(ap.kill_switch(True), "Kill-switch")
        self.refresh()

    def _enqueue(self) -> None:
        from core import autopilot as ap

        goal = self.goal_edit.text().strip()
        if not goal:
            self.set_status("Saisissez un objectif.", False)
            return
        self._show(ap.enqueue_goal(goal), "Objectif ajouté")
        self.goal_edit.clear()
        self.refresh()

    def _tick(self) -> None:
        try:
            from modules.agent_loop import get_agent_loop

            self._show(get_agent_loop().tick(), "Tick")
        except Exception as exc:
            self.set_status(str(exc), False)
        self.refresh()

    def _audit(self) -> None:
        from core import autopilot as ap

        self._show(ap.read_audit(40), "Audit")

    def _show(self, res: dict, title: str) -> None:
        self.present_result(title, res if isinstance(res, dict) else {"ok": True, "result": res})
