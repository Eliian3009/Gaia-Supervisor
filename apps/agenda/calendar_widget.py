"""Grille calendrier mensuelle classique (7 colonnes × 6 lignes)."""

from __future__ import annotations

from datetime import date

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont
from PyQt6.QtWidgets import (
    QHeaderView,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from modules import calendar_store

WEEKDAYS = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]


class CalendarGridWidget(QWidget):
    day_selected = pyqtSignal(object)  # date | None
    day_activated = pyqtSignal(object)  # double-clic → date

    def __init__(self, parent=None):
        super().__init__(parent)
        self._year = date.today().year
        self._month = date.today().month
        self._selected: date | None = date.today()
        self._build()

    def _build(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        header = QTableWidget(1, 7)
        header.setFixedHeight(28)
        header.horizontalHeader().setVisible(False)
        header.verticalHeader().setVisible(False)
        header.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        header.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        header.setShowGrid(False)
        for col, name in enumerate(WEEKDAYS):
            item = QTableWidgetItem(name)
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            f = QFont()
            f.setBold(True)
            item.setFont(f)
            header.setItem(0, col, item)
        layout.addWidget(header)

        self.grid = QTableWidget(6, 7)
        self.grid.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.grid.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.grid.horizontalHeader().setVisible(False)
        self.grid.verticalHeader().setVisible(False)
        self.grid.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.grid.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.grid.cellClicked.connect(self._on_cell_click)
        self.grid.cellDoubleClicked.connect(self._on_cell_double)
        layout.addWidget(self.grid, 1)

        self.refresh_month(self._year, self._month)

    def current_year_month(self) -> tuple[int, int]:
        return self._year, self._month

    def set_selected_date(self, d: date | None) -> None:
        self._selected = d
        self.refresh_month(self._year, self._month)

    def refresh_month(self, year: int, month: int) -> None:
        self._year = year
        self._month = month
        rows = calendar_store.month_grid(year, month)
        today = date.today()

        for r in range(6):
            for c in range(7):
                cell_date = rows[r][c] if r < len(rows) else None
                self.grid.setCellWidget(r, c, None)
                item = QTableWidgetItem()
                item.setData(Qt.ItemDataRole.UserRole, cell_date)

                if cell_date is None:
                    item.setText("")
                    item.setFlags(Qt.ItemFlag.NoItemFlags)
                    item.setBackground(QColor("#1a1a1e"))
                else:
                    lines = [str(cell_date.day)]
                    events = calendar_store.events_for_date(cell_date)
                    for ev in events[:3]:
                        lines.append(f"{ev.get('start_time', '')} {ev.get('title', '')[:12]}")
                    if len(events) > 3:
                        lines.append(f"+{len(events) - 3}…")
                    item.setText("\n".join(lines))
                    item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

                    if cell_date == today:
                        item.setBackground(QColor("#2a3a55"))
                    elif cell_date.month != month:
                        item.setForeground(QColor("#666"))
                    else:
                        item.setBackground(QColor("#222228"))

                    if self._selected and cell_date == self._selected:
                        item.setBackground(QColor("#3d5a80"))

                self.grid.setItem(r, c, item)

    def _date_at(self, row: int, col: int) -> date | None:
        item = self.grid.item(row, col)
        if not item:
            return None
        d = item.data(Qt.ItemDataRole.UserRole)
        return d if isinstance(d, date) else None

    def _on_cell_click(self, row: int, col: int) -> None:
        d = self._date_at(row, col)
        if d:
            self._selected = d
            self.refresh_month(self._year, self._month)
            self.day_selected.emit(d)

    def _on_cell_double(self, row: int, col: int) -> None:
        d = self._date_at(row, col)
        if d:
            self.day_activated.emit(d)
