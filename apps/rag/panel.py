"""Module RAG — Recherche sémantique dans les documents locaux.

Permet d'importer des documents (PDF, DOCX, TXT, MD, etc.), de les indexer
avec des embeddings locaux (Ollama), et d'interroger en langage naturel.
100% offline, sans censure.

Améliorations V123 :
- Drag & drop de fichiers/dossiers
- Barre de progression détaillée
- Scores de pertinence dans les résultats
- Chat RAG conversationnel avec Ollama

Open Notebook (sidecar Docker) : onglet dédié — l'API down ne casse pas Opal.
"""
from __future__ import annotations

import os

from PyQt6.QtCore import Qt, QTimer, QThread, QUrl, pyqtSignal
from PyQt6.QtGui import QDesktopServices, QDragEnterEvent, QDropEvent
from PyQt6.QtWidgets import (
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from apps.base import BaseAppPanel


class IndexWorker(QThread):
    """Worker thread pour l'indexation non-bloquante."""
    progress = pyqtSignal(int, str)
    finished_ok = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(self, paths, parent=None):
        super().__init__(parent)
        self.paths = paths

    def run(self):
        try:
            from modules.rag_docs import ingest_capture, index_docs

            total = len(self.paths)
            total_added = 0
            for i, path in enumerate(self.paths):
                self.progress.emit(
                    int((i / total) * 100),
                    f"Indexation de {os.path.basename(path)} ({i+1}/{total})..."
                )
                if os.path.isfile(path):
                    result = ingest_capture(path)
                    if result.get("ok"):
                        total_added += result.get("added", 0)
                elif os.path.isdir(path):
                    result = index_docs(path)
                    if result.get("ok"):
                        total_added += result.get("n_chunks", 0)

            self.progress.emit(100, f"Terminé — {total_added} chunks ajoutés")
            self.finished_ok.emit({"ok": True, "added": total_added, "paths": self.paths})
        except Exception as e:
            self.error.emit(str(e))


class DropZone(QWidget):
    """Zone de drag & drop pour fichiers/dossiers."""
    files_dropped = pyqtSignal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setMinimumHeight(100)
        self.setMaximumHeight(140)
        self.setObjectName("drop_zone")

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.label = QLabel("📂 Glissez-déposez vos fichiers ici\nou cliquez pour sélectionner")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setWordWrap(True)
        self.label.setObjectName("drop_label")
        layout.addWidget(self.label)

        self.setStyleSheet("""
            QWidget#drop_zone {
                border: 2px dashed #8B7355;
                border-radius: 10px;
                background: rgba(139, 115, 85, 0.08);
            }
            QWidget#drop_zone:hover {
                border-color: #CD853F;
                background: rgba(205, 133, 63, 0.12);
            }
            QLabel#drop_label {
                color: #A0937D;
                font-size: 12px;
            }
        """)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setStyleSheet("""
                QWidget#drop_zone {
                    border: 2px solid #CD853F;
                    border-radius: 10px;
                    background: rgba(205, 133, 63, 0.2);
                }
            """)

    def dragLeaveEvent(self, event):
        self.setStyleSheet("""
            QWidget#drop_zone {
                border: 2px dashed #8B7355;
                border-radius: 10px;
                background: rgba(139, 115, 85, 0.08);
            }
        """)

    def dropEvent(self, event: QDropEvent):
        urls = event.mimeData().urls()
        paths = [url.toLocalFile() for url in urls if url.isLocalFile()]
        if paths:
            self.files_dropped.emit(paths)
        self.setStyleSheet("""
            QWidget#drop_zone {
                border: 2px dashed #8B7355;
                border-radius: 10px;
                background: rgba(139, 115, 85, 0.08);
            }
        """)

    def mousePressEvent(self, event):
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Sélectionner des fichiers",
            "",
            "Documents (*.pdf *.docx *.txt *.md *.csv *.json *.log);;Tous (*)",
        )
        if files:
            self.files_dropped.emit(files)


class RagPanel(BaseAppPanel):
    """Panneau RAG — Documents, indexation, recherche, chat."""

    APP_ID = "rag"
    TITLE = "Documents RAG"
    DESCRIPTION = "Indexez vos documents et interrogez-les en langage naturel."
    ICON = "📚"

    def __init__(self, parent=None, open_notebook_client=None):
        super().__init__(parent)
        self._index_result = None
        self._chat_history = []
        self._worker = None
        self._onb_client = open_notebook_client
        self._onb_notebook_id = None
        self._build_ui()
        if os.environ.get("GAIA_TEST_MODE") != "1":
            QTimer.singleShot(80, self._refresh_open_notebook_status)

    def _onb(self):
        if self._onb_client is None:
            from modules.open_notebook_client import OpenNotebookClient

            self._onb_client = OpenNotebookClient()
        return self._onb_client

    def _build_ui(self) -> None:
        tabs = QTabWidget()
        tabs.addTab(self._import_tab(), "📥 Importer")
        tabs.addTab(self._search_tab(), "🔍 Rechercher")
        tabs.addTab(self._chat_tab(), "💬 Chat")
        tabs.addTab(self._open_notebook_tab(), "📒 Open Notebook")
        self.tabs = tabs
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

        # Zone de drag & drop
        self.drop_zone = DropZone()
        self.drop_zone.files_dropped.connect(self._handle_dropped_files)
        layout.addWidget(self.drop_zone)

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
        self.import_progress.setFormat("%p% — %v")
        layout.addWidget(self.import_progress)

        # Label de progression
        self.import_progress_label = QLabel("")
        self.import_progress_label.setObjectName("muted")
        self.import_progress_label.setWordWrap(True)
        layout.addWidget(self.import_progress_label)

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

    def _handle_dropped_files(self, paths: list):
        """Gère les fichiers déposés via drag & drop."""
        if not paths:
            return

        self.import_progress.setVisible(True)
        self.import_progress.setRange(0, 100)
        self.import_progress.setValue(0)
        self.import_progress_label.setText(f"Préparation de {len(paths)} fichier(s)...")

        # Lancer l'indexation dans un thread séparé
        self._worker = IndexWorker(paths)
        self._worker.progress.connect(self._on_index_progress)
        self._worker.finished_ok.connect(self._on_index_finished)
        self._worker.error.connect(self._on_index_error)
        self._worker.start()

    def _on_index_progress(self, value, message):
        self.import_progress.setValue(value)
        self.import_progress_label.setText(message)

    def _on_index_finished(self, result):
        self.import_progress.setVisible(False)
        self.import_progress_label.setText("")
        added = result.get("added", 0)
        paths = result.get("paths", [])
        msg = (
            f"✅ Indexation terminée\n"
            f"Fichiers traités : {len(paths)}\n"
            f"Chunks ajoutés : {added}"
        )
        self.import_result.setPlainText(msg)
        self.set_status(f"{added} chunks ajoutés", True)

    def _on_index_error(self, error_msg):
        self.import_progress.setVisible(False)
        self.import_progress_label.setText("")
        self.import_result.setPlainText(f"❌ Erreur : {error_msg}")
        self.set_status(f"Erreur : {error_msg}", False)

    def _import_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Sélectionner un dossier")
        if not folder:
            return

        self.import_progress.setVisible(True)
        self.import_progress.setRange(0, 0)  # Indéterminé
        self.import_progress_label.setText(f"Indexation de {folder}...")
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
            self.import_progress_label.setText("")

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
        self.import_progress_label.setText(f"Indexation de {os.path.basename(file)}...")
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
            self.import_progress_label.setText("")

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

        # Résultats avec scores
        results_label = QLabel("Résultats (pertinence décroissante) :")
        results_label.setObjectName("muted")
        layout.addWidget(results_label)

        self.search_results = QListWidget()
        self.search_results.itemSelectionChanged.connect(self._on_result_selected)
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
                text = r.get("text", "")[:120]
                mode = r.get("mode", "")
                label = f"[{score:.3f}] {source} ({mode}): {text}..."
                item = QListWidgetItem(label)
                item.setData(Qt.ItemDataRole.UserRole, r)
                self.search_results.addItem(item)

            self.search_detail.setPlainText(
                f"{len(results)} résultats trouvés pour : {query}\n"
                f"Mode : {results[0].get('mode', 'inconnu')}"
            )
            self.set_status(f"{len(results)} résultats", True)
        except Exception as e:
            self.search_detail.setPlainText(f"❌ Erreur : {e}")
            self.set_status(f"Erreur : {e}", False)

    def _on_result_selected(self):
        item = self.search_results.currentItem()
        if not item:
            return
        data = item.data(Qt.ItemDataRole.UserRole)
        if not data:
            return
        source = data.get("source", data.get("src", "Inconnu"))
        score = data.get("score", 0)
        quality = data.get("quality", "N/A")
        text = data.get("text", "")
        mode = data.get("mode", "")
        detail = (
            f"Source : {source}\n"
            f"Score : {score:.4f}\n"
            f"Qualité : {quality}\n"
            f"Mode : {mode}\n"
            f"Chunk : {data.get('chunk', 0)}\n"
            f"\n{text}"
        )
        self.search_detail.setPlainText(detail)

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

        # Indicateur de contexte
        self.chat_context_label = QLabel("")
        self.chat_context_label.setObjectName("muted")
        self.chat_context_label.setWordWrap(True)
        layout.addWidget(self.chat_context_label)

        # Input
        row = QHBoxLayout()
        self.chat_input = QLineEdit()
        self.chat_input.setPlaceholderText("Votre question...")
        self.chat_input.returnPressed.connect(self._send_chat)
        row.addWidget(self.chat_input)

        send_btn = QPushButton("Envoyer")
        send_btn.clicked.connect(self._send_chat)
        row.addWidget(send_btn)

        clear_btn = QPushButton("🗑️ Effacer")
        clear_btn.setToolTip("Effacer l'historique")
        clear_btn.clicked.connect(self._clear_chat)
        row.addWidget(clear_btn)

        layout.addLayout(row)

        return page

    def _send_chat(self) -> None:
        question = self.chat_input.text().strip()
        if not question:
            return

        self.chat_input.clear()
        self.chat_history.appendPlainText(f"Vous : {question}\n")
        self.chat_context_label.setText("Recherche dans les documents...")
        self.set_status("Recherche en cours...")

        # Utiliser un timer pour ne pas bloquer l'UI
        QTimer.singleShot(50, lambda: self._process_chat(question))

    def _process_chat(self, question):
        try:
            from modules.rag_docs import rag_chat

            result = rag_chat(question, history=self._chat_history, top_k=4)

            if result.get("ok"):
                answer = result.get("answer", "")
                sources = result.get("sources", [])
                mode = result.get("mode", "")

                self.chat_history.appendPlainText(f"IA : {answer}\n")
                if sources:
                    self.chat_context_label.setText(
                        f"Sources : {', '.join(sources)} | Mode : {mode}"
                    )
                else:
                    self.chat_context_label.setText(f"Mode : {mode}")

                # Mettre à jour l'historique
                self._chat_history.append({"role": "user", "content": question})
                self._chat_history.append({"role": "assistant", "content": answer})
                self.set_status("Réponse générée", True)
            else:
                error = result.get("error", "erreur inconnue")
                self.chat_history.appendPlainText(f"IA : Erreur — {error}\n")
                self.set_status(f"Erreur : {error}", False)
        except Exception as e:
            self.chat_history.appendPlainText(f"IA : Erreur : {e}\n")
            self.set_status(f"Erreur : {e}", False)

    def _clear_chat(self):
        self.chat_history.clear()
        self.chat_history.setPlaceholderText("L'historique de la conversation s'affichera ici...")
        self.chat_context_label.setText("")
        self._chat_history = []
        self.set_status("Historique effacé", True)

    # ── Onglet Open Notebook ──────────────────────────────────────────────

    def _open_notebook_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(8)

        info = QLabel(
            "Carnets et sources Open Notebook (sidecar Docker). "
            "Si l'API est arrêtée, les onglets RAG locaux restent disponibles."
        )
        info.setWordWrap(True)
        info.setObjectName("muted")
        layout.addWidget(info)

        status_row = QHBoxLayout()
        self.onb_status_label = QLabel("○ Open Notebook — non sondé")
        self.onb_status_label.setObjectName("muted")
        self.onb_status_label.setWordWrap(True)
        status_row.addWidget(self.onb_status_label, 1)

        refresh_btn = QPushButton("↻ Actualiser")
        refresh_btn.setToolTip("Revérifier l'API Open Notebook")
        refresh_btn.clicked.connect(self._refresh_open_notebook_status)
        status_row.addWidget(refresh_btn)

        open_ui_btn = QPushButton("🌐 Ouvrir l'interface")
        open_ui_btn.setToolTip("Ouvrir l'UI Open Notebook dans le navigateur")
        open_ui_btn.clicked.connect(self._open_onb_ui)
        status_row.addWidget(open_ui_btn)
        layout.addLayout(status_row)

        self.onb_fallback = QLabel("")
        self.onb_fallback.setWordWrap(True)
        self.onb_fallback.setObjectName("muted")
        layout.addWidget(self.onb_fallback)

        nb_label = QLabel("Carnets")
        layout.addWidget(nb_label)
        self.onb_notebook_list = QListWidget()
        self.onb_notebook_list.setMaximumHeight(72)
        self.onb_notebook_list.itemSelectionChanged.connect(self._on_onb_notebook_selected)
        layout.addWidget(self.onb_notebook_list)

        nb_row = QHBoxLayout()
        self.onb_notebook_name = QLineEdit()
        self.onb_notebook_name.setPlaceholderText("Nom du carnet (défaut : config)")
        nb_row.addWidget(self.onb_notebook_name)
        create_nb_btn = QPushButton("Créer un carnet")
        create_nb_btn.clicked.connect(self._create_onb_notebook)
        nb_row.addWidget(create_nb_btn)
        layout.addLayout(nb_row)

        src_label = QLabel("Sources")
        layout.addWidget(src_label)
        self.onb_sources_list = QListWidget()
        self.onb_sources_list.setMaximumHeight(72)
        layout.addWidget(self.onb_sources_list)

        src_row = QHBoxLayout()
        self.onb_source_title = QLineEdit()
        self.onb_source_title.setPlaceholderText("Titre de la source")
        src_row.addWidget(self.onb_source_title)
        add_src_btn = QPushButton("Ajouter une source texte")
        add_src_btn.clicked.connect(self._add_onb_text_source)
        src_row.addWidget(add_src_btn)
        layout.addLayout(src_row)

        self.onb_source_text = QPlainTextEdit()
        self.onb_source_text.setPlaceholderText("Coller un texte à indexer dans Open Notebook…")
        self.onb_source_text.setMaximumHeight(64)
        layout.addWidget(self.onb_source_text)

        ask_row = QHBoxLayout()
        self.onb_ask_input = QLineEdit()
        self.onb_ask_input.setPlaceholderText("Question pour Open Notebook (search / ask)…")
        self.onb_ask_input.returnPressed.connect(self._ask_onb)
        ask_row.addWidget(self.onb_ask_input)
        ask_btn = QPushButton("Interroger")
        ask_btn.clicked.connect(self._ask_onb)
        ask_row.addWidget(ask_btn)
        layout.addLayout(ask_row)

        self.onb_ask_result = QPlainTextEdit()
        self.onb_ask_result.setReadOnly(True)
        self.onb_ask_result.setPlaceholderText("La réponse ou les extraits s'afficheront ici…")
        self.onb_ask_result.setMinimumHeight(90)
        layout.addWidget(self.onb_ask_result, 1)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidget(page)
        return scroll

    def _set_onb_down(self, error: str = "") -> None:
        detail = (error or "API injoignable").strip()
        self.onb_status_label.setText(f"○ Open Notebook — Hors ligne ({detail})")
        self.onb_fallback.setText(
            "Open Notebook n'est pas joignable (Docker arrêté ?). "
            "Le RAG local reste disponible dans les onglets Importer, Rechercher et Chat."
        )

    def _refresh_open_notebook_status(self) -> None:
        try:
            client = self._onb()
            if os.environ.get("GAIA_TEST_MODE") == "1" and os.environ.get("GAIA_OPEN_NOTEBOOK_LIVE") != "1":
                self.onb_status_label.setText("○ Open Notebook — Mode test (API non sondée)")
                self.onb_fallback.setText(
                    "Mode test : l'API n'est pas contactée. "
                    "Le RAG local reste disponible dans les autres onglets."
                )
                return
            res = client.health()
            if not res.get("ok"):
                self._set_onb_down(str(res.get("error") or "hors ligne"))
                self.set_status("Open Notebook hors ligne", False)
                return
            self.onb_status_label.setText("● Open Notebook — En ligne")
            self.onb_fallback.setText(f"Interface : {client.ui_url()}")
            self._load_onb_notebooks()
            self.set_status("Open Notebook en ligne", True)
        except Exception as exc:
            self._set_onb_down(str(exc))

    def _open_onb_ui(self) -> None:
        try:
            url = self._onb().ui_url()
            QDesktopServices.openUrl(QUrl(url))
            self.set_status(f"Ouverture {url}", True)
        except Exception as exc:
            self.set_status(f"Impossible d'ouvrir l'UI : {exc}", False)

    def _load_onb_notebooks(self) -> None:
        res = self._onb().list_notebooks()
        self.onb_notebook_list.clear()
        if not res.get("ok"):
            self._set_onb_down(str(res.get("error") or ""))
            return
        notebooks = res.get("notebooks") or []
        for nb in notebooks:
            if not isinstance(nb, dict):
                continue
            name = nb.get("name") or nb.get("id") or "?"
            item = QListWidgetItem(str(name))
            item.setData(Qt.ItemDataRole.UserRole, nb)
            self.onb_notebook_list.addItem(item)
        if self.onb_notebook_list.count() and self.onb_notebook_list.currentRow() < 0:
            self.onb_notebook_list.setCurrentRow(0)

    def _selected_onb_notebook_id(self) -> str | None:
        item = self.onb_notebook_list.currentItem()
        if item:
            data = item.data(Qt.ItemDataRole.UserRole) or {}
            nid = data.get("id")
            if nid:
                self._onb_notebook_id = str(nid)
                return str(nid)
        return self._onb_notebook_id

    def _on_onb_notebook_selected(self) -> None:
        nid = self._selected_onb_notebook_id()
        if nid:
            self._load_onb_sources(nid)

    def _create_onb_notebook(self) -> None:
        name = self.onb_notebook_name.text().strip() or self._onb().default_notebook_name()
        res = self._onb().create_notebook(name)
        if not res.get("ok"):
            self._set_onb_down(str(res.get("error") or "création refusée"))
            self.set_status(f"Carnet : {res.get('error')}", False)
            return
        notebook = res.get("notebook") or {}
        self._onb_notebook_id = notebook.get("id")
        self.onb_notebook_name.clear()
        self._load_onb_notebooks()
        self.set_status(f"Carnet créé : {name}", True)

    def _load_onb_sources(self, notebook_id: str) -> None:
        res = self._onb().list_sources(notebook_id=notebook_id)
        self.onb_sources_list.clear()
        if not res.get("ok"):
            self.onb_sources_list.addItem(f"Sources indisponibles : {res.get('error')}")
            return
        sources = res.get("sources") or []
        if not sources:
            self.onb_sources_list.addItem("(aucune source)")
            return
        for src in sources:
            if not isinstance(src, dict):
                self.onb_sources_list.addItem(str(src))
                continue
            title = src.get("title") or src.get("id") or "source"
            self.onb_sources_list.addItem(str(title))

    def _add_onb_text_source(self) -> None:
        text = self.onb_source_text.toPlainText().strip()
        if not text:
            self.set_status("Saisissez un texte à ajouter", False)
            return
        nid = self._selected_onb_notebook_id()
        title = self.onb_source_title.text().strip() or "Note Gaia"
        res = self._onb().add_text_source(text, notebook_id=nid, title=title)
        if not res.get("ok"):
            self.set_status(f"Source : {res.get('error')}", False)
            return
        self.onb_source_text.clear()
        if nid:
            self._load_onb_sources(nid)
        self.set_status("Source texte ajoutée", True)

    def _ask_onb(self) -> None:
        question = self.onb_ask_input.text().strip()
        if not question:
            return
        nid = self._selected_onb_notebook_id()
        self.onb_ask_result.setPlainText("Interrogation Open Notebook…")
        try:
            res = self._onb().ask(question, notebook_id=nid)
            if not res.get("ok"):
                self.onb_ask_result.setPlainText(
                    f"Open Notebook injoignable : {res.get('error')}\n"
                    "Utilisez l'onglet Rechercher ou Chat pour le RAG local."
                )
                self.set_status(f"Ask : {res.get('error')}", False)
                return
            answer = (res.get("answer") or "").strip()
            results = res.get("results") or []
            lines = []
            if answer:
                lines.append(answer)
            if res.get("fallback") == "search":
                lines.append("\n(Ask indisponible — résultats de recherche :)")
            for item in results[:8]:
                if isinstance(item, dict):
                    title = item.get("title") or item.get("source") or ""
                    snippet = item.get("content") or item.get("text") or item.get("final_answer") or ""
                    lines.append(f"• {title} {snippet}".strip())
                else:
                    lines.append(f"• {item}")
            self.onb_ask_result.setPlainText("\n".join(lines) or "Aucun résultat.")
            self.set_status("Réponse Open Notebook", True)
        except Exception as exc:
            self.onb_ask_result.setPlainText(
                f"Open Notebook injoignable : {exc}\n"
                "Le RAG local reste disponible dans les autres onglets."
            )
            self.set_status(f"Ask : {exc}", False)

    def refresh(self) -> None:
        self._show_index_info()
        if hasattr(self, "onb_status_label"):
            self._refresh_open_notebook_status()


def build_panel(parent=None) -> "RagPanel":
    """Factory : construit le panneau RAG (point d'entrée testable)."""
    return RagPanel(parent)
