"""ui/panels/files.py — FilesPanel : explorateur de fichiers (démarre sur GAIA_BASE).

Migré depuis gaia_opal_panels.py. Chemin initial via config (pas en dur).
"""
import os
from pathlib import Path

from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, QListWidget, QListWidgetItem
)
from PyQt6.QtCore import Qt

from ui.themes import get_t
from ui.panels.base import PanelBase

GAIA_BASE = Path(os.environ.get("GAIA_BASE", r"D:\Gaia")).resolve()


class FilesPanel(PanelBase):
    """Explorateur de fichiers simple"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("files")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)

        t = get_t()
        bar = QHBoxLayout()
        self.path_edit = QLineEdit(str(GAIA_BASE))
        self.btn_go = QPushButton("📁 OUVRIR")
        self.btn_up = QPushButton("⬆ PARENT")
        self.btn_refresh = QPushButton("🔄")
        bar.addWidget(self.path_edit, 1)
        bar.addWidget(self.btn_up)
        bar.addWidget(self.btn_refresh)
        bar.addWidget(self.btn_go)
        layout.addLayout(bar)

        self.list = QListWidget()
        self.list.setStyleSheet(f"""
            QListWidget {{ background:{t['panel2']}; color:{t['ink']};
                border:1px solid {t['line']}; border-radius:6px; font-size:12px; }}
        """)
        self.list.itemDoubleClicked.connect(self.on_double_click)
        layout.addWidget(self.list, 1)

        self.btn_go.clicked.connect(self.load_dir)
        self.btn_up.clicked.connect(self.go_up)
        self.btn_refresh.clicked.connect(self.load_dir)
        self.path_edit.returnPressed.connect(self.load_dir)

        self.load_dir()

    def load_dir(self):
        path = Path(self.path_edit.text())
        self.list.clear()
        try:
            for p in sorted(path.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower())):
                icon = "📁" if p.is_dir() else "📄"
                size = f" ({p.stat().st_size} B)" if p.is_file() else ""
                item = QListWidgetItem(f"{icon} {p.name}{size}")
                item.setData(Qt.ItemDataRole.UserRole, str(p))
                self.list.addItem(item)
        except Exception as e:
            self.list.addItem(f"❌ Erreur: {e}")

    def go_up(self):
        path = Path(self.path_edit.text()).parent
        self.path_edit.setText(str(path))
        self.load_dir()

    def on_double_click(self, item):
        path = Path(item.data(Qt.ItemDataRole.UserRole))
        if path.is_dir():
            self.path_edit.setText(str(path))
            self.load_dir()
        else:
            try:
                os.startfile(str(path))  # Windows open
            except Exception:
                pass
