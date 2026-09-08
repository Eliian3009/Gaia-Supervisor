"""ui/mode_switch.py — Interrupteur Simple ↔ Expert."""
from __future__ import annotations

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, QRect, QRectF, Qt, pyqtProperty, pyqtSignal
from PyQt6.QtGui import QFont, QPainter, QPainterPath
from PyQt6.QtWidgets import QFrame, QLabel, QWidget

from core.ui_mode import MODE_EXPERT, MODE_NOVICE
from ui.amber_glass import paint_amber_glass, rounded_rect_path, theme_accent
from ui.ui_typography import chrome_font
from ui.themes import get_t


class ModeSwitch(QFrame):
    """Interrupteur à deux positions — Simple ↔ Expert (curseur animé)."""

    mode_changed = pyqtSignal(str)

    def __init__(self, mode: str = MODE_NOVICE, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("mode_switch")
        self.setFixedSize(168, 36)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip("Basculer entre interface simple (chat) et mode expert (21 modules)")

        self._mode = mode if mode in (MODE_NOVICE, MODE_EXPERT) else MODE_NOVICE
        self._slide = 0.0 if self._mode == MODE_NOVICE else 1.0
        self._hover = False
        self._blocking = False
        self._anim: QPropertyAnimation | None = None

        self._pill = QFrame(self)
        self._pill.setObjectName("mode_switch_pill")
        self._pill.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._pill.hide()

        font = chrome_font(10, weight=QFont.Weight.DemiBold)

        self._lbl_simple = QLabel("🧊  Simple", self)
        self._lbl_simple.setFont(font)
        self._lbl_simple.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._lbl_simple.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        self._lbl_expert = QLabel("⚙  Expert", self)
        self._lbl_expert.setFont(font)
        self._lbl_expert.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._lbl_expert.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        self.apply_theme()
        self._sync_labels()
        self._position_pill(animate=False)

    def apply_theme(self) -> None:
        self._sync_labels()
        self.update()

    def get_slidePos(self) -> float:
        return self._slide

    def set_slidePos(self, value: float) -> None:
        self._slide = max(0.0, min(1.0, float(value)))
        self._position_pill(animate=False)

    slidePos = pyqtProperty(float, get_slidePos, set_slidePos)

    def mode(self) -> str:
        return self._mode

    def set_mode(self, mode: str, *, emit: bool = True) -> None:
        mode = MODE_EXPERT if mode == MODE_EXPERT else MODE_NOVICE
        if mode == self._mode:
            if not emit:
                self._sync_labels()
                self._position_pill(animate=False)
            return
        self._mode = mode
        target = 1.0 if mode == MODE_EXPERT else 0.0
        self._animate_to(target)
        self._sync_labels()
        if emit and not self._blocking:
            self.mode_changed.emit(self._mode)

    def sync_mode(self, mode: str) -> None:
        self._blocking = True
        try:
            self.set_mode(mode, emit=False)
        finally:
            self._blocking = False

    def _animate_to(self, target: float) -> None:
        if self._anim is not None:
            self._anim.stop()
        self._anim = QPropertyAnimation(self, b"slidePos")
        self._anim.setDuration(200)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.setStartValue(self._slide)
        self._anim.setEndValue(target)
        self._anim.start()

    def _inner_rect(self) -> tuple[int, int, int, int]:
        m = 3
        w = self.width()
        h = self.height()
        half = (w - m * 2) // 2
        return m, m, half, h - m * 2

    def _position_pill(self, *, animate: bool) -> None:
        m, _, half, pill_h = self._inner_rect()
        x = m + int((self.width() - m * 2 - half) * self._slide)
        self._pill.setGeometry(QRect(x, m, half, pill_h))
        self._layout_labels()
        self.update()

    def _layout_labels(self) -> None:
        m, _, half, pill_h = self._inner_rect()
        self._lbl_simple.setGeometry(QRect(m, m, half, pill_h))
        self._lbl_expert.setGeometry(QRect(m + half, m, half, pill_h))

    def _sync_labels(self) -> None:
        t = get_t()
        accent, muted = t["accent"], t["muted"]
        on = accent if self._mode == MODE_NOVICE else muted
        off = muted if self._mode == MODE_NOVICE else accent
        self._lbl_simple.setStyleSheet(f"color: {on}; background: transparent; font-weight: 600;")
        self._lbl_expert.setStyleSheet(f"color: {off}; background: transparent; font-weight: 600;")

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._position_pill(animate=False)

    def mousePressEvent(self, event) -> None:
        if event.button() != Qt.MouseButton.LeftButton:
            return super().mousePressEvent(event)
        mid = self.width() / 2
        if event.position().x() < mid:
            self.set_mode(MODE_NOVICE)
        else:
            self.set_mode(MODE_EXPERT)
        event.accept()

    def paintEvent(self, event) -> None:
        del event
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        accent = theme_accent()
        clip = QRectF(self.rect())
        track = QRectF(self.rect()).adjusted(2, 2, -2, -2)
        paint_amber_glass(
            p,
            rounded_rect_path(track, 15),
            track,
            accent,
            checked=False,
            hover=bool(self._hover),
            relief=1.12,
            clip_rect=clip,
        )
        m, _, half, pill_h = self._inner_rect()
        x = m + int((self.width() - m * 2 - half) * self._slide)
        pill_rect = QRectF(x, m, half, pill_h)
        paint_amber_glass(
            p,
            rounded_rect_path(pill_rect, 12),
            pill_rect,
            accent,
            checked=True,
            glow=1.0,
            relief=1.32,
            clip_rect=clip,
        )
        p.end()

    def enterEvent(self, event) -> None:
        self._hover = True
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._hover = False
        self.update()
        super().leaveEvent(event)
