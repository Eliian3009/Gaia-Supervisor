"""Bouton animé pour un concept d'interface (icône SVG + verre ambre)."""
from __future__ import annotations

from PyQt6.QtCore import QEasingCurve, QPointF, QPropertyAnimation, Qt, pyqtProperty
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)
from PyQt6.QtWidgets import QPushButton

from core.ui_skin import SkinVariant
from ui.skin_icons import render_skin_pixmap

# Ambre de base — capsule transparente type résine
_AMBER_CORE = QColor(218, 152, 72)
_AMBER_LIGHT = QColor(255, 228, 178)
_AMBER_DEEP = QColor(92, 52, 18)


def _blend(c1: QColor, c2: QColor, t: float) -> QColor:
    t = max(0.0, min(1.0, t))
    return QColor(
        int(c1.red() + (c2.red() - c1.red()) * t),
        int(c1.green() + (c2.green() - c1.green()) * t),
        int(c1.blue() + (c2.blue() - c1.blue()) * t),
        int(c1.alpha() + (c2.alpha() - c1.alpha()) * t),
    )


class SkinConceptButton(QPushButton):
    """Bouton rond verre ambre : reflet, transparence, icône encapsulée."""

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
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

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

    def _draw_glass_dome(
        self,
        painter: QPainter,
        center: QPointF,
        radius: float,
        accent: QColor,
        *,
        checked: bool,
        hover: bool,
        glow: float,
    ) -> QPainterPath:
        path = QPainterPath()
        path.addEllipse(center, radius, radius)

        glow_strength = glow + (0.3 if hover and not checked else 0.0)
        if glow_strength > 0.01:
            halo = _blend(accent, _AMBER_LIGHT, 0.35)
            halo.setAlphaF(0.12 + 0.28 * glow_strength)
            painter.setBrush(halo)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(center, radius + 5 + 3 * glow_strength, radius + 5 + 3 * glow_strength)

        # Corps verre ambre + teinte accent du mode
        accent_tint = _blend(_AMBER_CORE, accent, 0.42 if checked else 0.28)
        radial = QRadialGradient(center.x() - radius * 0.18, center.y() - radius * 0.22, radius * 1.35)
        if checked:
            radial.setColorAt(0.0, _blend(_AMBER_LIGHT, accent.lighter(125), 0.55))
            radial.setColorAt(0.38, _blend(accent_tint, accent, 0.35))
            radial.setColorAt(0.72, _blend(_AMBER_CORE, accent.darker(115), 0.5))
            radial.setColorAt(1.0, _blend(_AMBER_DEEP, accent.darker(130), 0.65))
        else:
            top = _blend(_AMBER_LIGHT, accent.lighter(140), 0.25)
            top.setAlpha(118 if hover else 95)
            mid = _blend(_AMBER_CORE, accent, 0.22)
            mid.setAlpha(72 if hover else 58)
            edge = _blend(_AMBER_DEEP, accent.darker(120), 0.35)
            edge.setAlpha(110)
            radial.setColorAt(0.0, top)
            radial.setColorAt(0.42, mid)
            radial.setColorAt(0.78, edge)
            radial.setColorAt(1.0, QColor(edge.red(), edge.green(), edge.blue(), 140))

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(radial))
        painter.drawPath(path)

        # Reflet spéculaire haut (effet ambre polie)
        spec = QPainterPath()
        spec.addEllipse(
            QPointF(center.x() - radius * 0.08, center.y() - radius * 0.38),
            radius * 0.62,
            radius * 0.30,
        )
        spec = spec.intersected(path)
        shine = QLinearGradient(
            QPointF(center.x(), center.y() - radius * 0.75),
            QPointF(center.x(), center.y() - radius * 0.05),
        )
        shine.setColorAt(0.0, QColor(255, 252, 240, 175 if checked else 145))
        shine.setColorAt(0.55, QColor(255, 230, 180, 55))
        shine.setColorAt(1.0, QColor(255, 220, 160, 0))
        painter.setBrush(QBrush(shine))
        painter.drawPath(spec)

        # Reflet bas interne (profondeur résine)
        floor = QPainterPath()
        floor.addEllipse(
            QPointF(center.x(), center.y() + radius * 0.42),
            radius * 0.48,
            radius * 0.18,
        )
        floor = floor.intersected(path)
        floor_grad = QLinearGradient(
            QPointF(center.x(), center.y() + radius * 0.2),
            QPointF(center.x(), center.y() + radius * 0.62),
        )
        floor_grad.setColorAt(0.0, QColor(255, 200, 120, 0))
        floor_grad.setColorAt(1.0, QColor(120, 60, 15, 90 if checked else 65))
        painter.setBrush(QBrush(floor_grad))
        painter.drawPath(floor)

        # Bord verre — liseré clair + contour accent
        rim = QPen(QColor(255, 245, 220, 130), 1.2)
        painter.setPen(rim)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(path)

        border_col = accent if checked else _blend(accent, _AMBER_CORE, 0.4)
        border_col.setAlpha(220 if checked else 150)
        painter.setPen(QPen(border_col, 1.8))
        painter.drawPath(path)

        return path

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

        self._draw_glass_dome(
            painter,
            center,
            radius,
            accent,
            checked=self.isChecked(),
            hover=self._hover,
            glow=self._glow,
        )

        # Icône « dans » la capsule ambre
        icon_size = 26
        pm = render_skin_pixmap(
            self._variant.slug,
            self._variant.accent,
            icon_size,
            filled=self.isChecked(),
            on_accent=on_accent.name(),
        )
        x = int(center.x() - icon_size / 2)
        y = int(center.y() - icon_size / 2 + 1)
        painter.drawPixmap(x, y, pm)

        # Petit point de lumière sur l'icône
        glint = QPainterPath()
        glint.addEllipse(QPointF(center.x() - 6, center.y() - 8), 3.2, 2.0)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(255, 255, 255, 70 if self.isChecked() else 45))
        painter.drawPath(glint)

        painter.end()
