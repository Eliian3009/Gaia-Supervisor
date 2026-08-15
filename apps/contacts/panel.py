"""Contacts quotidiens."""
from __future__ import annotations

from PyQt6.QtWidgets import QFormLayout, QHBoxLayout, QLineEdit, QListWidget, QPushButton

from apps.base import BaseAppPanel


class ContactsPanel(BaseAppPanel):
    APP_ID = "contacts"
    TITLE = "Contacts"
    DESCRIPTION = "Carnet d'adresses local — sync comptes dans Paramètres."
    ICON = "👤"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._contacts: list[dict] = []
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        form = QFormLayout()
        self.name_edit = QLineEdit()
        self.email_edit = QLineEdit()
        self.phone_edit = QLineEdit()
        self.org_edit = QLineEdit()
        form.addRow("Nom :", self.name_edit)
        form.addRow("E-mail :", self.email_edit)
        form.addRow("Téléphone :", self.phone_edit)
        form.addRow("Organisation :", self.org_edit)
        self.body_layout.addLayout(form)

        row = QHBoxLayout()
        add_btn = QPushButton("➕ Ajouter")
        add_btn.clicked.connect(self._add)
        add_btn.setToolTip("Ajouter un nouveau contact au carnet")
        row.addWidget(add_btn)
        del_btn = QPushButton("🗑 Supprimer")
        del_btn.clicked.connect(self._delete)
        del_btn.setToolTip("Supprimer le contact selectionne du carnet")
        row.addWidget(del_btn)
        self.body_layout.addLayout(row)

        self.contacts_list = QListWidget()
        self.body_layout.addWidget(self.contacts_list, 1)

    def refresh(self) -> None:
        res = self.call_tool("contacts_list")
        self._contacts = []
        if res.get("ok"):
            payload = res.get("result") or res
            self._contacts = payload.get("contacts", []) if isinstance(payload, dict) else []
        self.contacts_list.clear()
        for c in self._contacts:
            self.contacts_list.addItem(f"{c.get('name', '?')}  ·  {c.get('email', '')}")

    def _add(self) -> None:
        name = self.name_edit.text().strip()
        if not name:
            self.set_status("Nom requis.", False)
            return
        res = self.call_tool(
            "contacts_add",
            name=name,
            email=self.email_edit.text().strip(),
            phone=self.phone_edit.text().strip(),
            org=self.org_edit.text().strip(),
        )
        self.name_edit.clear()
        self.email_edit.clear()
        self.phone_edit.clear()
        self.org_edit.clear()
        self.present_result("Contact ajouté", res)
        self.refresh()

    def _delete(self) -> None:
        row = self.contacts_list.currentRow()
        if row < 0 or row >= len(self._contacts):
            return
        res = self.call_tool("contacts_delete", contact_id=self._contacts[row]["id"])
        self.present_result("Contact supprimé", res)
        self.refresh()
