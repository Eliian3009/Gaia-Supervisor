"""Format tableau calendrier mensuel classique (7 colonnes × 6 semaines).

Structure stable pour l'UI, les exports et les tests — indépendante de PyQt.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Any

WEEKDAY_HEADERS = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]

MONTH_NAMES_FR = [
    "",
    "Janvier",
    "Février",
    "Mars",
    "Avril",
    "Mai",
    "Juin",
    "Juillet",
    "Août",
    "Septembre",
    "Octobre",
    "Novembre",
    "Décembre",
]


@dataclass(frozen=True)
class CalendarCell:
    """Une case du tableau (jour affiché dans la grille)."""

    date: date
    day: int
    in_month: bool
    is_today: bool
    is_weekend: bool
    row: int
    col: int
    events: list[dict[str, Any]] = field(default_factory=list)

    def event_lines(self, max_items: int = 3) -> list[str]:
        lines: list[str] = []
        for ev in self.events[:max_items]:
            t = ev.get("start_time") or ""
            title = (ev.get("title") or "")[:18]
            lines.append(f"{t} {title}".strip())
        if len(self.events) > max_items:
            lines.append(f"+{len(self.events) - max_items} autre(s)")
        return lines


@dataclass
class CalendarMonthTable:
    """Tableau mensuel complet prêt à afficher."""

    year: int
    month: int
    title: str
    weekday_headers: list[str]
    weeks: list[list[CalendarCell]]

    @property
    def row_count(self) -> int:
        return len(self.weeks)

    @property
    def col_count(self) -> int:
        return len(self.weekday_headers)


def _events_lookup(events: list[dict[str, Any]] | None) -> dict[str, list[dict[str, Any]]]:
    by_date: dict[str, list[dict[str, Any]]] = {}
    for ev in events or []:
        key = str(ev.get("date", ""))[:10]
        by_date.setdefault(key, []).append(ev)
    for items in by_date.values():
        items.sort(key=lambda e: (e.get("start_time") or "", e.get("title") or ""))
    return by_date


def build_month_table(
    year: int,
    month: int,
    *,
    events: list[dict[str, Any]] | None = None,
    today: date | None = None,
) -> CalendarMonthTable:
    """Construit la grille 6×7 avec jours du mois précédent/suivant (format classique)."""
    today = today or date.today()
    first = date(year, month, 1)
    # Lundi = début de semaine (weekday 0=lundi en Python)
    start = first - timedelta(days=first.weekday())

    by_date = _events_lookup(events)
    weeks: list[list[CalendarCell]] = []

    for row in range(6):
        week: list[CalendarCell] = []
        for col in range(7):
            cell_date = start + timedelta(days=row * 7 + col)
            key = cell_date.isoformat()
            week.append(
                CalendarCell(
                    date=cell_date,
                    day=cell_date.day,
                    in_month=cell_date.month == month,
                    is_today=cell_date == today,
                    is_weekend=cell_date.weekday() >= 5,
                    row=row,
                    col=col,
                    events=list(by_date.get(key, [])),
                )
            )
        weeks.append(week)

    return CalendarMonthTable(
        year=year,
        month=month,
        title=f"{MONTH_NAMES_FR[month]} {year}",
        weekday_headers=list(WEEKDAY_HEADERS),
        weeks=weeks,
    )


def table_to_rows_of_strings(table: CalendarMonthTable) -> list[list[str]]:
    """Représentation texte du tableau (debug / export)."""
    rows: list[list[str]] = [table.weekday_headers]
    for week in table.weeks:
        rows.append([str(c.day) if c.in_month else f"({c.day})" for c in week])
    return rows


def table_to_ascii(table: CalendarMonthTable) -> str:
    """Aperçu ASCII du format calendrier."""
    col_w = 4
    sep = "+" + "+".join("-" * col_w for _ in table.weekday_headers) + "+"
    lines = [table.title.center(len(sep)), sep]
    lines.append("|" + "|".join(h.center(col_w) for h in table.weekday_headers) + "|")
    lines.append(sep)
    for week in table.weeks:
        cells = []
        for c in week:
            label = str(c.day)
            if not c.in_month:
                label = f"·{c.day}"
            if c.is_today:
                label = f"*{label}*"
            cells.append(label.center(col_w))
        lines.append("|" + "|".join(cells) + "|")
        lines.append(sep)
    return "\n".join(lines)
