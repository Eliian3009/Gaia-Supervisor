"""ui/creation_viewer.py — Visionneuse plein écran d'une création."""
from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QDialog, QLabel, QPushButton, QTextEdit, QVBoxLayout


class CreationViewer(QDialog):
    """Visionneuse plein écran d'une création (image ou texte)."""

    def __init__(self, path: str, kind: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle(Path(path).name)
        self.setMinimumSize(640, 480)
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        if kind == "image":
            lbl = QLabel()
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            pix = QPixmap(path)
            if not pix.isNull():
                lbl.setPixmap(pix.scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio,
                                          Qt.TransformationMode.SmoothTransformation))
            else:
                lbl.setText("(aperçu indisponible)")
            root.addWidget(lbl)
        else:
            te = QTextEdit()
            te.setReadOnly(True)
            try:
                te.setPlainText(Path(path).read_text(encoding="utf-8", errors="replace"))
            except Exception:
                te.setPlainText("(lecture impossible)")
            root.addWidget(te)
        close = QPushButton("Fermer")
        close.setToolTip("Fermer la visionneuse")
        close.clicked.connect(self.accept)
        root.addWidget(close)

    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        lbl = self.findChild(QLabel)
        if lbl is not None and not lbl.pixmap().isNull():
            lbl.setPixmap(lbl.pixmap().scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio,
                                              Qt.TransformationMode.SmoothTransformation))
