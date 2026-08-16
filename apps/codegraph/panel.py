"""Code Graph app — CRG bridge."""
from __future__ import annotations

from PyQt6.QtWidgets import QLineEdit

from apps.base import BaseAppPanel


class CodeGraphPanel(BaseAppPanel):
    APP_ID = "codegraph"
    TITLE = "Code Graph"
    DESCRIPTION = "Impact radius / review context (SIM ou package)."
    ICON = "🕸"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.files = QLineEdit()
        self.files.setPlaceholderText("fichiers séparés par virgule (ex: modules/agent_loop.py)")
        self.body_layout.addWidget(self.files)
        self.add_action_row(
            [
                ("🔨 Build", self._build),
                ("📍 Impact", self._impact),
                ("📄 Context", self._ctx),
            ],
            [("Minimal", self._min)],
            tooltip_map={
                "🔨 Build": "Construire ou mettre à jour le graphe de code",
                "📍 Impact": "Calculer le rayon d'impact des changements",
                "📄 Context": "Récupérer le contexte de revue de code",
                "Minimal": "Contexte minimal pour la revue de code",
            },
        )
        self.install_simple_result_area("Analyse du graphe de code — détails en JSON.")

    def _files_list(self) -> list:
        raw = self.files.text().strip()
        return [x.strip() for x in raw.split(",") if x.strip()] if raw else []

    def _build(self) -> None:
        self._show(self.call_tool("build_or_update"))

    def _impact(self) -> None:
        self._show(
            self.call_tool(
                "get_impact_radius",
                files=self._files_list() or ["modules/agent_loop.py"],
            )
        )

    def _ctx(self) -> None:
        self._show(
            self.call_tool(
                "get_review_context",
                files=self._files_list() or ["gaia_opal.py"],
            )
        )

    def _min(self) -> None:
        self._show(self.call_tool("get_minimal_context"))

    def _show(self, res: dict) -> None:
        self.present_result("Code Graph", res)

    def refresh(self) -> None:
        self._build()
