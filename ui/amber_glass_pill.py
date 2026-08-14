"""Boutons verre ambre — pilule, icône carré, cercle."""
from __future__ import annotations

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, QRectF, Qt, pyqtProperty
from PyQt6.QtGui import QColor, QFont, QPainter, QPainterPath
from PyQt6.QtWidgets import QPushButton, QSizePolicy

from ui.amber_glass import paint_amber_glass, paint_amber_glass_text, rounded_rect_path, theme_accent


class _AmberGlassButtonBase(QPushButton):
    """Base commune — relief, hover, glow, pressed."""

    def __init__(
        self,
        text: str,
        accent: str | QColor | None = None,
        *,
        radius: float = 14.0,
        min_height: int = 28,
        relief: float = 1.25,
        parent=None,
    ):
        super().__init__(text, parent)
        self._accent = (
            QColor(accent) if isinstance(accent, str) else accent if isinstance(accent, QColor) else theme_accent()
        )
        self._radius = radius
        self._relief = relief
        self._hover = False
        self._pressed_vis = False
        self._glow = 1.0 if self.isChecked() else 0.0

        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setStyleSheet("background: transparent; border: none;")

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

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._pressed_vis = True
            self.update()
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event) -> None:
        self._pressed_vis = False
        self.update()
        super().mouseReleaseEvent(event)

    def _shape_and_bounds(self) -> tuple[QPainterPath, QRectF]:
        raise NotImplementedError

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        shape, rect = self._shape_and_bounds()
        paint_amber_glass(
            painter,
            shape,
            rect,
            self._accent,
            checked=self.isChecked(),
            hover=self._hover,
            glow=self._glow,
            pressed=self._pressed_vis,
            relief=self._relief,
        )
        if self.text():
            paint_amber_glass_text(
                painter,
                rect,
                self.text(),
                self._accent,
                checked=self.isChecked(),
                font=self.font(),
            )
        painter.end()


class AmberGlassPillButton(_AmberGlassButtonBase):
    """Onglet rectangulaire arrondi."""

    def __init__(
        self,
        text: str,
        accent: str | QColor | None = None,
        *,
        radius: float = 14.0,
        min_height: int = 28,
        relief: float = 1.25,
        parent=None,
    ):
        super().__init__(text, accent, radius=radius, min_height=min_height, relief=relief, parent=parent)
        self.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)
        self.setMinimumHeight(min_height)
        self.setStyleSheet(self.styleSheet() + " padding: 0 12px;")
        font = QFont(self.font())
        font.setPointSize(10)
        font.setWeight(QFont.Weight.DemiBold)
        self.setFont(font)

    def _shape_and_bounds(self) -> tuple[QPainterPath, QRectF]:
        rect = QRectF(self.rect()).adjusted(2, 2, -2, -2)
        return rounded_rect_path(rect, self._radius), rect


class AmberGlassIconButton(_AmberGlassButtonBase):
    """Bouton carré icône (header, outils)."""

    def __init__(
        self,
        icon: str,
        accent: str | QColor | None = None,
        *,
        size: int = 34,
        radius: float = 11.0,
        relief: float = 1.3,
        checkable: bool = True,
        parent=None,
    ):
        super().__init__(icon, accent, radius=radius, relief=relief, parent=parent)
        self.setCheckable(checkable)
        self.setFixedSize(size, size)
        font = QFont(self.font())
        font.setPointSize(14)
        self.setFont(font)

    def _shape_and_bounds(self) -> tuple[QPainterPath, QRectF]:
        rect = QRectF(self.rect()).adjusted(2, 2, -2, -2)
        return rounded_rect_path(rect, self._radius), rect


class AmberGlassCircleButton(_AmberGlassButtonBase):
    """Bouton rond (envoyer, actions)."""

    def __init__(
        self,
        text: str,
        accent: str | QColor | None = None,
        *,
        size: int = 42,
        relief: float = 1.35,
        parent=None,
    ):
        super().__init__(text, accent, radius=size / 2, relief=relief, parent=parent)
        self.setCheckable(False)
        self.setFixedSize(size, size)
        font = QFont(self.font())
        font.setPointSize(16)
        font.setWeight(QFont.Weight.Bold)
        self.setFont(font)

    def _shape_and_bounds(self) -> tuple[QPainterPath, QRectF]:
        rect = QRectF(self.rect()).adjusted(2, 2, -2, -2)
        path = QPainterPath()
        path.addEllipse(rect.center(), rect.width() / 2, rect.height() / 2)
        return path, rect
