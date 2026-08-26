"""ui/compose_canvas.py — Infinite canvas workspace Ga-ia (mode Compose).

Espace de travail infini : cartes agents/tâches/notes flottantes et
déplaçables, zoom molette, pan au bouton du milieu, création par toolbar
ou double-clic, suppression via Suppr. Palette ambre/glass conservée.

Remplace l'ancien prototype statique (nodes HERMES codés en dur) par un
workspace interactif aligné sur les "agent workspaces" émergents 2025+
(opencove, sim, ...).
"""
from __future__ import annotations

from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QBrush, QColor, QPainter, QPen
from PyQt6.QtWidgets import (
    QGraphicsItem, QGraphicsLineItem, QGraphicsRectItem,
    QGraphicsScene, QGraphicsTextItem, QGraphicsView,
    QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget,
)

# Types de cartes du workspace : (icône, fond, bordure)
_KIND_STYLE = {
    "agent": ("🤖", "#2a1c08", "#f09040"),
    "task": ("✅", "#1d2818", "#25d36e"),
    "note": ("📝", "#182330", "#5b9bff"),
}


class _Card(QGraphicsRectItem):
    """Carte flottante du canvas (agent / tâche / note)."""

    def __init__(self, kind: str, title: str):
        icon, fill, border = _KIND_STYLE.get(kind, _KIND_STYLE["note"])
        super().__init__(QRectF(0, 0, 150, 54))
        self._kind = kind
        self._title = title
        self.setBrush(QBrush(QColor(fill)))
        self.setPen(QPen(QColor(border), 1.5))
        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable
            | QGraphicsItem.GraphicsItemFlag.ItemIsSelectable
        )
        self._label = QGraphicsTextItem(f"{icon} {title}", self)
        self._label.setDefaultTextColor(QColor("#f4e9d8"))
        self._label.setPos(8, 16)

    @property
    def kind(self) -> str:
        return self._kind

    @property
    def title(self) -> str:
        return self._title


class ComposeCanvas(QGraphicsView):
    """Infinite canvas : pan/zoom, cartes draggables, création/suppression."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("compose_canvas")
        self.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.setBackgroundBrush(QBrush(QColor("#14100b")))
        # Scène volontairement très grande ≈ espace de travail infini
        scene = QGraphicsScene(self)
        scene.setSceneRect(-2000, -2000, 4000, 4000)
        self.setScene(scene)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._cards: list[_Card] = []
        self._links: list[tuple[QGraphicsLineItem, _Card, _Card]] = []
        self._pan_active = False
        self._seed()
        self._toolbar()

    # ------------------------------------------------------------------ contenu
    def _seed(self) -> None:
        seeds = [
            ("agent", "Ga-ia", -240, -160),
            ("agent", "Coder", -60, -160),
            ("agent", "Vision", 120, -160),
            ("task", "Scanner wifi", -240, -40),
            ("task", "Rapport quotidien", -60, -40),
            ("note", "Idée mesh", -240, 80),
        ]
        for kind, title, x, y in seeds:
            self.add_card(kind, title, x, y)

    def add_card(self, kind: str, title: str, x: float = 0.0, y: float = 0.0) -> _Card:
        card = _Card(kind, title)
        card.setPos(x, y)
        self.scene().addItem(card)
        self._cards.append(card)
        return card

    def delete_selected(self) -> int:
        n = 0
        for item in list(self.scene().selectedItems()):
            if isinstance(item, _Card):
                self._links = [t for t in self._links if item not in (t[1], t[2])]
                self.scene().removeItem(item)
                if item in self._cards:
                    self._cards.remove(item)
                n += 1
        return n

    def link_selected(self) -> None:
        """Lie les deux dernières cartes sélectionnées."""
        sel = [i for i in self.scene().selectedItems() if isinstance(i, _Card)]
        if len(sel) >= 2:
            a, b = sel[-2], sel[-1]
            line = QGraphicsLineItem(0, 0, 0, 0)
            line.setPen(QPen(QColor("#e8870c"), 1.4))
            self.scene().addItem(line)
            self._links.append((line, a, b))
            self._sync_line(line, a, b)

    def _sync_line(self, line: QGraphicsLineItem, a: _Card, b: _Card) -> None:
        c1 = a.pos() + a.rect().center()
        c2 = b.pos() + b.rect().center()
        line.setLine(c1.x(), c1.y(), c2.x(), c2.y())

    # ------------------------------------------------------------------ toolbar
    def _toolbar(self) -> None:
        holder = QWidget(self)
        lay = QHBoxLayout(holder)
        lay.setContentsMargins(6, 6, 6, 6)
        actions = (
            ("＋ Note", lambda: self.add_card("note", "Note")),
            ("＋ Tâche", lambda: self.add_card("task", "Tâche")),
            ("＋ Agent", lambda: self.add_card("agent", "Agent")),
            ("🔗 Lier", self.link_selected),
            ("🗑 Suppr", self.delete_selected),
        )
        for text, cb in actions:
            btn = QPushButton(text)
            btn.clicked.connect(cb)
            btn.setStyleSheet(
                "QPushButton{background:#241a10;color:#f4e9d8;border:1px solid #e8870c;"
                "border-radius:6px;padding:3px 10px;font-size:11px;}"
                "QPushButton:hover{background:#3a2814;}"
            )
            lay.addWidget(btn)
        lay.addStretch(1)

        hint = QLabel("Double-clic : note · Molette : zoom · Bouton milieu : pan", holder.parentWidget())
        hint.setStyleSheet(
            "color:#8a7a64;background:rgba(20,16,11,180);padding:2px 8px;"
            "border-radius:4px;font-size:11px;"
        )
        hint.adjustSize()
        hint.move(8, 44)
        hint.raise_()

    # ------------------------------------------------------------- interactions
    def wheelEvent(self, event) -> None:
        factor = 1.15 if event.angleDelta().y() > 0 else 1 / 1.15
        self.scale(factor, factor)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.MiddleButton:
            self._pan_active = True
            self._pan_last = event.position()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return
        if event.button() == Qt.MouseButton.LeftButton and not self.itemAt(event.position().toPoint()):
            # Pan au drag du fond gauche = navigation naturelle infinite-canvas
            self._pan_active = True
            self._pan_last = event.position()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:
        if getattr(self, "_pan_active", False):
            delta = event.position() - self._pan_last
            self._pan_last = event.position()
            self.horizontalScrollBar().setValue(
                int(self.horizontalScrollBar().value() - delta.x())
            )
            self.verticalScrollBar().setValue(
                int(self.verticalScrollBar().value() - delta.y())
            )
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event) -> None:
        if getattr(self, "_pan_active", False):
            self._pan_active = False
            self.setCursor(Qt.CursorShape.ArrowCursor)
            event.accept()
            return
        super().mouseReleaseEvent(event)
        for line, a, b in self._links:
            self._sync_line(line, a, b)

    def mouseDoubleClickEvent(self, event) -> None:
        pos_scene = self.mapToScene(event.position().toPoint())
        self.add_card("note", "Note", pos_scene.x(), pos_scene.y())

    def keyPressEvent(self, event) -> None:
        if event.key() == Qt.Key.Key_Delete:
            self.delete_selected()
            return
        super().keyPressEvent(event)
