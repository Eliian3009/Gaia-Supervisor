"""Grille calendrier mensuelle — tableau classique 7 colonnes × 6 semaines."""

from __future__ import annotations

from datetime import date

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont
from PyQt6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from apps.agenda.calendar_format import CalendarCell, CalendarMonthTable, build_month_table
from modules import calendar_store
from ui.themes import get_t

try:
    from ui.card_styles import C_ACCENT, C_INK, C_LINE, C_MUTED, C_PANEL, C_PANEL2
except Exception:
    C_ACCENT = "#5b8def"
    C_INK = "#e8e8ec"
    C_LINE = "#3a3a44"
    C_MUTED = "#888894"
    C_PANEL = "#16161a"
    C_PANEL2 = "#222228"


class _DayCell(QFrame):
    """Case jour — numéro en haut à droite + lignes d'événements."""

    clicked = pyqtSignal(object)
    activated = pyqtSignal(object)

    def __init__(self, cell: CalendarCell, selected: bool, parent=None):
        super().__init__(parent)
        self._cell = cell
        self.setObjectName("calendar_day_cell")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumHeight(72)

        root = QVBoxLayout(self)
        root.setContentsMargins(6, 4, 6, 4)
        root.setSpacing(2)

        top = QHBoxLayout()
        top.addStretch(1)
        self._day_lbl = QLabel(str(cell.day))
        self._day_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
        f = QFont()
        f.setPointSize(11)
        f.setBold(cell.is_today or selected)
        self._day_lbl.setFont(f)
        top.addWidget(self._day_lbl)
        root.addLayout(top)

        for line in cell.event_lines():
            ev_lbl = QLabel(line)
            ev_lbl.setWordWrap(False)
            ev_lbl.setStyleSheet(
                f"font-size:10px; color:{C_INK}; background:{C_ACCENT}33;"
                "border-radius:3px; padding:1px 4px;"
            )
            root.addWidget(ev_lbl)

        root.addStretch(1)
        self._apply_style(selected)

    def _apply_style(self, selected: bool) -> None:
        c = self._cell
        t = get_t()
        accent = t.get("accent", C_ACCENT)
        ink = t.get("ink", C_INK)
        muted = t.get("muted", C_MUTED)
        panel = t.get("panel", C_PANEL)
        panel2 = t.get("panel2", C_PANEL2)
        line = t.get("line", C_LINE)

        bg = panel2
        border = line
        day_color = ink

        if not c.in_month:
            bg = panel
            day_color = muted
        if c.is_weekend and c.in_month:
            bg = panel2
        if c.is_today:
            border = accent
            self._day_lbl.setStyleSheet(
                f"color:{ink}; background:{accent}; border-radius:10px;"
                "min-width:20px; max-width:20px; min-height:20px; max-height:20px;"
            )
        else:
            self._day_lbl.setStyleSheet(f"color:{day_color}; background:transparent;")

        if selected:
            border = accent
            self.setStyleSheet(
                f"QFrame#calendar_day_cell {{ background:{bg}; border:2px solid {border}; border-radius:4px; }}"
            )
        else:
            self.setStyleSheet(
                f"QFrame#calendar_day_cell {{ background:{bg}; border:1px solid {border}; border-radius:2px; }}"
            )

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self._cell.date)
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.activated.emit(self._cell.date)
        super().mouseDoubleClickEvent(event)


class CalendarGridWidget(QWidget):
    """Tableau calendrier classique : en-têtes jours + 6 lignes de semaines."""

    day_selected = pyqtSignal(object)
    day_activated = pyqtSignal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._year = date.today().year
        self._month = date.today().month
        self._selected: date | None = date.today()
        self._table: CalendarMonthTable | None = None
        self._build()

    def _build(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        self._header_row = QWidget()
        header_layout = QGridLayout(self._header_row)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(0)
        self._header_labels: list[QLabel] = []
        t = get_t()
        for col, name in enumerate(build_month_table(self._year, self._month).weekday_headers):
            lbl = QLabel(name)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setFixedHeight(28)
            lbl.setStyleSheet(
                f"font-weight:600; font-size:11px; color:{t.get('muted', C_MUTED)};"
                f"border:1px solid {t.get('line', C_LINE)}; background:{t.get('panel', '#18181c')};"
            )
            header_layout.addWidget(lbl, 0, col)
            self._header_labels.append(lbl)
        outer.addWidget(self._header_row)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._grid_host = QWidget()
        self._grid = QGridLayout(self._grid_host)
        self._grid.setContentsMargins(0, 0, 0, 0)
        self._grid.setSpacing(0)
        scroll.setWidget(self._grid_host)
        outer.addWidget(scroll, 1)

        self.refresh_month(self._year, self._month)

    def current_year_month(self) -> tuple[int, int]:
        return self._year, self._month

    def month_table(self) -> CalendarMonthTable | None:
        return self._table

    def set_selected_date(self, d: date | None) -> None:
        self._selected = d
        self.refresh_month(self._year, self._month)

    def refresh_month(self, year: int, month: int) -> None:
        self._year = year
        self._month = month
        # Événements sur toute la plage visible (6 semaines incluant mois adjacents)
        first = date(year, month, 1)
        start = first.fromordinal(first.toordinal() - first.weekday())
        end = start.fromordinal(start.toordinal() + 41)
        events: list[dict] = []
        cur = start
        while cur <= end:
            events.extend(calendar_store.events_for_date(cur))
            cur = cur.fromordinal(cur.toordinal() + 1)
        self._table = build_month_table(year, month, events=events)

        while self._grid.count():
            item = self._grid.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        for week in self._table.weeks:
            for cell in week:
                selected = self._selected == cell.date
                day_widget = _DayCell(cell, selected=selected)
                day_widget.clicked.connect(self._on_day_click)
                day_widget.activated.connect(self.day_activated.emit)
                self._grid.addWidget(day_widget, cell.row, cell.col)

    def _on_day_click(self, d: date) -> None:
        self._selected = d
        self.refresh_month(self._year, self._month)
        self.day_selected.emit(d)
