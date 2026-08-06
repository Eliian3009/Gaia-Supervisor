"""Contrôles UI Gaia-Opal — switch mode, toggles, styles partagés."""
from __future__ import annotations

from PyQt6.QtCore import QEasingCurve, QPoint, QPropertyAnimation, QRect, Qt, pyqtProperty, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import QFrame, QLabel, QWidget

from core.ui_mode import MODE_EXPERT, MODE_NOVICE

# Tokens Gaia Crystal (mode simple)
C_BG = "#0a0e12"
C_PANEL = "#141a20"
C_PANEL2 = "#1c2430"
C_LINE = "#2a3548"
C_ACCENT = "#5eead4"
C_ACCENT_DIM = "#0d9488"
C_MUTED = "#8896a8"
C_INK = "#e2e8f0"


def novice_interactive_qss() -> str:
    """Styles boutons mode simple — chips, vibes, envoi, input."""
    return f"""
        QWidget#novice_chat_col {{ background: {C_BG}; }}
        QFrame#novice_header {{
            background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #161d26, stop:1 {C_PANEL});
            border-bottom: 1px solid {C_LINE};
        }}
        QFrame#novice_input {{
            background: {C_PANEL};
            border-top: 1px solid {C_LINE};
        }}
        QLineEdit {{
            background: {C_PANEL2};
            color: {C_INK};
            border: 1px solid {C_LINE};
            border-radius: 20px;
            padding: 8px 16px;
            font-size: 13px;
            selection-background-color: {C_ACCENT_DIM};
        }}
        QLineEdit:focus {{
            border-color: {C_ACCENT};
            background: #1a222c;
        }}
        QPushButton#send_btn {{
            background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                stop:0 {C_ACCENT_DIM}, stop:1 #14b8a6);
            color: #042f2e;
            border: none;
            border-radius: 18px;
            padding: 8px 18px;
            font-size: 13px;
            font-weight: 700;
        }}
        QPushButton#send_btn:hover {{
            background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                stop:0 #14b8a6, stop:1 {C_ACCENT});
        }}
        QPushButton#send_btn:pressed {{ padding-top: 9px; padding-bottom: 7px; }}
        QPushButton#send_btn:disabled {{
            background: {C_PANEL2};
            color: {C_MUTED};
        }}
        QPushButton#chip {{
            background: {C_PANEL2};
            color: {C_MUTED};
            border: 1px solid {C_LINE};
            border-radius: 18px;
            padding: 6px 14px;
            font-size: 11px;
        }}
        QPushButton#chip:hover {{
            border-color: {C_ACCENT};
            color: {C_ACCENT};
            background: rgba(94, 234, 212, 0.08);
        }}
        QPushButton#chip:pressed {{
            background: rgba(94, 234, 212, 0.15);
            color: {C_INK};
        }}
        QPushButton#vibe {{
            background: {C_PANEL};
            color: {C_MUTED};
            border: 1px solid {C_LINE};
            border-radius: 16px;
            padding: 4px 10px;
            font-size: 10px;
        }}
        QPushButton#vibe:hover {{
            border-color: {C_ACCENT};
            color: {C_ACCENT};
            background: rgba(94, 234, 212, 0.06);
        }}
        QPushButton#vibe:checked {{
            background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 rgba(15,41,34,0.95), stop:1 rgba(13,148,136,0.25));
            color: {C_ACCENT};
            border-color: {C_ACCENT_DIM};
            font-weight: 600;
        }}
        QPushButton#quick_mod {{
            background: transparent;
            color: {C_MUTED};
            border: 1px solid transparent;
            border-radius: 14px;
            padding: 3px 10px;
            font-size: 10px;
        }}
        QPushButton#quick_mod:hover {{
            border-color: {C_LINE};
            color: {C_ACCENT};
            background: rgba(94, 234, 212, 0.05);
        }}
        QPushButton#quick_mod:pressed {{
            background: rgba(94, 234, 212, 0.12);
            border-color: {C_ACCENT_DIM};
        }}
        QFrame#media_bar {{ background: {C_PANEL}; border-left: 1px solid {C_LINE}; }}
    """


class ModeSwitch(QFrame):
    """Interrupteur à deux positions — Simple ↔ Expert (curseur animé)."""

    mode_changed = pyqtSignal(str)

    def __init__(self, mode: str = MODE_NOVICE, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("mode_switch")
        self.setFixedSize(212, 38)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip("Basculer entre interface simple (chat) et mode expert (21 modules)")

        self._mode = mode if mode in (MODE_NOVICE, MODE_EXPERT) else MODE_NOVICE
        self._slide = 0.0 if self._mode == MODE_NOVICE else 1.0
        self._hover: str | None = None
        self._blocking = False
        self._anim: QPropertyAnimation | None = None

        self._pill = QFrame(self)
        self._pill.setObjectName("mode_switch_pill")

        font = QFont("Segoe UI", 10)
        font.setWeight(QFont.Weight.DemiBold)

        self._lbl_simple = QLabel("🧊  Simple", self)
        self._lbl_simple.setFont(font)
        self._lbl_simple.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._lbl_simple.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        self._lbl_expert = QLabel("⚙  Expert", self)
        self._lbl_expert.setFont(font)
        self._lbl_expert.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._lbl_expert.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        self.setStyleSheet(f"""
            QFrame#mode_switch {{
                background: {C_PANEL2};
                border: 1px solid {C_LINE};
                border-radius: 19px;
            }}
            QFrame#mode_switch_pill {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 {C_ACCENT_DIM}, stop:1 #14b8a6);
                border-radius: 15px;
                border: 1px solid rgba(94, 234, 212, 0.35);
            }}
        """)
        self._sync_labels()
        self._position_pill(animate=False)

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
        """Met à jour l'affichage sans émettre de signal."""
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

    def _layout_labels(self) -> None:
        m, _, half, pill_h = self._inner_rect()
        self._lbl_simple.setGeometry(QRect(m, m, half, pill_h))
        self._lbl_expert.setGeometry(QRect(m + half, m, half, pill_h))

    def _sync_labels(self) -> None:
        on = C_ACCENT if self._mode == MODE_NOVICE else C_MUTED
        off = C_MUTED if self._mode == MODE_NOVICE else C_ACCENT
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

    def enterEvent(self, event) -> None:
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        super().enterEvent(event)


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
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        track_h = h - 4
        track_y = 2
        on_color = QColor(C_ACCENT_DIM)
        off_color = QColor(C_PANEL2)
        t = self._slide
        r = int(off_color.red() + (on_color.red() - off_color.red()) * t)
        g = int(off_color.green() + (on_color.green() - off_color.green()) * t)
        b = int(off_color.blue() + (on_color.blue() - off_color.blue()) * t)
        p.setBrush(QColor(r, g, b))
        p.setPen(QPen(QColor(C_LINE)))
        p.drawRoundedRect(2, track_y, w - 4, track_h, track_h // 2, track_h // 2)
        knob = 20
        x = 3 + int((w - knob - 6) * self._slide)
        p.setBrush(QColor(C_INK if self._slide < 0.5 else C_ACCENT))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QRect(x, 3, knob, knob))
        p.end()

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.setChecked(not self._checked)
            event.accept()
        else:
            super().mousePressEvent(event)
