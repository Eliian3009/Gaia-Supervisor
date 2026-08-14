"""Bouton pilule / onglet rectangulaire en verre ambre."""
from __future__ import annotations

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, QRectF, Qt, pyqtProperty
from PyQt6.QtGui import QColor, QFont, QPainter
from PyQt6.QtWidgets import QPushButton, QSizePolicy

from ui.amber_glass import paint_amber_glass, paint_amber_glass_text, rounded_rect_path


class AmberGlassPillButton(QPushButton):
    """Onglet rectangulaire arrondi — verre ambre avec reflets."""

    def __init__(
        self,
        text: str,
        accent: str | QColor,
        *,
        radius: float = 14.0,
        min_height: int = 28,
        parent=None,
    ):
        super().__init__(text, parent)
        self._accent = QColor(accent) if isinstance(accent, str) else QColor(accent)
        self._radius = radius
        self._hover = False
        self._glow = 1.0 if self.isChecked() else 0.0

        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)
        self.setMinimumHeight(min_height)
        self.setStyleSheet("background: transparent; border: none; padding: 0 12px;")

        font = QFont(self.font())
        font.setPointSize(10)
        font.setWeight(QFont.Weight.DemiBold)
        self.setFont(font)

        self._glow_anim = QPropertyAnimation(self, b"glow", self)
        self._glow_anim.setDuration(220)
        self._glow_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.toggled.connect(self._on_toggled)

    def set_accent(self, color: str | QColor) -> None:
        self._accent = QColor(color) if isinstance(color, str) else QColor(color)
        self.update()

    @pyqtProperty(float)
    def glow(self) -> float:
        return self._glow

    @glow.setter
    def glow(self, value: float) -> None:
        self._glow = max(0.0, min(1.0, value))
        self.update()

    def _on_toggled(self, checked: bool) -> None:
        self._glow_anim.stop()
        self._glow_anim.setEndValue(1.0 if checked else 0.0)
        self._glow_anim.start()

    def enterEvent(self, event) -> None:
        self._hover = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._hover = False
        self.update()
        super().leaveEvent(event)

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

        rect = QRectF(self.rect()).adjusted(1.5, 1.5, -1.5, -1.5)
        shape = rounded_rect_path(rect, self._radius)

        paint_amber_glass(
            painter,
            shape,
            rect,
            self._accent,
            checked=self.isChecked(),
            hover=self._hover,
            glow=self._glow,
        )
        paint_amber_glass_text(
            painter,
            rect,
            self.text(),
            self._accent,
            checked=self.isChecked(),
            font=self.font(),
        )
        painter.end()
