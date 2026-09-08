"""ui/chat_bubble.py — Bulle de chat novice."""
from __future__ import annotations

from datetime import datetime

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout

from ui.themes import get_t


class ChatBubble(QFrame):
    """Bulle user / réflexion / réponse — sans jargon technique."""

    def __init__(self, role: str, text: str, parent=None):
        super().__init__(parent)
        self.setObjectName(f"bubble_{role}")
        outer = QHBoxLayout(self)
        outer.setContentsMargins(4, 2, 4, 2)
        box = QFrame()
        box.setObjectName(f"bubble_inner_{role}")
        lay = QVBoxLayout(box)
        lay.setContentsMargins(14, 10, 14, 10)
        lay.setSpacing(4)

        titles = {
            "user": ("Vous", "#3b82f6"),
            "thought": ("Réflexion", "#94a3b8"),
            "agent": ("Ga-ia", get_t().get("accent", "#e87830")),
            "action": ("Action", get_t().get("gold", "#e8a838")),
            "error": ("Oups", get_t().get("red", "#d94a28")),
        }
        title, color = titles.get(role, ("Ga-ia", "#e2e8f0"))
        head = QLabel(title)
        head.setStyleSheet(f"font-size:10px; font-weight:700; color:{color}; background:transparent;")
        lay.addWidget(head)

        body = QLabel(text)
        body.setWordWrap(True)
        body.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        body.setMaximumWidth(560)
        body.setStyleSheet(f"font-size:13px; color:{get_t().get('ink', '#f5e6d0')}; background:transparent; line-height:1.45;")
        lay.addWidget(body)

        time_lbl = QLabel(datetime.now().strftime("%H:%M"))
        time_lbl.setStyleSheet("font-size:9px; color:#64748b; background:transparent;")
        lay.addWidget(time_lbl)

        if role == "user":
            outer.addStretch()
            outer.addWidget(box)
        else:
            outer.addWidget(box)
            outer.addStretch()

        t = get_t()
        accent, panel2, line = t["accent"], t["panel2"], t["line"]
        styles = {
            "user": "",
            "thought": "",
            "agent": "",
            "action": f"QFrame#bubble_inner_action {{ background:{panel2}; border-radius:14px; border:1px solid {t.get('gold', '#e8a838')}; }}",
            "error": f"QFrame#bubble_inner_error {{ background:{panel2}; border-radius:14px; border:1px solid {t.get('red', '#d94a28')}; }}",
        }
        box.setStyleSheet(styles.get(role, styles.get("agent", "")))
