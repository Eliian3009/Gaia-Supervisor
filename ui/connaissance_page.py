"""ui/connaissance_page.py — Gestion connaissance (+ DeepTutor si dispo)."""
from __future__ import annotations

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QTabWidget,
    QPlainTextEdit,
    QHBoxLayout,
)


def _deeptutor_status() -> str:
    try:
        from ui.deeptutor_page import DeepTutorPage  # noqa: F401
        return (
            "DeepTutor: module UI present — onglet 2. "
            "Si le service local est arrete, l'onglet l'indiquera (pas de faux online)."
        )
    except Exception as e:
        return (
            f"DeepTutor: non disponible ({e.__class__.__name__}). "
            "Utilise Projet → Docs/RAG pour le savoir local."
        )


class ConnaissancePage(QWidget):
    def __init__(self, main_window, deeptutor_widget: QWidget, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self.deeptutor_widget = deeptutor_widget
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        head = QHBoxLayout()
        title = QLabel("Gestion connaissance")
        title.setObjectName("title")
        head.addWidget(title)
        head.addStretch()
        layout.addLayout(head)
        tabs = QTabWidget()
        self.overview = QPlainTextEdit()
        self.overview.setReadOnly(True)
        self._fill_overview()
        tabs.addTab(self.overview, "1 · Vue d'ensemble")
        tabs.addTab(deeptutor_widget, "2 · DeepTutor")
        layout.addWidget(tabs, 1)
        self.tabs = tabs

    def _fill_overview(self) -> None:
        self.overview.setPlainText(
            "Espace Gestion connaissance\n\n"
            "1. Vue d'ensemble — carte du savoir Ga-iA\n"
            "2. DeepTutor — tutorat / explications\n\n"
            f"{_deeptutor_status()}\n\n"
            "Notes de projet & docs RAG: tuile Projet.\n"
            "Open Notebook (si lance) complete la base documentaire.\n"
            "Trust=0: rien ne sort sans journal Config → Trust."
        )

    def refresh(self):
        self._fill_overview()
        w = self.tabs.currentWidget()
        fn = getattr(w, "refresh", None)
        if callable(fn):
            fn()
