"""Bloc-notes quotidien."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLineEdit, QListWidget, QPlainTextEdit, QPushButton, QVBoxLayout

from apps.base import BaseAppPanel


class NotesPanel(BaseAppPanel):
    APP_ID = "notes"
    TITLE = "Bloc-notes"
    DESCRIPTION = "Notes locales — synchronisation Office 365 (à venir)."
    ICON = "📝"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._notes: list[dict] = []
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Titre de la note…")
        self.body_layout.addWidget(self.title_edit)

        self.body_edit = QPlainTextEdit()
        self.body_edit.setPlaceholderText("Contenu…")
        self.body_layout.addWidget(self.body_edit, 1)

        row = QHBoxLayout()
        add_btn = QPushButton("➕ Enregistrer")
        add_btn.setToolTip("Enregistrer la note (création ou mise à jour)")
        add_btn.clicked.connect(self._save)
        row.addWidget(add_btn)
        del_btn = QPushButton("🗑 Supprimer")
        del_btn.setToolTip("Supprimer la note sélectionnée")
        del_btn.clicked.connect(self._delete)
        row.addWidget(del_btn)
        o365_btn = QPushButton("☁ Office 365 (bientôt)")
        o365_btn.setEnabled(False)
        o365_btn.setToolTip("Sync OneNote / Office 365 — configuration dans Paramètres")
        row.addWidget(o365_btn)
        self.body_layout.addLayout(row)

        self.notes_list = QListWidget()
        self.notes_list.currentRowChanged.connect(self._on_select)
        self.body_layout.addWidget(self.notes_list)

    def refresh(self) -> None:
        res = self.call_tool("notes_list")
        self._notes = []
        if res.get("ok"):
            payload = res.get("result") or res
            self._notes = payload.get("notes", []) if isinstance(payload, dict) else []
        self.notes_list.clear()
        for n in self._notes:
            self.notes_list.addItem(n.get("title", "Sans titre"))

    def _on_select(self, row: int) -> None:
        if 0 <= row < len(self._notes):
            n = self._notes[row]
            self.title_edit.setText(n.get("title", ""))
            self.body_edit.setPlainText(n.get("body", ""))

    def _save(self) -> None:
        title = self.title_edit.text().strip()
        body = self.body_edit.toPlainText()
        row = self.notes_list.currentRow()
        if 0 <= row < len(self._notes):
            res = self.call_tool(
                "notes_update",
                note_id=self._notes[row]["id"],
                title=title,
                body=body,
            )
        else:
            res = self.call_tool("notes_add", title=title, body=body)
        self.present_result("Note enregistrée", res)
        self.refresh()

    def _delete(self) -> None:
        row = self.notes_list.currentRow()
        if row < 0 or row >= len(self._notes):
            return
        res = self.call_tool("notes_delete", note_id=self._notes[row]["id"])
        self.present_result("Note supprimée", res)
        self.title_edit.clear()
        self.body_edit.clear()
        self.refresh()
