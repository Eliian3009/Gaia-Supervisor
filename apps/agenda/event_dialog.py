"""Dialogue ajout / édition d'un événement calendrier."""

from __future__ import annotations

from datetime import date

from PyQt6.QtCore import QDate, QTime
from PyQt6.QtWidgets import (
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QTimeEdit,
    QVBoxLayout,
)


class EventDialog(QDialog):
    def __init__(self, parent=None, event: dict | None = None, default_date: date | None = None):
        super().__init__(parent)
        self._event = event
        self._deleted = False
        self.setWindowTitle("Modifier l'événement" if event else "Nouvel événement")
        self.setMinimumWidth(420)
        self._build_ui(event, default_date)

    def _build_ui(self, event: dict | None, default_date: date | None) -> None:
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Titre de l'événement")
        form.addRow("Titre :", self.title_edit)

        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("dd/MM/yyyy")
        if event:
            parts = str(event.get("date", "")).split("-")
            if len(parts) == 3:
                self.date_edit.setDate(QDate(int(parts[0]), int(parts[1]), int(parts[2])))
        elif default_date:
            self.date_edit.setDate(QDate(default_date.year, default_date.month, default_date.day))
        else:
            today = date.today()
            self.date_edit.setDate(QDate(today.year, today.month, today.day))
        form.addRow("Date :", self.date_edit)

        time_row = QHBoxLayout()
        self.start_edit = QTimeEdit()
        self.start_edit.setDisplayFormat("HH:mm")
        self.end_edit = QTimeEdit()
        self.end_edit.setDisplayFormat("HH:mm")
        time_row.addWidget(QLabel("Début"))
        time_row.addWidget(self.start_edit)
        time_row.addWidget(QLabel("Fin"))
        time_row.addWidget(self.end_edit)
        form.addRow("Horaire :", time_row)

        self.location_edit = QLineEdit()
        form.addRow("Lieu :", self.location_edit)

        self.desc_edit = QTextEdit()
        self.desc_edit.setMaximumHeight(100)
        form.addRow("Description :", self.desc_edit)

        layout.addLayout(form)

        if event:
            self.title_edit.setText(event.get("title", ""))
            st = str(event.get("start_time", "09:00"))
            et = str(event.get("end_time", "10:00"))
            sh, sm = (st.split(":") + ["0"])[:2]
            eh, em = (et.split(":") + ["0"])[:2]
            self.start_edit.setTime(QTime(int(sh), int(sm)))
            self.end_edit.setTime(QTime(int(eh), int(em)))
            self.location_edit.setText(event.get("location", ""))
            self.desc_edit.setPlainText(event.get("description", ""))

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        if event:
            del_btn = QPushButton("Supprimer")
            del_btn.setToolTip("Supprimer définitivement cet événement")
            del_btn.clicked.connect(self._mark_delete)
            layout.addWidget(del_btn)

    def _mark_delete(self) -> None:
        self._deleted = True
        self.accept()

    def was_deleted(self) -> bool:
        return self._deleted

    def payload(self) -> dict:
        qd = self.date_edit.date()
        return {
            "title": self.title_edit.text().strip(),
            "date": f"{qd.year():04d}-{qd.month():02d}-{qd.day():02d}",
            "start_time": self.start_edit.time().toString("HH:mm"),
            "end_time": self.end_edit.time().toString("HH:mm"),
            "location": self.location_edit.text().strip(),
            "description": self.desc_edit.toPlainText().strip(),
        }
