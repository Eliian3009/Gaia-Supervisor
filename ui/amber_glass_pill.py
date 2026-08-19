"""Boutons verre ambre — pilule, icône, cercle (ombres contenues)."""
from __future__ import annotations

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, QRectF, Qt, pyqtProperty
from PyQt6.QtGui import QColor, QFont, QPainter, QPainterPath
from PyQt6.QtWidgets import QPushButton, QSizePolicy

from ui.amber_glass import paint_amber_glass, paint_amber_glass_text, rounded_rect_path, theme_accent
from ui.pill_metrics import TAB_MIN_HEIGHT, TAB_RADIUS, TAB_RELIEF, apply_tab_sizing, tab_font
from ui.ui_typography import chrome_font


class _AmberGlassButtonBase(QPushButton):
    def __init__(
        self,
        text: str,
        accent: str | QColor | None = None,
        *,
        radius: float = 12.0,
        min_height: int = 26,
        relief: float = TAB_RELIEF,
        parent=None,
    ):
        super().__init__(text, parent)
        # accent=None -> suit l'accent du thème courant (chrome homogène, recolore
        # à chaud lors d'un changement de thème).
        self._follow_theme = accent is None
        if isinstance(accent, str):
            self._accent = QColor(accent)
        elif isinstance(accent, QColor):
            self._accent = accent
        else:
            self._accent = theme_accent()
        self._radius = radius
        self._relief = relief
        self._hover = False
        self._pressed_vis = False
        self._glow = 1.0 if self.isChecked() else 0.0

        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setStyleSheet("background: transparent; border: none; margin: 0; padding: 0;")

        self._glow_anim = QPropertyAnimation(self, b"glow", self)
        self._glow_anim.setDuration(180)
        self._glow_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.toggled.connect(self._on_toggled)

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
        clip = QRectF(self.rect())
        shape, rect = self._shape_and_bounds()
        acc = theme_accent() if self._follow_theme else self._accent
        paint_amber_glass(
            painter,
            shape,
            rect,
            acc,
            checked=self.isChecked(),
            hover=self._hover,
            glow=self._glow,
            pressed=self._pressed_vis,
            relief=self._relief,
            clip_rect=clip,
        )
        if self.text():
            paint_amber_glass_text(
                painter,
                rect,
                self.text(),
                acc,
                checked=self.isChecked(),
                font=self.font(),
            )
        painter.end()


class AmberGlassPillButton(_AmberGlassButtonBase):
    def __init__(
        self,
        text: str,
        accent: str | QColor | None = None,
        *,
        radius: float = TAB_RADIUS,
        min_height: int = TAB_MIN_HEIGHT,
        relief: float = TAB_RELIEF,
        parent=None,
    ):
        super().__init__(text, accent, radius=radius, min_height=min_height, relief=relief, parent=parent)
        self.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)
        self.setFont(tab_font())
        apply_tab_sizing(self, min_height=min_height)

    def _shape_and_bounds(self) -> tuple[QPainterPath, QRectF]:
        m = 1.0
        rect = QRectF(self.rect()).adjusted(m, m, -m, -m)
        return rounded_rect_path(rect, self._radius), rect


class AmberGlassIconButton(_AmberGlassButtonBase):
    def __init__(
        self,
        icon: str,
        accent: str | QColor | None = None,
        *,
        size: int = 34,
        radius: float = 10.0,
        relief: float = 1.22,
        checkable: bool = True,
        parent=None,
    ):
        super().__init__(icon, accent, radius=radius, relief=relief, parent=parent)
        self.setCheckable(checkable)
        self.setFixedSize(size, size)
        self.setFont(chrome_font(12))

    def _shape_and_bounds(self) -> tuple[QPainterPath, QRectF]:
        m = 1.0
        rect = QRectF(self.rect()).adjusted(m, m, -m, -m)
        return rounded_rect_path(rect, self._radius), rect


class AmberGlassCircleButton(_AmberGlassButtonBase):
    def __init__(
        self,
        text: str,
        accent: str | QColor | None = None,
        *,
        size: int = 38,
        relief: float = 1.28,
        parent=None,
    ):
        super().__init__(text, accent, radius=size / 2, relief=relief, parent=parent)
        self.setCheckable(False)
        self.setFixedSize(size, size)
        self.setFont(chrome_font(14, weight=QFont.Weight.Bold))

    def _shape_and_bounds(self) -> tuple[QPainterPath, QRectF]:
        m = 1.0
        rect = QRectF(self.rect()).adjusted(m, m, -m, -m)
        path = QPainterPath()
        path.addEllipse(rect.center(), rect.width() / 2, rect.height() / 2)
        return path, rect


def make_send_button(*, size: int = 40, relief: float = 1.35) -> AmberGlassCircleButton:
    """Bouton Envoyer unifié — cercle ambre avec flèche."""
    btn = AmberGlassCircleButton("→", size=size, relief=relief)
    btn.setCheckable(False)
    btn.setObjectName("send_btn")
    btn.setToolTip("Envoyer")
    return btn
