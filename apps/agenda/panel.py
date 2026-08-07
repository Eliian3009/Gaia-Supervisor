"""Agenda app panel — vue simple : Ajouter · Lister · Résumé."""
from __future__ import annotations

from PyQt6.QtWidgets import QComboBox, QHBoxLayout, QLineEdit, QListWidget

from apps.base import BaseAppPanel


class AgendaPanel(BaseAppPanel):
    APP_ID = "agenda"
    TITLE = "Agenda"
    DESCRIPTION = "Tâches et rendez-vous — ajout rapide ou via le chat."
    ICON = "📋"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._items = []
        self._build_ui()

    def _build_ui(self) -> None:
        form = QHBoxLayout()
        self.text_edit = QLineEdit()
        self.text_edit.setPlaceholderText("Tâche ou rendez-vous…")
        form.addWidget(self.text_edit, 3)
        self.time_edit = QLineEdit()
        self.time_edit.setPlaceholderText("HH:MM")
        self.time_edit.setMaximumWidth(72)
        form.addWidget(self.time_edit)
        self.category = QComboBox()
        self.category.addItems(["perso", "travail", "urgent"])
        self.category.setMaximumWidth(96)
        form.addWidget(self.category)
        self.body_layout.addLayout(form)

        self.add_action_row(
            [("➕ Ajouter", self._add), ("📋 Lister", self.refresh), ("📊 Résumé", self._overview)],
            [("Basculer fait", self._toggle), ("Supprimer", self._delete)],
        )

        self.agenda_list = QListWidget()
        self.agenda_list.currentItemChanged.connect(self._on_selection)
        self.body_layout.addWidget(self.agenda_list, 2)

        self.install_simple_result_area("Ajoutez une tâche ou demandez « Montre mon agenda » dans le chat.")

    def _item_preview(self, item: dict) -> str:
        text = item.get("texte", str(item))
        when = item.get("heure") or "--:--"
        category = item.get("categorie") or "—"
        done = "fait" if item.get("fait") else "à faire"
        return f"{text}\n{when} · {category} · {done}"

    def _on_selection(self) -> None:
        row = self.agenda_list.currentRow()
        if row < 0 or row >= len(self._items):
            return
        item = self._items[row]
        if isinstance(item, dict):
            self.emit_preview(self._item_preview(item))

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
        self.present_result(f"{self.agenda_list.count()} entrée(s)", res)

    def _selected_id(self):
        row = self.agenda_list.currentRow()
        if row < 0 or row >= len(self._items):
            return None
        item = self._items[row]
        return item.get("id") if isinstance(item, dict) else None

    def _add(self) -> None:
        text = self.text_edit.text().strip()
        if not text:
            self.set_status("Saisissez une tâche.", False)
            return
        res = self.call_tool(
            "agenda_add",
            texte=text,
            heure=self.time_edit.text().strip() or None,
            categorie=self.category.currentText(),
            rappel=False,
        )
        self.text_edit.clear()
        self.present_result("Entrée ajoutée", res)
        self.refresh()

    def _toggle(self) -> None:
        item_id = self._selected_id()
        if item_id is None:
            self.set_status("Sélectionnez une entrée.", False)
            return
        res = self.call_tool("agenda_toggle", item_id=item_id)
        self.present_result("État basculé", res)
        self.refresh()

    def _delete(self) -> None:
        item_id = self._selected_id()
        if item_id is None:
            self.set_status("Sélectionnez une entrée.", False)
            return
        res = self.call_tool("agenda_del", item_id=item_id)
        self.present_result("Entrée supprimée", res)
        self.refresh()

    def _overview(self) -> None:
        res = self.call_tool("overview")
        summary = self.format_user_result(res)
        nested = res.get("result")
        if isinstance(nested, str):
            summary = nested[:300]
        elif isinstance(nested, dict):
            summary = nested.get("summary") or nested.get("text") or summary
        if summary and res.get("ok"):
            res = {**res, "preview": summary}
        self.present_result("Résumé du jour", res)
