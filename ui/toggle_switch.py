"""ui/toggle_switch.py — Interrupteur on/off compact."""
from __future__ import annotations

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, QRectF, Qt, pyqtProperty, pyqtSignal
from PyQt6.QtGui import QPainter, QPainterPath
from PyQt6.QtWidgets import QFrame, QWidget

from ui.amber_glass import paint_amber_glass, rounded_rect_path, theme_accent


class ToggleSwitch(QFrame):
    """Interrupteur on/off compact (Autopilot, options)."""

    toggled = pyqtSignal(bool)

    def __init__(self, checked: bool = False, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("toggle_switch")
        self.setFixedSize(46, 26)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._checked = checked
        self._slide = 1.0 if checked else 0.0
        self._blocking = False
        self._anim: QPropertyAnimation | None = None
        self.setToolTip("Activer / désactiver")

    def get_slidePos(self) -> float:
        return self._slide

    def set_slidePos(self, value: float) -> None:
        self._slide = max(0.0, min(1.0, float(value)))
        self.update()

    slidePos = pyqtProperty(float, get_slidePos, set_slidePos)

    def isChecked(self) -> bool:
        return self._checked

    def setChecked(self, checked: bool, *, emit: bool = True) -> None:
        checked = bool(checked)
        if checked == self._checked and not emit:
            return
        self._checked = checked
        target = 1.0 if checked else 0.0
        if self._anim is not None:
            self._anim.stop()
        self._anim = QPropertyAnimation(self, b"slidePos")
        self._anim.setDuration(160)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.setStartValue(self._slide)
        self._anim.setEndValue(target)
        self._anim.start()
        if emit and not self._blocking:
            self.toggled.emit(self._checked)

    def block_sync(self, checked: bool) -> None:
        self._blocking = True
        try:
            self.setChecked(checked, emit=False)
        finally:
            self._blocking = False

    def paintEvent(self, event) -> None:
        del event
        accent = theme_accent()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        clip = QRectF(self.rect())
        w, h = self.width(), self.height()
        track = QRectF(2, 3, w - 4, h - 6)
        paint_amber_glass(
            p,
            rounded_rect_path(track, track.height() / 2),
            track,
            accent,
            checked=self._checked,
            glow=0.55 if self._checked else 0.0,
            relief=1.15,
            clip_rect=clip,
        )
        knob = 18.0
        x = 4 + (w - knob - 8) * self._slide
        knob_rect = QRectF(x, 4, knob, knob)
        path = QPainterPath()
        path.addEllipse(knob_rect)
        paint_amber_glass(
            p,
            path,
            knob_rect,
            accent,
            checked=self._checked,
            glow=0.65 if self._checked else 0.2,
            relief=1.28,
            clip_rect=clip,
        )
        p.end()

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.setChecked(not self._checked)
            event.accept()
        else:
            super().mousePressEvent(event)
