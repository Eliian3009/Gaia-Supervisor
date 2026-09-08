"""ui/minimal_bubble.py — Bulle de chat minimaliste."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout

from ui.pill_metrics import CHAT_BUBBLE_MAX_W
from ui.themes import get_t


class MinimalBubble(QFrame):
    """Bulle chat."""

    def __init__(self, role: str, text: str, parent=None):
        super().__init__(parent)
        self.setObjectName(f"min_bubble_{role}")
        outer = QHBoxLayout(self)
        outer.setContentsMargins(24, 2, 24, 2)
        box = QFrame()
        box.setObjectName(f"min_inner_{role}")
        lay = QVBoxLayout(box)
        lay.setContentsMargins(14, 10, 14, 10)
        lay.setSpacing(4)

        t = get_t()
        ink = t.get("ink", "#e8e0d8")
        accent = t.get("accent", "#c87840")
        muted = t.get("muted", "#8a8078")
        labels = {
            "user": ("Vous", accent),
            "agent": ("Ga-ia", "#7dd3c0"),
            "tool": ("Action", t.get("gold", "#d4a040")),
            "knowledge": ("Savoir", "#a78bfa"),
            "thought": ("…", muted),
            "error": ("Erreur", t.get("red", "#e06050")),
        }
        title, color = labels.get(role, ("Ga-ia", ink))
        head = QLabel(title)
        head.setStyleSheet(f"font-size:11px;font-weight:600;color:{color};background:transparent;")
        lay.addWidget(head)
        body = QLabel(text)
        body.setWordWrap(True)
        body.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        body.setMaximumWidth(CHAT_BUBBLE_MAX_W)
        body.setStyleSheet(f"font-size:16px;color:{ink};background:transparent;line-height:1.45;")
        lay.addWidget(body)

        if role == "user":
            outer.addStretch(1)
            outer.addWidget(box, 0, Qt.AlignmentFlag.AlignRight)
            outer.addStretch(2)
        else:
            outer.addStretch(2)
            outer.addWidget(box, 0, Qt.AlignmentFlag.AlignLeft)
            outer.addStretch(1)
