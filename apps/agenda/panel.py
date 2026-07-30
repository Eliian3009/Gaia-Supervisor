"""Agenda app panel."""
from __future__ import annotations

from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLineEdit,
    QListWidget,
    QPushButton,
    QPlainTextEdit,
)

from apps.base import BaseAppPanel, json_dumps


class AgendaPanel(BaseAppPanel):
    APP_ID = "agenda"
    TITLE = "Agenda"
    DESCRIPTION = "CRUD daily_agent et synthèse intelligente smart_agenda."
    ICON = "📋"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._items = []
        self._build_ui()

    def _build_ui(self) -> None:
        form = QHBoxLayout()
        self.text_edit = QLineEdit()
        self.text_edit.setPlaceholderText("Tache / rendez-vous")
        form.addWidget(self.text_edit, 3)
        self.time_edit = QLineEdit()
        self.time_edit.setPlaceholderText("HH:MM")
        form.addWidget(self.time_edit)
        self.category = QComboBox()
        self.category.addItems(["perso", "travail", "urgent"])
        form.addWidget(self.category)
        self.reminder = QCheckBox("Rappel")
        form.addWidget(self.reminder)
        add = QPushButton("Ajouter")
        add.clicked.connect(self._add)
        form.addWidget(add)
        self.body_layout.addLayout(form)

        buttons = QHBoxLayout()
        for label, handler in [
            ("Lister", self.refresh),
            ("Basculer fait", self._toggle),
            ("Supprimer", self._delete),
            ("Overview", self._overview),
        ]:
            btn = QPushButton(label)
            btn.clicked.connect(handler)
            buttons.addWidget(btn)
        self.body_layout.addLayout(buttons)

        self.agenda_list = QListWidget()
        self.body_layout.addWidget(self.agenda_list, 2)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.body_layout.addWidget(self.output, 1)

    def refresh(self) -> None:
        res = self.call_tool("agenda_list")
        self.agenda_list.clear()
        self._items = res.get("result") if res.get("ok") else []
        if isinstance(self._items, dict):
            self._items = self._items.get("agenda", [])
        for item in self._items or []:
            text = item.get("texte", str(item)) if isinstance(item, dict) else str(item)
            when = item.get("heure") if isinstance(item, dict) else ""
            done = "x" if isinstance(item, dict) and item.get("fait") else " "
            self.agenda_list.addItem(f"[{done}] {when or '--:--'}  {text}")
        self.output.setPlainText(json_dumps(res))
        self.set_status(f"{self.agenda_list.count()} entrees agenda.", bool(res.get("ok")))

    def _selected_id(self):
        row = self.agenda_list.currentRow()
        if row < 0 or row >= len(self._items):
            return None
        item = self._items[row]
        return item.get("id") if isinstance(item, dict) else None

    def _add(self) -> None:
        kwargs = {
            "texte": self.text_edit.text().strip(),
            "heure": self.time_edit.text().strip() or None,
            "categorie": self.category.currentText(),
            "rappel": self.reminder.isChecked(),
        }
        res = self.call_tool("agenda_add", **kwargs)
        self.output.setPlainText(json_dumps(res))
        self.set_status("Ajout agenda", bool(res.get("ok")))
        self.refresh()

    def _toggle(self) -> None:
        item_id = self._selected_id()
        if item_id is None:
            self.set_status("Selectionne une entree.", False)
            return
        res = self.call_tool("agenda_toggle", item_id=item_id)
        self.output.setPlainText(json_dumps(res))
        self.refresh()

    def _delete(self) -> None:
        item_id = self._selected_id()
        if item_id is None:
            self.set_status("Selectionne une entree.", False)
            return
        res = self.call_tool("agenda_del", item_id=item_id)
        self.output.setPlainText(json_dumps(res))
        self.refresh()

    def _overview(self) -> None:
        res = self.call_tool("overview")
        self.output.setPlainText(json_dumps(res))
        self.set_status("Overview agenda", bool(res.get("ok")))

