"""Autopilot app — queue, enable/disable, kill-switch, audit."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel, json_dumps


class AutopilotPanel(BaseAppPanel):
    APP_ID = "autopilot"
    TITLE = "Autopilot"
    DESCRIPTION = "Mode autonome: file d'objectifs, audit, kill-switch."
    ICON = "🚀"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._last = None
        self._build_ui()

    def _build_ui(self) -> None:
        self.summary = QLabel("Autopilot OFF — Trust=0 interactif.")
        self.summary.setObjectName("muted")
        self.summary.setWordWrap(True)
        self.body_layout.addWidget(self.summary)

        row = QHBoxLayout()
        for label, handler in [
            ("ON", self._on),
            ("OFF", self._off),
            ("Kill", self._kill),
            ("Status", self.refresh),
            ("Audit", self._audit),
        ]:
            btn = QPushButton(label)
            if label == "ON":
                btn.setObjectName("primary")
            btn.clicked.connect(handler)
            row.addWidget(btn)
        self.body_layout.addLayout(row)

        form = QHBoxLayout()
        self.goal_edit = QLineEdit()
        self.goal_edit.setPlaceholderText("Objectif Autopilot…")
        form.addWidget(self.goal_edit, 1)
        add = QPushButton("Enqueue")
        add.clicked.connect(self._enqueue)
        form.addWidget(add)
        tick = QPushButton("Tick")
        tick.clicked.connect(self._tick)
        form.addWidget(tick)
        self.body_layout.addLayout(form)

        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.body_layout.addWidget(self.output, 1)

    def refresh(self) -> None:
        try:
            from core import autopilot as ap
            res = ap.status()
            self._show(res)
            en = res.get("effective_enabled")
            self.summary.setText(
                f"Autopilot {'ON' if en else 'OFF'} | policy={res.get('policy')} | queue={res.get('queue_len', 0)}"
            )
            self.emit_preview(self.summary.text())
        except Exception as e:
            self.set_status(str(e), False)

    def _on(self) -> None:
        from core import autopilot as ap
        res = ap.enable(15)
        self._show(res)
        if res.get("ok") and res.get("effective_enabled"):
            try:
                from modules.agent_loop import start_autonomy_thread
                start_autonomy_thread("head")
            except Exception as e:
                self.set_status(f"thread: {e}", False)
        else:
            self.summary.setText(
                f"Autopilot NON activé — {res.get('error') or res.get('code') or 'kill-switch'}"
            )
        self.refresh()

    def _off(self) -> None:
        from core import autopilot as ap
        self._show(ap.disable())
        self.refresh()

    def _kill(self) -> None:
        from core import autopilot as ap
        self._show(ap.kill_switch(True))
        self.refresh()

    def _enqueue(self) -> None:
        from core import autopilot as ap
        goal = self.goal_edit.text().strip()
        self._show(ap.enqueue_goal(goal))
        self.goal_edit.clear()
        self.refresh()

    def _tick(self) -> None:
        try:
            from modules.agent_loop import get_agent_loop
            self._show(get_agent_loop().tick())
        except Exception as e:
            self.set_status(str(e), False)
        self.refresh()

    def _audit(self) -> None:
        from core import autopilot as ap
        self._show(ap.read_audit(40))

    def _show(self, res: dict) -> None:
        self._last = res
        self.output.setPlainText(json_dumps(res))
        ok = res.get("ok", True)
        self.set_status("OK" if ok else res.get("error", "erreur"), ok)
