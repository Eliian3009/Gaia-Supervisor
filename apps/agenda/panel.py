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
        self._last_result = None
        self._build_ui()

    def _build_ui(self) -> None:
        form = QHBoxLayout()
        self.text_edit = QLineEdit()
        self.text_edit.setPlaceholderText("Tâche / rendez-vous")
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
        self.agenda_list.currentItemChanged.connect(self._on_selection)
        self.body_layout.addWidget(self.agenda_list, 2)

        bottom = QHBoxLayout()
        self.brut_btn = QPushButton("Brut")
        self.brut_btn.setCheckable(True)
        self.brut_btn.toggled.connect(self._toggle_brut)
        bottom.addWidget(self.brut_btn)
        bottom.addStretch()
        self.body_layout.addLayout(bottom)

        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setVisible(False)
        self.output.setMaximumHeight(100)
        self.body_layout.addWidget(self.output)

    def _toggle_brut(self, visible: bool) -> None:
        self.output.setVisible(visible)
        if visible and self._last_result is not None:
            self.output.setPlainText(json_dumps(self._last_result))

    def _store_result(self, res: dict) -> None:
        self._last_result = res
        if self.brut_btn.isChecked():
            self.output.setPlainText(json_dumps(res))

    def _item_preview(self, item: dict) -> str:
        text = item.get("texte", str(item))
        when = item.get("heure") or "--:--"
        category = item.get("categorie") or "—"
        done = "fait" if item.get("fait") else "à faire"
        rappel = "oui" if item.get("rappel") else "non"
        return "\n".join(
            [
                f"Tâche : {text}",
                f"Heure : {when}",
                f"Catégorie : {category}",
                f"État : {done}",
                f"Rappel: {rappel}",
            ]
        )

    def _on_selection(self) -> None:
        row = self.agenda_list.currentRow()
        if row < 0 or row >= len(self._items):
            return
        item = self._items[row]
        if isinstance(item, dict):
            self.emit_preview(self._item_preview(item))

    def refresh(self) -> None:
        res = self.call_tool("agenda_list")
        self._store_result(res)
        self.agenda_list.clear()
        self._items = res.get("result") if res.get("ok") else []
        if isinstance(self._items, dict):
            self._items = self._items.get("agenda", [])
        for item in self._items or []:
            text = item.get("texte", str(item)) if isinstance(item, dict) else str(item)
            when = item.get("heure") if isinstance(item, dict) else ""
            done = "x" if isinstance(item, dict) and item.get("fait") else " "
            self.agenda_list.addItem(f"[{done}] {when or '--:--'}  {text}")
        self.set_status(f"{self.agenda_list.count()} entrées agenda.", bool(res.get("ok")))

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
        self._store_result(res)
        self.set_status("Entrée ajoutée." if res.get("ok") else self.format_user_result(res), bool(res.get("ok")))
        self.refresh()

    def _toggle(self) -> None:
        item_id = self._selected_id()
        if item_id is None:
            self.set_status("Sélectionnez une entrée.", False)
            return
        res = self.call_tool("agenda_toggle", item_id=item_id)
        self._store_result(res)
        self.set_status("État basculé." if res.get("ok") else self.format_user_result(res), bool(res.get("ok")))
        self.refresh()

    def _delete(self) -> None:
        item_id = self._selected_id()
        if item_id is None:
            self.set_status("Sélectionnez une entrée.", False)
            return
        res = self.call_tool("agenda_del", item_id=item_id)
        self._store_result(res)
        self.set_status("Entrée supprimée." if res.get("ok") else self.format_user_result(res), bool(res.get("ok")))
        self.refresh()

    def _overview(self) -> None:
        res = self.call_tool("overview")
        self._store_result(res)
        summary = self.format_user_result(res)
        nested = res.get("result")
        if isinstance(nested, str):
            summary = nested[:200]
        elif isinstance(nested, dict):
            summary = nested.get("summary") or nested.get("text") or summary
        self.set_status(f"Overview: {summary}" if res.get("ok") else summary, bool(res.get("ok")))
        if summary:
            self.emit_preview(summary)
