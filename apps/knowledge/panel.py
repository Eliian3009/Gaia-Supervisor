"""Centre d'intelligence — panneau expert (mode avancé)."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLineEdit, QPushButton, QTextEdit

from apps.base import BaseAppPanel
from core.knowledge import (
    add_knowledge,
    chunk_and_index,
    format_hits_for_chat,
    search_all,
    status as knowledge_status,
)


class KnowledgePanel(BaseAppPanel):
    APP_ID = "knowledge"
    TITLE = "Centre d'intelligence"
    ICON = "🧠"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_body()

    def _build_body(self) -> None:
        self._stats = QTextEdit()
        self._stats.setReadOnly(True)
        self._stats.setMaximumHeight(100)
        self.add_expert_section(self._stats, "État")
        self._refresh_stats()

        self._add_input = QTextEdit()
        self._add_input.setPlaceholderText("Texte à ajouter au savoir Gaia…")
        self._add_input.setMaximumHeight(80)
        self.add_expert_section(self._add_input, "Ajouter")

        row = QHBoxLayout()
        btn_add = QPushButton("Ajouter au savoir")
        btn_add.setToolTip('Ajouter un texte au savoir Gaia (indexe automatiquement)')
        btn_add.clicked.connect(self._on_add)
        btn_idx = QPushButton("Indexer tout")
        btn_idx.setToolTip("Reconstruire l'index de tous les documents connus")
        btn_idx.clicked.connect(self._on_index)
        row.addWidget(btn_add)
        row.addWidget(btn_idx)
        rag_btn = QPushButton("📚 Documents RAG")
        rag_btn.setToolTip("Ouvrir l'indexation PDF/DOCX/TXT/MD et le chat contextuel")
        rag_btn.clicked.connect(lambda: self.open_app_requested.emit("rag"))
        row.addWidget(rag_btn)
        self.body_layout.addLayout(row)

        self._search = QLineEdit()
        self._search.setPlaceholderText("Rechercher dans le savoir…")
        self._search.returnPressed.connect(self._on_search)
        self.add_expert_section(self._search, "Recherche")

        self._results = QTextEdit()
        self._results.setReadOnly(True)
        self.add_expert_section(self._results, "Résultats")

        self.install_simple_result_area("Résultats du centre d'intelligence.")
        self.add_action_row([("Rechercher", self._on_search)],
                            tooltip_map={"Rechercher": "Rechercher dans le savoir Gaia"})

    def _refresh_stats(self) -> None:
        st = knowledge_status()
        self._stats.setPlainText(
            f"Faits: {st.get('facts', 0)} | Docs: {st.get('docs_indexed', 0)} | "
            f"Vault: {st.get('vault_chunks', 0)} | Ingest: {st.get('ingest_files', 0)}"
        )

    def _on_add(self) -> None:
        text = self._add_input.toPlainText().strip()
        if not text:
            return
        res = add_knowledge(text)
        self._add_input.clear()
        self._refresh_stats()
        self.present_result("Savoir", res)

    def _on_index(self) -> None:
        res = chunk_and_index()
        self._refresh_stats()
        self.present_result("Indexation", res)

    def _on_search(self) -> None:
        q = self._search.text().strip()
        if not q:
            return
        res = search_all(q)
        self._results.setPlainText(format_hits_for_chat(res))
        self.present_result("Recherche", res)
