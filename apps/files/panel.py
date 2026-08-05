"""Files / RAG app panel."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLineEdit, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel, json_dumps


class FilesPanel(BaseAppPanel):
    APP_ID = "files"
    TITLE = "Fichiers"
    DESCRIPTION = "Recherche RAG locale, indexation documentaire et snapshots."
    ICON = "📁"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        row = QHBoxLayout()
        self.query_edit = QLineEdit()
        self.query_edit.setPlaceholderText("Question RAG")
        self.query_edit.returnPressed.connect(self._query)
        row.addWidget(self.query_edit, 1)
        for label, handler in [
            ("Query", self._query),
            ("Indexer docs", self._index),
            ("Snapshots", self._snapshots),
            ("OCR HF", self._ocr_hf),
        ]:
            btn = QPushButton(label)
            btn.clicked.connect(handler)
            row.addWidget(btn)
        self.body_layout.addLayout(row)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.body_layout.addWidget(self.output, 1)

    def refresh(self) -> None:
        self._snapshots()

    def _show(self, title: str, res: dict) -> None:
        self.output.setPlainText(json_dumps(res))
        self.set_status(title, bool(res.get("ok")))

    def _query(self) -> None:
        self._show("Query RAG", self.call_tool("query", q=self.query_edit.text().strip(), top_k=5))

    def _index(self) -> None:
        self._show("Indexation documents", self.call_tool("index_docs"))

    def _snapshots(self) -> None:
        self._show("Snapshots", self.call_tool("list_snapshots"))

    def _ocr_hf(self) -> None:
        self._show("OCR HF (opt-in)", self.call_tool("hf_ocr", file_path=""))

