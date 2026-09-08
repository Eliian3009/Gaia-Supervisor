"""ui/status_card_widget.py — Widget de carte repliable."""
from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from ui.color_constants import C_MUTED, C_WARN, C_OK, C_ERR


class StatusCard(QFrame):
    """Carte repliable avec en-tête, indicateur et action."""

    open_requested = pyqtSignal()

    def __init__(
        self,
        icon: str,
        title: str,
        module_id: str = "",
        *,
        show_summary: bool = True,
        parent=None,
    ):
        super().__init__(parent)
        self.setObjectName("status_card")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._module_id = module_id
        self._expanded = True

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 8, 10, 8)
        root.setSpacing(6)

        self._head = QWidget()
        head = QHBoxLayout(self._head)
        head.setContentsMargins(0, 0, 0, 0)
        head.setSpacing(6)
        self._dot = QLabel("●")
        self._dot.setFixedWidth(12)
        self._dot.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.set_status("idle")
        self._title = QLabel(f"{icon}  {title}")
        self._title.setObjectName("card_title")
        self._title.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        head.addWidget(self._dot)
        head.addWidget(self._title, 1)
        self._chevron = QPushButton("▾")
        self._chevron.setFixedSize(22, 22)
        self._chevron.setToolTip("Replier ou déplier cette carte")
        self._chevron.setFlat(True)
        self._chevron.setCursor(Qt.CursorShape.PointingHandCursor)
        self._chevron.setStyleSheet(f"color:{C_MUTED}; font-size:10px; border:none;")
        self._chevron.clicked.connect(self._toggle)
        head.addWidget(self._chevron)
        if module_id:
            open_btn = QPushButton("Ouvrir →")
            open_btn.setObjectName("card_action")
            open_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            open_btn.setToolTip(f"Ouvrir le module {title}")
            open_btn.clicked.connect(self.open_requested.emit)
            head.addWidget(open_btn)
        self._head.mousePressEvent = self._on_head_click  # type: ignore[method-assign]
        root.addWidget(self._head)

        self._body_host = QWidget()
        self._body_layout = QVBoxLayout(self._body_host)
        self._body_layout.setContentsMargins(0, 0, 0, 0)
        self._body_layout.setSpacing(4)
        root.addWidget(self._body_host)

        self._summary: Optional[QLabel] = None
        if show_summary:
            self._summary = QLabel("…")
            self._summary.setObjectName("card_body")
            self._summary.setWordWrap(True)
            self._body_layout.addWidget(self._summary)

    def body_layout(self) -> QVBoxLayout:
        return self._body_layout

    def set_status(self, level: str) -> None:
        """ok | warn | err | idle"""
        colors = {"ok": C_OK, "warn": C_WARN, "err": C_ERR, "idle": C_MUTED}
        self._dot.setStyleSheet(f"color:{colors.get(level, C_WARN)}; font-size:10px;")

    def set_summary(self, text: str) -> None:
        if self._summary is not None:
            self._summary.setText(text)

    def _toggle(self) -> None:
        self._expanded = not self._expanded
        self._body_host.setVisible(self._expanded)
        self._chevron.setText("▾" if self._expanded else "▸")

    def _on_head_click(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._toggle()
