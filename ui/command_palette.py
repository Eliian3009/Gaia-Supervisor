"""Palette de commandes Ga-ia (Ctrl+K) — refonte UI.

Overlay central amber/glass : filtre les 32 panneaux du registry et saute
vers celui choisi (Entree / clic). Navigation clavier complete.
Palette conservee (aucun changement de theme).
"""
from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QKeyEvent, QPalette, QColor
from PyQt6.QtWidgets import (
    QFrame, QLineEdit, QListWidget, QListWidgetItem,
    QVBoxLayout, QWidget,
)

from apps.registry import list_apps


class CommandPalette(QFrame):
    """Overlay Ctrl+K — saute vers un panneau du registry."""

    app_selected = pyqtSignal(str)  # app_id

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("command_palette")
        self.setWindowFlags(Qt.WindowType.SubWindow | Qt.WindowType.FramelessWindowHint)
        self._all = [(s.app_id, s.icon, s.title, s.description) for s in list_apps()]
        self._build_ui()
        self._populate("")

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(8)
        self._edit = QLineEdit()
        self._edit.setObjectName("command_palette_input")
        self._edit.setPlaceholderText("Rechercher un module…  (↑↓ naviguer, ↵ ouvrir, Esc fermer)")
        self._edit.textChanged.connect(self._populate)
        self._edit.returnPressed.connect(self._activate_current)
        root.addWidget(self._edit)
        self._list = QListWidget()
        self._list.setObjectName("command_palette_list")
        self._list.itemActivated.connect(self._on_item_activated)
        root.addWidget(self._list, 1)

    def _populate(self, text: str) -> None:
        self._list.clear()
        q = text.strip().lower()
        for app_id, icon, title, desc in self._all:
            if not q or q in title.lower() or q in app_id.lower() or q in desc.lower():
                item = QListWidgetItem(f"{icon}  {title}")
                item.setData(Qt.ItemDataRole.UserRole, app_id)
                self._list.addItem(item)
        if self._list.count():
            self._list.setCurrentRow(0)

    def _activate_current(self) -> None:
        it = self._list.currentItem()
        if it:
            self._on_item_activated(it)

    def _on_item_activated(self, item: QListWidgetItem) -> None:
        app_id = item.data(Qt.ItemDataRole.UserRole)
        self.app_selected.emit(app_id)
        self.hide()

    def open_at(self, parent_rect) -> None:
        """Affiche l'overlay centre, au-dessus du parent."""
        self._edit.clear()
        self._populate("")
        self.resize(min(520, parent_rect.width() - 80), min(420, parent_rect.height() - 80))
        x = parent_rect.x() + (parent_rect.width() - self.width()) // 2
        y = parent_rect.y() + (parent_rect.height() - self.height()) // 3
        self.move(x, y)
        self.show()
        self.raise_()
        self._edit.setFocus()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.key() == Qt.Key.Key_Escape:
            self.hide()
            return
        if event.key() == Qt.Key.Key_Down:
            self._list.setCurrentRow(min(self._list.currentRow() + 1, self._list.count() - 1))
            return
        if event.key() == Qt.Key.Key_Up:
            self._list.setCurrentRow(max(self._list.currentRow() - 1, 0))
            return
        super().keyPressEvent(event)
