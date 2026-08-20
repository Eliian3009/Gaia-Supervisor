"""Bouton animé pour un concept d'interface (icône SVG + verre ambre)."""
from __future__ import annotations

from PyQt6.QtCore import QEasingCurve, QPointF, QPropertyAnimation, QRectF, Qt, pyqtProperty
from PyQt6.QtGui import QColor, QPainter, QPainterPath
from PyQt6.QtWidgets import QPushButton

from core.ui_skin import SkinVariant
from ui.amber_glass import paint_amber_glass
from ui.pill_metrics import SKIN_BTN_RELIEF, SKIN_BTN_SIZE
from ui.skin_icons import render_skin_pixmap


class SkinConceptButton(QPushButton):
    """Bouton rond verre ambre : reflet réaliste, icône encapsulée."""

    def __init__(self, variant: SkinVariant, parent=None):
        super().__init__(parent)
        self._variant = variant
        self._scale = 1.0
        self._glow = 0.0
        self._hover = False
        from ui.amber_glass import theme_accent
        self._accent = theme_accent()

        self.setCheckable(True)
        self.setFixedSize(SKIN_BTN_SIZE, SKIN_BTN_SIZE)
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
        self._scale_anim.setEndValue(1.04)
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
        from ui.amber_glass import theme_accent
        accent = theme_accent()
        self._accent = accent
        try:
            from ui.themes import get_t
            on_accent_str = get_t().get("on_accent", "#190d07")
        except Exception:
            on_accent_str = "#190d07"
        on_accent = QColor(on_accent_str)
        size = min(self.width(), self.height())
        center = QPointF(self.width() / 2, self.height() / 2)
        radius = (size / 2) - 4
        bounds = QRectF(center.x() - radius, center.y() - radius, radius * 2, radius * 2)
        clip = QRectF(self.rect())

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.translate(center)
        painter.scale(self._scale, self._scale)
        painter.translate(-center)

        shape = QPainterPath()
        shape.addEllipse(center, radius, radius)

        paint_amber_glass(
            painter,
            shape,
            bounds,
            accent,
            checked=self.isChecked(),
            hover=self._hover,
            glow=self._glow,
            pressed=False,
            relief=SKIN_BTN_RELIEF,
            clip_rect=clip,
        )

        icon_size = 24
        pm = render_skin_pixmap(
            self._variant.slug,
            accent.name(),
            icon_size,
            filled=self.isChecked(),
            on_accent=on_accent.name(),
        )
        x = int(center.x() - icon_size / 2)
        y = int(center.y() - icon_size / 2 + 1)
        painter.drawPixmap(x, y, pm)

        glint = QPainterPath()
        glint.addEllipse(QPointF(center.x() - 6, center.y() - 8), 3.2, 2.0)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(255, 255, 255, 80 if self.isChecked() else 50))
        painter.drawPath(glint)

        painter.end()

