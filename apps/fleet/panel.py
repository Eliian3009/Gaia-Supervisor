"""Fleet app — Orca-style parallel goals (réel: routeurs d'agents/Ollama local).

Spawn mutatif = Autopilot loop only. UI enqueue des goals (Trust=0).
"""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel, json_dumps


class FleetPanel(BaseAppPanel):
    APP_ID = "fleet"
    TITLE = "Fleet"
    DESCRIPTION = "Orca-style multi-goals — exécution réelle (agents/Ollama) si disponible."
    ICON = "🐋"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.summary = QLabel(
            "Fleet — Spawn mutatif Autopilot-only. Depuis l'UI : enqueue les goals."
        )
        self.summary.setObjectName("muted")
        self.summary.setWordWrap(True)
        self.body_layout.addWidget(self.summary)
        self.goals = QPlainTextEdit()
        self.goals.setPlaceholderText("Un objectif par ligne…")
        self.goals.setMaximumHeight(120)
        self.body_layout.addWidget(self.goals)
        row = QHBoxLayout()
        enqueue = QPushButton("Enqueue fleet")
        enqueue.setObjectName("primary")
        enqueue.clicked.connect(self._enqueue)
        row.addWidget(enqueue)
        probe = QPushButton("Try spawn (blocked)")
        probe.clicked.connect(self._spawn_probe)
        row.addWidget(probe)
        st = QPushButton("Status")
        st.clicked.connect(self.refresh)
        row.addWidget(st)
        self.body_layout.addLayout(row)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.body_layout.addWidget(self.output, 1)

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
                self.summary.setText(f"{len(goals)} goal(s) enqueued — active Autopilot.")
                self.open_app_requested.emit("autopilot")
            self._show(res)
        except Exception as e:
            self._show({"ok": False, "error": str(e)})

    def _spawn_probe(self) -> None:
        try:
            from modules.orca_orchestrator import spawn_fleet
            res = spawn_fleet(self._lines())
            if res.get("code") == "trust_blocked":
                self.summary.setText(
                    "Trust=0 — spawn bloqué. Utilise «Enqueue fleet» + Autopilot ON."
                )
            self._show(res)
        except Exception as e:
            self._show({"ok": False, "error": str(e)})

    def refresh(self) -> None:
        try:
            from modules.orca_orchestrator import fleet_status
            self._show(fleet_status())
        except Exception as e:
            self._show({"ok": False, "error": str(e)})

    def _show(self, res: dict) -> None:
        self.output.setPlainText(json_dumps(res))
        if res.get("code") == "trust_blocked":
            preview = res.get("error") or "Trust=0 blocked"
        else:
            run = res.get("run") or {}
            preview = (
                f"run={run.get('id', '?')} goals={len(run.get('goals') or res.get('latest') or [])}"
                if run or res.get("latest") is not None
                else str(res.get("goal") or res.get("error") or "fleet")[:200]
            )
        self.emit_preview(preview)
        self.set_status("OK" if res.get("ok") else res.get("error", "err"), res.get("ok"))
