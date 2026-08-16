"""Files / RAG app panel — vue simple."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLineEdit

from apps.base import BaseAppPanel


class FilesPanel(BaseAppPanel):
    APP_ID = "files"
    TITLE = "Fichiers"
    DESCRIPTION = "Cherchez dans vos documents en posant une question en français."
    ICON = "📁"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        row = QHBoxLayout()
        self.query_edit = QLineEdit()
        self.query_edit.setPlaceholderText("Ex. : budget vacances, contrat, facture…")
        self.query_edit.returnPressed.connect(self._query)
        row.addWidget(self.query_edit, 1)
        self.body_layout.addLayout(row)

        self.add_action_row(
            [("🔍 Chercher", self._query), ("📂 Indexer", self._index)],
            [("Snapshots", self._snapshots), ("OCR cloud", self._ocr_hf)],
            tooltip_map={
                "🔍 Chercher": "Rechercher dans les documents indexés",
                "📂 Indexer": "Indexer les documents pour la recherche",
                "Snapshots": "Lister les instantanés d'archive",
                "OCR cloud": "Reconnaître du texte via OCR (cloud HF)",
            },
        )
        self.install_simple_result_area("Indexez une fois, puis posez vos questions.")

    def refresh(self) -> None:
        self._snapshots()

    def _query(self) -> None:
        q = self.query_edit.text().strip()
        if not q:
            self.set_status("Saisissez une question", False)
            return
        self.present_result("Recherche", self.call_tool("docs_query", q=q, top_k=5))

    def _index(self) -> None:
        self.present_result("Indexation", self.call_tool("index_docs"))

    def _snapshots(self) -> None:
        self.present_result("Snapshots", self.call_tool("list_snapshots"))

    def _ocr_hf(self) -> None:
        self.present_result("OCR cloud (opt-in)", self.call_tool("hf_ocr", file_path=""))
