"""Contrôles UI Gaia-Opal — switch mode, toggles, styles partagés."""
from __future__ import annotations

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, QRect, QRectF, Qt, pyqtProperty, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import QFrame, QLabel, QWidget

from core.ui_mode import MODE_EXPERT, MODE_NOVICE

from ui.amber_glass import paint_amber_glass, rounded_rect_path, theme_accent
from ui.ui_typography import chrome_font
from ui.themes import get_t


def _tokens() -> dict:
    return get_t()


def novice_interactive_qss() -> str:
    """Styles boutons mode simple — alignés sur la pile de surfaces Wasteland."""
    t = _tokens()
    bg, panel, panel2 = t["bg"], t["panel"], t["panel2"]
    line, accent, accent2 = t["line"], t["accent"], t["accent2"]
    ink, muted, on_accent = t["ink"], t["muted"], t.get("on_accent", "#1a0c06")
    sel = t.get("sel", panel2)
    wasteland = bool(t.get("wasteland") or t.get("leather"))

    if wasteland:
        from ui.card_styles import glass_layer

        bar_bg = glass_layer("bar")
        input_bg = glass_layer("input")
        chip_bg = glass_layer("card")
        media_bg = glass_layer("shell")
        col_bg = "background: transparent;"
        line_soft = f"rgba({int(line[1:3],16)},{int(line[3:5],16)},{int(line[5:7],16)},0.85)"
    else:
        bar_bg = panel
        input_bg = panel2
        chip_bg = panel2
        media_bg = panel
        col_bg = f"background: {bg};"
        line_soft = line

    radius = "6px" if wasteland else "20px"
    send_radius = "8px" if wasteland else "18px"
    border = f"2px inset {line}" if wasteland else f"1px solid {line}"

    bubble_agent = glass_layer("bubble") if wasteland else "#2a1808"
    bubble_user = glass_layer("card") if wasteland else "#3d2818"
    bubble_thought = glass_layer("card") if wasteland else panel2

    return f"""
        QWidget#novice_root, QWidget#novice_chat_col {{ {col_bg} }}
        QFrame#novice_header {{
            background: {bar_bg};
            border-bottom: 1px solid {line_soft};
        }}
        QFrame#novice_quick_bar {{
            background: {bar_bg};
            border-bottom: 1px solid {line_soft};
        }}
        QFrame#novice_input {{
            background: {bar_bg};
            border-top: 1px solid {line_soft};
        }}
        QScrollArea#novice_vibe_scroll {{
            background: transparent;
            border-bottom: 1px solid {line_soft};
        }}
        QLineEdit {{
            background: {input_bg};
            color: {ink};
            border: {border};
            border-radius: {radius};
            padding: 8px 16px;
            font-size: 13px;
            selection-background-color: {accent2};
        }}
        QLineEdit:focus {{
            border-color: {accent};
        }}
        QPushButton#send_btn {{
            background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                stop:0 {accent}, stop:1 {t.get('red', accent2)});
            color: {on_accent};
            border: {border};
            border-radius: {send_radius};
            padding: 8px 18px;
            font-size: 13px;
            font-weight: 700;
        }}
        QPushButton#send_btn:hover {{
            background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                stop:0 {accent2}, stop:1 {accent});
        }}
        QPushButton#send_btn:pressed {{ padding-top: 9px; padding-bottom: 7px; }}
        QPushButton#send_btn:disabled {{
            background: {chip_bg};
            color: {muted};
        }}
        QPushButton#chip {{
            background: {chip_bg};
            color: {muted};
            border: 1px solid {line_soft};
            border-radius: 18px;
            padding: 6px 14px;
            font-size: 11px;
        }}
        QPushButton#chip:hover {{
            border-color: {accent};
            color: {accent};
        }}
        QPushButton#vibe {{
            background: {chip_bg};
            color: {muted};
            border: 1px solid {line_soft};
            border-radius: 16px;
            padding: 4px 10px;
            font-size: 10px;
        }}
        QPushButton#vibe:hover {{
            border-color: {accent};
            color: {accent};
        }}
        QPushButton#vibe:checked {{
            background: {sel};
            color: {accent};
            border-color: {accent2};
            font-weight: 600;
        }}
        QPushButton#quick_mod {{
            background: transparent;
            color: {muted};
            border: 1px solid transparent;
            border-radius: 14px;
            padding: 3px 10px;
            font-size: 10px;
        }}
        QPushButton#quick_mod:hover {{
            border-color: {line};
            color: {accent};
        }}
        QFrame#media_bar {{ background: {media_bg}; border-left: 1px solid {line_soft}; }}
        QFrame#bubble_inner_agent {{
            background: {bubble_agent};
            border-radius: 14px;
            border: 1px solid {accent};
        }}
        QFrame#bubble_inner_user {{
            background: {bubble_user};
            border-radius: 14px;
            border: 1px solid {line_soft};
        }}
        QFrame#bubble_inner_thought {{
            background: {bubble_thought};
            border-radius: 14px;
            border-left: 3px solid {muted};
        }}
    """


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
        self.update()

    def _layout_labels(self) -> None:
        m, _, half, pill_h = self._inner_rect()
        self._lbl_simple.setGeometry(QRect(m, m, half, pill_h))
        self._lbl_expert.setGeometry(QRect(m + half, m, half, pill_h))

    def _sync_labels(self) -> None:
        t = _tokens()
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
            relief=1.05,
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
            relief=1.18,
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
            relief=1.02,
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
            relief=1.12,
            clip_rect=clip,
        )
        p.end()

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.setChecked(not self._checked)
            event.accept()
        else:
            super().mousePressEvent(event)
