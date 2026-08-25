"""Canvas d'atelier visuel Ga-ia (Compose) — refonte UI, phase 2.

QGraphicsScene avec nodes draggables representant les modules HERMES
(file / LLM / out). Glisser-deposer + liens. Palette amber/glass conservee.
"""
from __future__ import annotations

from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QBrush, QColor, QPainter, QPen
from PyQt6.QtWidgets import (
    QGraphicsItem, QGraphicsLineItem, QGraphicsRectItem,
    QGraphicsScene, QGraphicsTextItem, QGraphicsView, QVBoxLayout, QWidget,
)


_NODES = [
    ("file_list", "📁 Fichiers", "#3d2818"),
    ("terminal_run", "⚙ Terminal", "#2a1808"),
    ("write_file", "✍ Écrire", "#283018"),
    ("web_fetch", "🌐 Web", "#18283d"),
    ("delegate_task", "🧩 Déléguer", "#28183d"),
    ("chat", "💬 Chat", "#1d1828"),
]


class _Node(QGraphicsRectItem):
    def __init__(self, app_id: str, label: str, color: str):
        super().__init__(QRectF(0, 0, 130, 46))
        self._app_id = app_id
        self.setBrush(QBrush(QColor(color)))
        self.setPen(QPen(QColor("#e8870c"), 1.5))
        self.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
                       QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self._text = QGraphicsTextItem(label, self)
        self._text.setDefaultTextColor(QColor("#f4e9d8"))
        self._text.setPos(10, 14)

    @property
    def app_id(self) -> str:
        return self._app_id


class ComposeCanvas(QGraphicsView):
    """Canvas glisser-déposer des modules HERMES."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("compose_canvas")
        self.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.setBackgroundBrush(QBrush(QColor("#1a120a")))
        scene = QGraphicsScene(self)
        scene.setSceneRect(0, 0, 1200, 800)
        self.setScene(scene)
        self._nodes: list[_Node] = []
        self._links: list[tuple[QGraphicsLineItem, _Node, _Node]] = []
        for i, (app_id, label, color) in enumerate(_NODES):
            node = _Node(app_id, label, color)
            node.setPos(40 + (i % 3) * 170, 40 + (i // 3) * 90)
            scene.addItem(node)
            self._nodes.append(node)
        self._wire()

    def _wire(self) -> None:
        """Lie les nodes dans l'ordre logique (file -> terminal -> write -> out)."""
        by_id = {n.app_id: n for n in self._nodes}
        links = [("file_list", "terminal_run"), ("terminal_run", "write_file"),
                 ("web_fetch", "chat"), ("delegate_task", "chat")]
        for a, b in links:
            na, nb = by_id.get(a), by_id.get(b)
            if na and nb:
                line = QGraphicsLineItem(0, 0, 0, 0)
                line.setPen(QPen(QColor("#e8870c"), 1.2))
                self.scene().addItem(line)
                self._links.append((line, na, nb))
                self._sync_line(line, na, nb)

    def _sync_line(self, line, na, nb) -> None:
        c1 = na.pos() + na.rect().center()
        c2 = nb.pos() + nb.rect().center()
        line.setLine(c1.x(), c1.y(), c2.x(), c2.y())

    def mouseReleaseEvent(self, event) -> None:
        super().mouseReleaseEvent(event)
        for line, na, nb in self._links:
            self._sync_line(line, na, nb)
