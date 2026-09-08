"""ui/nav_group_card.py — Groupe repliable de modules."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from apps.registry import AppSpec, panel_index
from ui.agent_tokens import agent_rail_style
from ui.nav_module_button import NavModuleButton


class NavGroupCard(QFrame):
    """Groupe repliable — couleur rail = agent."""

    def __init__(self, agent_id: str, title: str, specs: list[AppSpec], parent=None):
        super().__init__(parent)
        self.agent_id = agent_id
        self.setObjectName("nav_group")
        self._expanded = True

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self._rail = QFrame()
        self._rail.setObjectName("nav_group_rail")
        self._rail.setFixedWidth(3)
        self._rail.setStyleSheet(agent_rail_style(agent_id))
        root.addWidget(self._rail)

        inner = QWidget()
        inner_lay = QVBoxLayout(inner)
        inner_lay.setContentsMargins(10, 8, 8, 8)
        inner_lay.setSpacing(4)

        self._head = QWidget()
        head = QHBoxLayout(self._head)
        head.setContentsMargins(0, 0, 0, 0)
        head.setSpacing(6)
        self._title = QLabel(title)
        self._title.setObjectName("nav_group_title")
        self._title.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        head.addWidget(self._title, 1)
        self._count = QLabel(str(len(specs)))
        self._count.setObjectName("nav_group_count")
        self._count.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        head.addWidget(self._count)
        self._chevron = QPushButton("▾")
        self._chevron.setObjectName("nav_chevron")
        self._chevron.setFixedSize(22, 22)
        self._chevron.setToolTip("Replier ou déplier ce groupe de modules")
        self._chevron.clicked.connect(self._toggle)
        head.addWidget(self._chevron)
        self._head.mousePressEvent = self._on_head_click  # type: ignore[method-assign]
        inner_lay.addWidget(self._head)

        self._body = QWidget()
        self._body_layout = QVBoxLayout(self._body)
        self._body_layout.setContentsMargins(0, 4, 0, 0)
        self._body_layout.setSpacing(3)
        self._buttons: list[NavModuleButton] = []
        for spec in specs:
            idx = panel_index(spec.app_id)
            btn = NavModuleButton(spec, idx, agent_id, self._body)
            self._body_layout.addWidget(btn)
            self._buttons.append(btn)
        inner_lay.addWidget(self._body)
        root.addWidget(inner, 1)

    def buttons(self) -> list[NavModuleButton]:
        return self._buttons

    def _toggle(self) -> None:
        self._expanded = not self._expanded
        self._body.setVisible(self._expanded)
        self._chevron.setText("▾" if self._expanded else "▸")

    def _on_head_click(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._toggle()
