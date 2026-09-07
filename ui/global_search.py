"""Recherche globale — Ctrl+K pour trouver module/outil instantanément."""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QLineEdit, QVBoxLayout, QWidget
)

from ui.themes import get_t


class SearchResult(QFrame):
    """Résultat de recherche cliquable."""

    clicked = pyqtSignal(str)

    def __init__(self, icon: str, name: str, description: str, parent=None):
        super().__init__(parent)
        self.setObjectName("search_result")
        self._name = name

        t = get_t()
        self.setStyleSheet(f"""
            QFrame#search_result {{
                background: {t["panel2"]};
                border: 1px solid {t["line"]};
                border-radius: 6px;
                padding: 8px;
            }}
            QFrame#search_result:hover {{
                background: {t["sel"]};
                border-color: {t["accent"]};
            }}
        """)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(10, 6, 10, 6)
        lay.setSpacing(10)

        lbl_icon = QLabel(icon)
        lbl_icon.setStyleSheet("font-size: 18px;")
        lay.addWidget(lbl_icon)

        text_lay = QVBoxLayout()
        text_lay.setSpacing(2)
        lbl_name = QLabel(name)
        lbl_name.setObjectName("title")
        lbl_name.setStyleSheet("font-size: 13px; font-weight: 600;")
        text_lay.addWidget(lbl_name)

        lbl_desc = QLabel(description)
        lbl_desc.setObjectName("muted")
        lbl_desc.setStyleSheet("font-size: 11px;")
        text_lay.addWidget(lbl_desc)
        lay.addLayout(text_lay)
        lay.addStretch()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self._name)
        super().mousePressEvent(event)


class GlobalSearch(QWidget):
    """Barre de recherche globale — Ctrl+K."""

    result_selected = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("global_search")

        t = get_t()
        self.setStyleSheet(f"""
            QWidget#global_search {{
                background: {t["panel"]};
                border: 1px solid {t["line"]};
                border-radius: 12px;
            }}
        """)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        search_bar = QFrame()
        search_bar.setFixedHeight(48)
        sb_lay = QHBoxLayout(search_bar)
        sb_lay.setContentsMargins(12, 0, 12, 0)

        lbl_icon = QLabel("🔍")
        lbl_icon.setStyleSheet("font-size: 16px;")
        sb_lay.addWidget(lbl_icon)

        self._input = QLineEdit()
        self._input.setPlaceholderText("Rechercher un module, un outil… (Ctrl+K)")
        self._input.setStyleSheet(f"""
            QLineEdit {{
                background: transparent;
                color: {t["ink"]};
                border: none;
                font-size: 14px;
            }}
        """)
        self._input.textChanged.connect(self._on_text_changed)
        sb_lay.addWidget(self._input)

        lay.addWidget(search_bar)

        self._results = QWidget()
        self._results_layout = QVBoxLayout(self._results)
        self._results_layout.setContentsMargins(8, 0, 8, 8)
        self._results_layout.setSpacing(4)
        lay.addWidget(self._results)

        self._all_items = [
            ("💬", "Chat", "Conversation avec Ga-ia"),
            ("📷", "Vision", "Caméra et reconnaissance"),
            ("🎤", "Voix", "Reconnaissance et synthèse vocale"),
            ("📅", "Agenda", "Calendrier et rappels"),
            ("🌐", "Réseau", "Pare-feu, appareils, scan"),
            ("📧", "Courriel", "Envoi et réception de mails"),
            ("🎨", "Création", "Génération d'images"),
            ("📝", "Notes", "Prise de notes rapide"),
            ("⚙️", "Paramètres", "Configuration de Ga-ia"),
            ("🔒", "Sécurité", "Audit et sécurité"),
        ]

    def _on_text_changed(self, text: str):
        """Filtre les résultats selon la recherche."""
        while self._results_layout.count():
            item = self._results_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        query = text.lower().strip()
        for icon, name, desc in self._all_items:
            if query in name.lower() or query in desc.lower():
                result = SearchResult(icon, name, desc)
                result.clicked.connect(self.result_selected.emit)
                self._results_layout.addWidget(result)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.hide()
        super().keyPressEvent(event)
