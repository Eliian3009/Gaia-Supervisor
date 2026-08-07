"""ui/preview.py — PreviewPane (panneau d'aperçu droit, repliable).

Alimenté par main_window : clic sur une entrée de la sidebar -> show_content.
"""
from PyQt6.QtWidgets import QFrame, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt

from ui.themes import get_t


class PreviewPane(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("preview")
        self.setFixedWidth(240)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)
        title = QLabel("🔍 Preview")
        title.setObjectName("title")
        layout.addWidget(title)
        self._content = QLabel("Sélectionne un élément\ndans la liste latérale\npour l'apercevoir")
        self._content.setObjectName("muted")
        self._content.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._content.setWordWrap(True)
        layout.addWidget(self._content, 1)
        self.setVisible(True)

    def show_content(self, text, kind="text"):
        t = get_t()
        if kind == "module":
            header = "📂 MODULE"
        elif kind == "alert":
            header = "⚠️ ALERTE"
        else:
            header = "📄 ÉLÉMENT"
        self._content.setText(f"{header}\n\n{text}")
        self._content.setStyleSheet(f"color:{t['muted']}; font-size:12px;")
