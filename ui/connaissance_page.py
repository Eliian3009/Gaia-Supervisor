"""ui/connaissance_page.py — Gestion connaissance (+ DeepTutor Fonctionnel)."""
from __future__ import annotations

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTabWidget, QPlainTextEdit, QHBoxLayout


class ConnaissancePage(QWidget):
    def __init__(self, main_window, deeptutor_widget: QWidget, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self.deeptutor_widget = deeptutor_widget
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        head = QHBoxLayout()
        title = QLabel("🧠 Gestion connaissance")
        title.setObjectName("title")
        head.addWidget(title)
        head.addStretch()
        layout.addLayout(head)
        tabs = QTabWidget()
        overview = QPlainTextEdit()
        overview.setReadOnly(True)
        overview.setPlainText(
            "Espace Gestion connaissance\n\n"
            "1. Vue d'ensemble — carte du savoir Gaia\n"
            "2. DeepTutor Fonctionnel — tutorat / explications\n\n"
            "Notes projet & docs RAG : onglet Projet.\n"
            "Open Notebook (si lancé) complète la base documentaire."
        )
        tabs.addTab(overview, "1 · Vue d'ensemble")
        tabs.addTab(deeptutor_widget, "2 · DeepTutor Fonctionnel")
        layout.addWidget(tabs, 1)
        self.tabs = tabs

    def refresh(self):
        w = self.tabs.currentWidget()
        fn = getattr(w, "refresh", None)
        if callable(fn):
            fn()
