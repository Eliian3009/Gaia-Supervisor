"""ui/sidebar.py — SidePanel (liste de contenu du module) + SidebarList.

Extraits de gaia_opal.py. SidebarList : entrées monospace style Cursor.
Le clic sur une entrée émet `item_activated(text)` (branché par main_window
vers la PreviewPane + la status bar) — plus de branche morte.
"""
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QLabel, QListWidget, QListWidgetItem
)
from PyQt6.QtCore import Qt, pyqtSignal

from ui.themes import get_t


class SidebarList(QListWidget):
    """Liste style Cursor : entrées monospace tronquées."""
    item_activated = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setVerticalScrollMode(self.ScrollMode.ScrollPerPixel)
        self.itemClicked.connect(self._on_click)

    def _on_click(self, item):
        self.item_activated.emit(item.text())

    def set_items(self, items, selected_index=0):
        self.clear()
        for text in items:
            i = QListWidgetItem(text)
            i.setToolTip(text)
            self.addItem(i)
        if items and selected_index < len(items):
            self.setCurrentRow(selected_index)


class SidePanel(QFrame):
    """Panneau latéral gauche : titre du module + liste de contenu + ClusterDots."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidepane")
        self.setFixedWidth(220)
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(6, 10, 6, 6)
        self._layout.setSpacing(2)

        self.title = QLabel()
        self.title.setObjectName("title")
        self._layout.addWidget(self.title)
        self._layout.addSpacing(6)

        self.list = SidebarList()
        self._layout.addWidget(self.list, 1)

        # Cluster dots en bas (créé par l'appelant via set_bottom_widget)
        self._bottom = None

    def set_title(self, text):
        self.title.setText(text)

    def set_bottom_widget(self, w):
        if self._bottom:
            self._layout.removeWidget(self._bottom)
            self._bottom.deleteLater()
        self._bottom = w
        self._layout.addSpacing(4)
        self._layout.addWidget(w)

    def set_items(self, items, selected_index=0):
        """Délégation à la liste interne."""
        self.list.set_items(items, selected_index)

    def apply_theme(self):
        t = get_t()
        self.setStyleSheet(f"""
            QFrame#sidepane {{ background:{t['panel']}; border-right:1px solid {t['line']}; }}
        """)