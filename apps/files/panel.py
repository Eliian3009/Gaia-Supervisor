"""apps/files/panel.py — RAG docs + archives (snapshots)."""
from __future__ import annotations

from PyQt6.QtWidgets import (
    QLineEdit, QPushButton, QHBoxLayout, QPlainTextEdit, QListWidget, QLabel,
)

from apps.base import BaseAppPanel


class FilesPanel(BaseAppPanel):
    APP_ID = "files"
    APP_TITLE = "Fichiers"
    APP_DESCRIPTION = "Recherche docs (RAG) + liste des snapshots d'archive"
    APP_ICON = "📁"

    def build_ui(self):
        row = QHBoxLayout()
        self.query = QLineEdit()
        self.query.setPlaceholderText("requête RAG…")
        self.query.returnPressed.connect(self._search)
        row.addWidget(self.query)
        btn = QPushButton("🔍 Chercher")
        btn.setObjectName("primary")
        btn.clicked.connect(self._search)
        row.addWidget(btn)
        btn_idx = QPushButton("📇 Indexer")
        btn_idx.clicked.connect(self._index)
        row.addWidget(btn_idx)
        self.body_layout.addLayout(row)

        self.out = QPlainTextEdit()
        self.out.setReadOnly(True)
        self.body_layout.addWidget(self.out, 1)

        self.body_layout.addWidget(QLabel("Snapshots archive"))
        self.snaps = QListWidget()
        self.snaps.setMaximumHeight(140)
        self.body_layout.addWidget(self.snaps)
        self.refresh()

    def refresh(self):
        r = self.call_tool("list_snapshots")
        self.snaps.clear()
        if isinstance(r, dict) and r.get("ok") is False:
            self.snaps.addItem(f"⚠ {r.get('error')}")
            self.set_status(str(r.get("error")), error=True)
            return
        data = r.get("result", r) if isinstance(r, dict) else r
        items = data if isinstance(data, list) else []
        if not items:
            self.snaps.addItem("(aucun snapshot)")
        for s in items:
            if isinstance(s, dict):
                self.snaps.addItem(f"{s.get('name')} — {s.get('count', 0)} fichiers")
            else:
                self.snaps.addItem(str(s))
        self.set_status(f"{len(items)} snapshot(s)")

    def _search(self):
        q = self.query.text().strip()
        if not q:
            self.set_status("Requête vide", error=True)
            return
        r = self.call_tool("query", q=q, top_k=5)
        if isinstance(r, dict) and r.get("ok") is False:
            self.out.setPlainText(str(r.get("error", r)))
            self.set_status(str(r.get("error")), error=True)
            return
        data = r.get("result", r) if isinstance(r, dict) else r
        self.out.setPlainText(self.fmt_json(data))
        n = len(data) if isinstance(data, list) else 1
        self.set_status(f"{n} résultat(s)")

    def _index(self):
        self.set_status("Indexation…")
        r = self.call_tool("index_docs")
        if isinstance(r, dict) and r.get("ok") is False:
            self.set_status(str(r.get("error")), error=True)
            self.out.setPlainText(str(r))
            return
        data = r.get("result", r) if isinstance(r, dict) else r
        self.out.setPlainText(f"Indexé: {data} chunks")
        self.set_status(f"Index OK ({data})")
