"""ui/panels/placeholder.py — PlaceholderPanel : panneau vide (à venir)."""
from PyQt6.QtWidgets import QFrame, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt

from ui.themes import get_t
from ui.panels.base import PanelBase


class PlaceholderPanel(PanelBase):
    """Panneau de remplacement pour modules non encore implémentés."""
    def __init__(self, title, icon, desc, parent=None):
        super().__init__(parent)
        self.setObjectName("placeholder")
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(QLabel(icon), alignment=Qt.AlignmentFlag.AlignCenter)
        lbl = QLabel(title)
        lbl.setStyleSheet("font-size:20px; font-weight:600;")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(lbl)
        d = QLabel(desc)
        d.setObjectName("muted")
        d.setAlignment(Qt.AlignmentFlag.AlignCenter)
        d.setWordWrap(True)
        layout.addWidget(d)
