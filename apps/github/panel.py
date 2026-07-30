"""apps/github/panel.py — Recherche repos GitHub (search_repos / repo_info)."""
from __future__ import annotations

from PyQt6.QtWidgets import (
    QLineEdit, QPushButton, QHBoxLayout, QPlainTextEdit, QListWidget, QLabel,
)

from apps.base import BaseAppPanel


class GithubPanel(BaseAppPanel):
    APP_ID = "github"
    APP_TITLE = "GitHub"
    APP_DESCRIPTION = "Recherche publique de dépôts + infos repo (offline → erreur propre)"
    APP_ICON = "🐙"

    def build_ui(self):
        row = QHBoxLayout()
        self.query = QLineEdit()
        self.query.setPlaceholderText("requête (ex: cadquery stl)")
        self.query.returnPressed.connect(self._search)
        row.addWidget(self.query)
        btn = QPushButton("🔍 Chercher")
        btn.setObjectName("primary")
        btn.clicked.connect(self._search)
        row.addWidget(btn)
        self.body_layout.addLayout(row)

        row2 = QHBoxLayout()
        self.owner = QLineEdit()
        self.owner.setPlaceholderText("owner")
        self.repo = QLineEdit()
        self.repo.setPlaceholderText("repo")
        row2.addWidget(self.owner)
        row2.addWidget(self.repo)
        btn_info = QPushButton("Info repo")
        btn_info.clicked.connect(self._info)
        row2.addWidget(btn_info)
        self.body_layout.addLayout(row2)

        self.body_layout.addWidget(QLabel("Résultats"))
        self.listw = QListWidget()
        self.body_layout.addWidget(self.listw, 1)

        self.out = QPlainTextEdit()
        self.out.setReadOnly(True)
        self.out.setMaximumHeight(140)
        self.body_layout.addWidget(self.out)

    def refresh(self):
        self.set_status("GitHub prêt")

    def _search(self):
        q = self.query.text().strip()
        if not q:
            self.set_status("Requête vide", error=True)
            return
        r = self.call_tool("search_repos", query=q, limit=10)
        self.listw.clear()
        if isinstance(r, dict) and r.get("ok") is False:
            self.set_status(str(r.get("error")), error=True)
            self.out.setPlainText(self.fmt_json(r))
            return
        data = r.get("result", r) if isinstance(r, dict) else r
        if isinstance(data, dict) and "error" in data:
            self.set_status(str(data["error"]), error=True)
            self.out.setPlainText(self.fmt_json(data))
            return
        items = data if isinstance(data, list) else []
        for it in items:
            if isinstance(it, dict):
                self.listw.addItem(
                    f"★{it.get('stars', 0)}  {it.get('name')} — {(it.get('desc') or '')[:60]}"
                )
            else:
                self.listw.addItem(str(it))
        self.out.setPlainText(self.fmt_json(items, limit=1200))
        self.set_status(f"{len(items)} repo(s)")

    def _info(self):
        owner = self.owner.text().strip()
        repo = self.repo.text().strip()
        if not owner or not repo:
            self.set_status("owner/repo requis", error=True)
            return
        r = self.call_tool("repo_info", owner=owner, repo=repo)
        data = r.get("result", r) if isinstance(r, dict) else r
        self.out.setPlainText(self.fmt_json(data))
        if isinstance(data, dict) and "error" in data and data.get("ok") is not True:
            self.set_status(str(data["error"]), error=True)
        elif isinstance(r, dict) and r.get("ok") is False:
            self.set_status(str(r.get("error")), error=True)
        else:
            self.set_status(f"Info {owner}/{repo}")
