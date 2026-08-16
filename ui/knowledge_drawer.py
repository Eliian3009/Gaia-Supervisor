"""Panneau savoir partagé — mode simple (tiroir) et mode expert."""
from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)

from core.knowledge import (
    add_knowledge,
    chunk_and_index,
    format_hits_for_chat,
    list_recent_facts,
    search_all,
    status as knowledge_status,
)
from ui.themes import get_t


class KnowledgeDrawer(QFrame):
    """Centre d'intelligence — ajout, indexation, recherche."""

    closed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("knowledge_drawer")
        self._build()
        self.refresh_stats()

    def _build(self) -> None:
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 12, 14, 12)
        lay.setSpacing(10)

        t = get_t()
        accent, muted = t.get("accent", "#c87840"), t.get("muted", "#8a8078")

        head = QHBoxLayout()
        title = QLabel("Centre d'intelligence")
        title.setStyleSheet(f"font-size:14px;font-weight:700;color:{accent};")
        head.addWidget(title, 1)
        close_btn = QPushButton("✕")
        close_btn.setObjectName("drawer_close")
        close_btn.setFixedSize(28, 28)
        close_btn.setToolTip("Fermer")
        close_btn.clicked.connect(self.closed.emit)
        head.addWidget(close_btn)
        lay.addLayout(head)

        sub = QLabel("Mémoriser · indexer · retrouver")
        sub.setStyleSheet(f"font-size:10px;color:{muted};")
        lay.addWidget(sub)

        self._stats = QLabel("—")
        self._stats.setWordWrap(True)
        self._stats.setObjectName("knowledge_stats")
        lay.addWidget(self._stats)

        self._add_input = QPlainTextEdit()
        self._add_input.setPlaceholderText("Note, procédure, fait à retenir…")
        self._add_input.setMaximumHeight(88)
        lay.addWidget(self._add_input)

        self._title_input = QLineEdit()
        self._title_input.setPlaceholderText("Titre (optionnel)")
        lay.addWidget(self._title_input)

        btn_row = QHBoxLayout()
        btn_add = QPushButton("Ajouter")
        btn_add.setToolTip("Ajouter le texte au savoir Gaia (indexe automatiquement)")
        btn_add.clicked.connect(self._on_add)
        btn_idx = QPushButton("Indexer tout")
        btn_idx.setToolTip("Reconstruire l'index de tous les documents connus")
        btn_idx.clicked.connect(self._on_index)
        btn_row.addWidget(btn_add)
        btn_row.addWidget(btn_idx)
        lay.addLayout(btn_row)

        search_row = QHBoxLayout()
        self._search_input = QLineEdit()
        self._search_input.setPlaceholderText("Rechercher dans le savoir…")
        self._search_input.returnPressed.connect(self._on_search)
        search_row.addWidget(self._search_input, 1)
        btn_s = QPushButton("🔍")
        btn_s.setFixedWidth(34)
        btn_s.setToolTip("Lancer la recherche dans le savoir")
        btn_s.clicked.connect(self._on_search)
        search_row.addWidget(btn_s)
        lay.addLayout(search_row)

        self._results = QTextEdit()
        self._results.setReadOnly(True)
        self._results.setPlaceholderText("Résultats…")
        lay.addWidget(self._results, 1)

        facts_lbl = QLabel("Faits récents")
        facts_lbl.setStyleSheet(f"font-size:10px;color:{muted};")
        lay.addWidget(facts_lbl)
        self._facts = QTextEdit()
        self._facts.setReadOnly(True)
        self._facts.setMaximumHeight(96)
        lay.addWidget(self._facts)

    def refresh_stats(self) -> None:
        st = knowledge_status()
        self._stats.setText(
            f"Docs {st.get('docs_indexed', 0)} · Faits {st.get('facts', 0)} · "
            f"Vault {st.get('vault_chunks', 0)} · Ingest {st.get('ingest_files', 0)}"
        )
        lines = [f"• {(f.get('text') or '')[:56]}" for f in list_recent_facts(6)]
        self._facts.setPlainText("\n".join(lines) if lines else "—")

    def _on_add(self) -> None:
        text = self._add_input.toPlainText().strip()
        if not text:
            return
        res = add_knowledge(text, title=self._title_input.text().strip())
        self._add_input.clear()
        self._title_input.clear()
        self.refresh_stats()
        self._results.setPlainText(res.get("message", "Ajouté."))

    def _on_index(self) -> None:
        res = chunk_and_index()
        self.refresh_stats()
        self._results.setPlainText(res.get("message", "Indexation terminée."))

    def _on_search(self) -> None:
        q = self._search_input.text().strip()
        if not q:
            return
        self._results.setPlainText(format_hits_for_chat(search_all(q)))


# Compat ancien nom
KnowledgeCenter = KnowledgeDrawer
