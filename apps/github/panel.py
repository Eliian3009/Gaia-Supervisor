"""GitHub app panel."""
from __future__ import annotations

from PyQt6.QtWidgets import QFormLayout, QHBoxLayout, QLineEdit, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel


class GithubPanel(BaseAppPanel):
    APP_ID = "github"
    TITLE = "GitHub"
    DESCRIPTION = "Recherche publique de repos et récupération de métadonnées."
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
        form.addRow("Recherche:", self.query)
        form.addRow("Owner:", self.owner)
        form.addRow("Repo:", self.repo)
        self.body_layout.addLayout(form)
        row = QHBoxLayout()
        search = QPushButton("Rechercher")
        search.clicked.connect(self._search)
        row.addWidget(search)
        info = QPushButton("Info repo")
        info.clicked.connect(self._info)
        row.addWidget(info)
        self.body_layout.addLayout(row)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.body_layout.addWidget(self.output, 1)

    def _show(self, title: str, res: dict) -> None:
        self.show_tool_result(res, title=title, output=self.output)

    def _search(self) -> None:
        self._show(
            "Recherche GitHub",
            self.call_tool("search_repos", query=self.query.text().strip(), limit=10),
        )

    def _info(self) -> None:
        self._show(
            "Repo info",
            self.call_tool(
                "repo_info",
                owner=self.owner.text().strip(),
                repo=self.repo.text().strip(),
            ),
        )
