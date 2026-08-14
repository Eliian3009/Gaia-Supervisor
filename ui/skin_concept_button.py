"""Bouton animé pour un concept d'interface (icône SVG + glow)."""
from __future__ import annotations

from PyQt6.QtCore import QEasingCurve, QPointF, QPropertyAnimation, Qt, pyqtProperty
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import QPushButton

from core.ui_skin import SkinVariant
from ui.skin_icons import render_skin_pixmap


class SkinConceptButton(QPushButton):
    """Bouton rond avec icône vectorielle, hover scale et halo sélection."""

    def __init__(self, variant: SkinVariant, parent=None):
        super().__init__(parent)
        self._variant = variant
        self._scale = 1.0
        self._glow = 0.0
        self._hover = False

        self.setCheckable(True)
        self.setFixedSize(56, 56)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setObjectName(f"skin_btn_{variant.slug}")
        self.setToolTip(f"{variant.title}\n{variant.tagline}")
        self.setText("")
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self._scale_anim = QPropertyAnimation(self, b"scale", self)
        self._scale_anim.setDuration(200)
        self._scale_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        self._glow_anim = QPropertyAnimation(self, b"glow", self)
        self._glow_anim.setDuration(260)
        self._glow_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        self.toggled.connect(self._on_toggled)

    @property
    def variant(self) -> SkinVariant:
        return self._variant

    @pyqtProperty(float)
    def scale(self) -> float:
        return self._scale

    @scale.setter
    def scale(self, value: float) -> None:
        self._scale = max(0.85, min(1.15, value))
        self.update()

    @pyqtProperty(float)
    def glow(self) -> float:
        return self._glow

    @glow.setter
    def glow(self, value: float) -> None:
        self._glow = max(0.0, min(1.0, value))
        self.update()

    def enterEvent(self, event) -> None:
        self._hover = True
        self._scale_anim.stop()
        self._scale_anim.setEndValue(1.08)
        self._scale_anim.start()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._hover = False
        self._scale_anim.stop()
        self._scale_anim.setEndValue(1.0)
        self._scale_anim.start()
        super().leaveEvent(event)

    def _on_toggled(self, checked: bool) -> None:
        self._glow_anim.stop()
        self._glow_anim.setEndValue(1.0 if checked else 0.0)
        self._glow_anim.start()
        if checked:
            self._scale_anim.stop()
            self._scale_anim.setEndValue(1.04)
            self._scale_anim.start()

    def paintEvent(self, _event) -> None:
        accent = QColor(self._variant.accent)
        on_accent = QColor("#1a1614")
        size = min(self.width(), self.height())
        center = QPointF(self.width() / 2, self.height() / 2)
        radius = (size / 2) - 6

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.translate(center)
        painter.scale(self._scale, self._scale)
        painter.translate(-center)

        # Halo sélection / hover
        glow_strength = self._glow + (0.25 if self._hover and not self.isChecked() else 0.0)
        if glow_strength > 0.01:
            glow = QColor(accent)
            glow.setAlphaF(0.15 + 0.35 * glow_strength)
            painter.setBrush(glow)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(center, radius + 6 + 4 * glow_strength, radius + 6 + 4 * glow_strength)

        # Corps du bouton
        path = QPainterPath()
        path.addEllipse(center, radius, radius)
        if self.isChecked():
            painter.fillPath(path, accent)
            pen = QPen(accent.lighter(120), 2)
        else:
            fill = QColor(accent)
            fill.setAlphaF(0.08 if not self._hover else 0.14)
            painter.fillPath(path, fill)
            pen = QPen(accent, 2)
        painter.setPen(pen)
        painter.drawPath(path)

        # Icône SVG
        icon_size = 26
        pm = render_skin_pixmap(
            self._variant.slug,
            self._variant.accent,
            icon_size,
            filled=self.isChecked(),
            on_accent=on_accent.name(),
        )
        x = int(center.x() - icon_size / 2)
        y = int(center.y() - icon_size / 2)
        painter.drawPixmap(x, y, pm)
        painter.end()
