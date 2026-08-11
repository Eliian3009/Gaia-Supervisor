#!/usr/bin/env python3
"""Génère un aperçu du format tableau calendrier (ASCII + PNG offscreen)."""
from __future__ import annotations

import os
import sys
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "docs" / "validation" / "screenshots" / "agenda"
OUT.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "core"))
sys.path.insert(0, str(REPO / "modules"))

os.environ.setdefault("GAIA_BASE", str(REPO))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import bootstrap  # noqa: E402

from apps.agenda.calendar_format import build_month_table, table_to_ascii  # noqa: E402


def main() -> int:
    today = date.today()
    table = build_month_table(
        today.year,
        today.month,
        events=[
            {
                "date": today.isoformat(),
                "start_time": "09:00",
                "title": "Réunion équipe",
            },
            {
                "date": today.isoformat(),
                "start_time": "14:30",
                "title": "Appel client",
            },
        ],
    )

    ascii_path = OUT / "calendar-format.txt"
    ascii_path.write_text(table_to_ascii(table) + "\n", encoding="utf-8")
    print(ascii_path.read_text(encoding="utf-8"))
    print(f"→ {ascii_path}")

    from PyQt6.QtWidgets import QApplication  # noqa: E402

    from apps.agenda.calendar_widget import CalendarGridWidget  # noqa: E402

    app = QApplication([])
    widget = CalendarGridWidget()
    widget.resize(840, 520)
    widget.refresh_month(today.year, today.month)
    widget.show()
    app.processEvents()
    png = OUT / "calendar-format.png"
    ok = widget.grab().toImage().save(str(png))
    print(f"{'OK' if ok else 'FAIL'} {png}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
