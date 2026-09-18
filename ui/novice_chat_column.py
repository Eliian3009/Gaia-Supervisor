"""ui/novice_chat_column.py — Colonne chat du mode novice."""
from __future__ import annotations

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from core.companion_vibes import CompanionVibe, default_vibe
from ui.amber_glass_pill import AmberGlassPillButton
from ui.chat_bubble import ChatBubble
from ui.pill_metrics import SUGGESTION_ROW_H, TAB_RELIEF, TAB_SPACING


class SuggestionChips(QWidget):
    """Barre de suggestions (chips)."""

    chip_clicked = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._layout = QHBoxLayout(self)
        self._layout.setContentsMargins(12, 0, 12, 4)
        self._layout.setSpacing(4)

    def rebuild(self, suggestions: list[str]) -> None:
        while self._layout.count():
            item = self._layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for s in suggestions[:4]:
            b = AmberGlassPillButton(s, relief=TAB_RELIEF)
            b.setCheckable(False)
            b.setObjectName("chip")
            b.clicked.connect(lambda _=False, t=s: self.chip_clicked.emit(t))
            self._layout.addWidget(b)
        self._layout.addStretch()


class NoviceChatColumn(QWidget):
    """Colonne chat du mode novice — header, messages, input."""

    message_sent = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("novice_chat_col")
        self._msg_layout = None
        self._scroll = None
        self._input = None
        self._send_btn = None
        self._chips = None
        self._build_ui()

    def _build_ui(self) -> None:
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        # Scroll area pour les messages
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._msg_host = QWidget()
        self._msg_layout = QVBoxLayout(self._msg_host)
        self._msg_layout.setContentsMargins(12, 12, 12, 12)
        self._msg_layout.addStretch()
        self._scroll.setWidget(self._msg_host)
        lay.addWidget(self._scroll, 1)

        # Suggestions chips
        self._chips = SuggestionChips()
        lay.addWidget(self._chips)

        # Input bar
        input_bar = QFrame()
        input_bar.setObjectName("novice_input")
        input_bar.setFixedHeight(56)
        il = QHBoxLayout(input_bar)
        il.setContentsMargins(12, 8, 12, 8)
        self._input = QLineEdit()
        self._input.setPlaceholderText("Décrivez ce que vous voulez…")
        self._input.returnPressed.connect(self._on_send)
        self._input.setMinimumHeight(36)
        il.addWidget(self._input, 1)
        self._send_btn = QPushButton("➤")
        self._send_btn.setFixedSize(40, 40)
        self._send_btn.clicked.connect(self._on_send)
        il.addWidget(self._send_btn)
        try:
            from ui.trust_controls import make_trust_chat_button
            self._trust_btn = make_trust_chat_button(self)
            self._trust_btn.setFixedHeight(40)
            il.addWidget(self._trust_btn)
        except Exception:
            self._trust_btn = None
        lay.addWidget(input_bar)

    def _on_send(self) -> None:
        text = self._input.text().strip()
        if text:
            self._input.clear()
            self.message_sent.emit(text)

    def add_bubble(self, role: str, text: str) -> None:
        clean = text.replace("**", "")
        if self._msg_layout is not None:
            self._msg_layout.insertWidget(self._msg_layout.count() - 1, ChatBubble(role, clean))
            QTimer.singleShot(30, self._scroll_bottom)

    def _scroll_bottom(self) -> None:
        if self._scroll is not None:
            bar = self._scroll.verticalScrollBar()
            bar.setValue(bar.maximum())

    def rebuild_chips(self, suggestions: list[str]) -> None:
        if self._chips is not None:
            self._chips.rebuild(suggestions)

    def focus_input(self) -> None:
        if self._input is not None:
            self._input.setFocus()

    def set_busy(self, busy: bool) -> None:
        if self._send_btn is not None:
            self._send_btn.setEnabled(not busy)
