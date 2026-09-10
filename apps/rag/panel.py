"""Module RAG — Recherche sémantique dans les documents locaux.

Permet d'importer des documents (PDF, DOCX, TXT, MD, etc.), de les indexer
avec des embeddings locaux (Ollama), et d'interroger en langage naturel.
100% offline, sans censure.
"""
from __future__ import annotations

from PyQt6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QListWidget,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from apps.base import BaseAppPanel


class RagPanel(BaseAppPanel):
    """Panneau RAG — Documents, indexation, recherche."""

    APP_ID = "rag"
    TITLE = "Documents RAG"
    DESCRIPTION = "Indexez vos documents et interrogez-les en langage naturel."
    ICON = "📚"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._index_result = None
        self._build_ui()

    def _build_ui(self) -> None:
        tabs = QTabWidget()
        tabs.addTab(self._import_tab(), "📥 Importer")
        tabs.addTab(self._search_tab(), "🔍 Rechercher")
        tabs.addTab(self._chat_tab(), "💬 Chat")
        self.body_layout.addWidget(tabs, 1)

    # ── Onglet Importer ───────────────────────────────────────────────────

    def _import_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)

        # Info
        info = QLabel(
            "Importez des documents (PDF, DOCX, TXT, MD, CSV, JSON, etc.) "
            "pour les indexer et pouvoir les interroger en langage naturel."
        )
        info.setWordWrap(True)
        info.setObjectName("muted")
        layout.addWidget(info)

        # Boutons
        row = QHBoxLayout()

        import_btn = QPushButton("📁 Importer un dossier")
        import_btn.setToolTip("Sélectionner un dossier à indexer")
        import_btn.clicked.connect(self._import_folder)
        row.addWidget(import_btn)

        import_file_btn = QPushButton("📄 Importer un fichier")
        import_file_btn.setToolTip("Sélectionner un fichier à indexer")
        import_file_btn.clicked.connect(self._import_file)
        row.addWidget(import_file_btn)

        layout.addLayout(row)

        # Barre de progression
        self.import_progress = QProgressBar()
        self.import_progress.setVisible(False)
        layout.addWidget(self.import_progress)

        # Résultat
        self.import_result = QPlainTextEdit()
        self.import_result.setReadOnly(True)
        self.import_result.setMaximumHeight(150)
        self.import_result.setPlaceholderText("L'état de l'indexation s'affichera ici...")
        layout.addWidget(self.import_result)

        # Info index
        index_info_btn = QPushButton("ℹ️ État de l'index")
        index_info_btn.setToolTip("Afficher les statistiques de l'index")
        index_info_btn.clicked.connect(self._show_index_info)
        layout.addWidget(index_info_btn)

        layout.addStretch()
        return page

    def _import_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Sélectionner un dossier")
        if not folder:
            return

        self.import_progress.setVisible(True)
        self.import_progress.setRange(0, 0)  # Indéterminé
        self.import_result.setPlainText(f"Indexation de {folder}...")

        try:
            from modules.rag_docs import index_docs

            result = index_docs(folder)
            self._index_result = result

            msg = (
                f"✅ Indexation terminée\n"
                f"Documents : {result['n_docs']}\n"
                f"Chunks : {result['n_chunks']}\n"
                f"Mode : {result['mode']}\n"
                f"Durée : {result['duree']:.2f}s"
            )
            self.import_result.setPlainText(msg)
            self.set_status(f"{result['n_chunks']} chunks indexés", True)
        except Exception as e:
            self.import_result.setPlainText(f"❌ Erreur : {e}")
            self.set_status(f"Erreur : {e}", False)
        finally:
            self.import_progress.setVisible(False)

    def _import_file(self) -> None:
        file, _ = QFileDialog.getOpenFileName(
            self,
            "Sélectionner un fichier",
            "",
            "Documents (*.pdf *.docx *.txt *.md *.csv *.json *.log);;Tous (*)",
        )
        if not file:
            return

        self.import_progress.setVisible(True)
        self.import_progress.setRange(0, 0)
        self.import_result.setPlainText(f"Indexation de {file}...")

        try:
            from modules.rag_docs import ingest_capture

            result = ingest_capture(file)
            if result.get("ok"):
                msg = (
                    f"✅ Fichier indexé\n"
                    f"Source : {result['source']}\n"
                    f"Chunks ajoutés : {result['added']}\n"
                    f"Mode : {result['mode']}"
                )
                self.import_result.setPlainText(msg)
                self.set_status(f"{result['added']} chunks ajoutés", True)
            else:
                self.import_result.setPlainText(f"❌ Erreur : {result.get('error')}")
                self.set_status(f"Erreur : {result.get('error')}", False)
        except Exception as e:
            self.import_result.setPlainText(f"❌ Erreur : {e}")
            self.set_status(f"Erreur : {e}", False)
        finally:
            self.import_progress.setVisible(False)

    def _show_index_info(self) -> None:
        try:
            from modules.rag_docs import index_info

            info = index_info()
            msg = (
                f"📊 État de l'index\n"
                f"Chunks : {info['count']}\n"
                f"Mise à jour : {info['updated']}\n"
                f"Dossier : {info['docs_dir']}"
            )
            self.import_result.setPlainText(msg)
        except Exception as e:
            self.import_result.setPlainText(f"❌ Erreur : {e}")

    # ── Onglet Rechercher ─────────────────────────────────────────────────

    def _search_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)

        # Barre de recherche
        row = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Votre question en langage naturel...")
        self.search_input.returnPressed.connect(self._search)
        row.addWidget(self.search_input)

        search_btn = QPushButton("🔍 Rechercher")
        search_btn.clicked.connect(self._search)
        row.addWidget(search_btn)

        layout.addLayout(row)

        # Résultats
        self.search_results = QListWidget()
        layout.addWidget(self.search_results, 1)

        # Détail
        self.search_detail = QPlainTextEdit()
        self.search_detail.setReadOnly(True)
        self.search_detail.setMaximumHeight(150)
        self.search_detail.setPlaceholderText("Sélectionnez un résultat pour voir le détail...")
        layout.addWidget(self.search_detail)

        return page

    def _search(self) -> None:
        query = self.search_input.text().strip()
        if not query:
            return

        self.search_results.clear()
        self.search_detail.setPlainText("Recherche en cours...")

        try:
            from modules.rag_docs import docs_query

            results = docs_query(query, top_k=10)

            if not results:
                self.search_detail.setPlainText("Aucun résultat trouvé.")
                self.set_status("Aucun résultat", False)
                return

            for r in results:
                score = r.get("score", 0)
                source = r.get("source", r.get("src", "Inconnu"))
                text = r.get("text", "")[:100]
                label = f"[{score:.2f}] {source}: {text}..."
                self.search_results.addItem(label)

            self.search_detail.setPlainText(
                f"{len(results)} résultats trouvés pour : {query}"
            )
            self.set_status(f"{len(results)} résultats", True)
        except Exception as e:
            self.search_detail.setPlainText(f"❌ Erreur : {e}")
            self.set_status(f"Erreur : {e}", False)

    # ── Onglet Chat ───────────────────────────────────────────────────────

    def _chat_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)

        info = QLabel(
            "💬 Chat avec vos documents\n\n"
            "Posez des questions en langage naturel. Le système cherche dans "
            "vos documents indexés et formule une réponse basée sur les passages pertinents."
        )
        info.setWordWrap(True)
        info.setObjectName("muted")
        layout.addWidget(info)

        # Historique
        self.chat_history = QPlainTextEdit()
        self.chat_history.setReadOnly(True)
        self.chat_history.setPlaceholderText("L'historique de la conversation s'affichera ici...")
        layout.addWidget(self.chat_history, 1)

        # Input
        row = QHBoxLayout()
        self.chat_input = QLineEdit()
        self.chat_input.setPlaceholderText("Votre question...")
        self.chat_input.returnPressed.connect(self._send_chat)
        row.addWidget(self.chat_input)

        send_btn = QPushButton("Envoyer")
        send_btn.clicked.connect(self._send_chat)
        row.addWidget(send_btn)

        layout.addLayout(row)

        return page

    def _send_chat(self) -> None:
        question = self.chat_input.text().strip()
        if not question:
            return

        self.chat_input.clear()
        self.chat_history.appendPlainText(f"Vous : {question}")

        try:
            from modules.rag_docs import docs_query

            results = docs_query(question, top_k=3)

            if not results:
                self.chat_history.appendPlainText("IA : Aucun document pertinent trouvé.")
                return

            # Formater la réponse
            response = "IA : D'après vos documents :\n\n"
            for i, r in enumerate(results, 1):
                source = r.get("source", r.get("src", "Inconnu"))
                text = r.get("text", "")[:200]
                response += f"{i}. [{source}] {text}...\n\n"

            self.chat_history.appendPlainText(response)
        except Exception as e:
            self.chat_history.appendPlainText(f"IA : Erreur : {e}")

    def refresh(self) -> None:
        self._show_index_info()


def build_panel(parent=None) -> "RagPanel":
    """Factory : construit le panneau RAG (point d'entrée testable)."""
    return RagPanel(parent)
