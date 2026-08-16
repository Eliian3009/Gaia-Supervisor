"""GitHub app panel — vue simple."""
from __future__ import annotations

from PyQt6.QtWidgets import QFormLayout, QHBoxLayout, QLineEdit

from apps.base import BaseAppPanel


class GithubPanel(BaseAppPanel):
    APP_ID = "github"
    TITLE = "GitHub"
    DESCRIPTION = "Recherche de projets open source — lecture seule."
    ICON = "🐙"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        form = QFormLayout()
        self.query = QLineEdit()
        self.query.setPlaceholderText("local llm rag")
        self.owner = QLineEdit()
        self.repo = QLineEdit()
        form.addRow("Recherche :", self.query)
        form.addRow("Owner :", self.owner)
        form.addRow("Repo :", self.repo)
        self.body_layout.addLayout(form)

        self.add_action_row(
            [("🔍 Chercher", self._search), ("ℹ Infos repo", self._info)],
            [],
            tooltip_map={
                "🔍 Chercher": "Rechercher des dépôts GitHub",
                "ℹ Infos repo": "Afficher les informations d'un dépôt",
            },
        )
        self.install_simple_result_area("Recherche publique — pas de clone depuis l'app.")

    def _search(self) -> None:
        self.present_result(
            "Recherche",
            self.call_tool("search_repos", query=self.query.text().strip(), limit=10),
        )

    def _info(self) -> None:
        self.present_result(
            "Repo",
            self.call_tool("repo_info", owner=self.owner.text().strip(), repo=self.repo.text().strip()),
        )
