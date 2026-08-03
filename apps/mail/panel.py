"""Mail app panel."""
from __future__ import annotations

from PyQt6.QtWidgets import (
    QFormLayout,
    QHBoxLayout,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
)

from apps.base import BaseAppPanel, json_dumps


class MailPanel(BaseAppPanel):
    APP_ID = "mail"
    TITLE = "Courriel"
    DESCRIPTION = "Prépare des brouillons et envoie uniquement après confirmation Trust=0."
    ICON = "✉"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._draft_id = None
        self._build_ui()

    @staticmethod
    def _extract_draft_id(res: dict) -> str | None:
        if not isinstance(res, dict) or not res.get("ok"):
            return None
        if "draft_id" in res:
            return res["draft_id"]
        nested = res.get("result")
        if isinstance(nested, dict) and "draft_id" in nested:
            return nested["draft_id"]
        return None

    def _build_ui(self) -> None:
        form = QFormLayout()
        self.to_edit = QLineEdit()
        self.subject_edit = QLineEdit()
        self.body_edit = QPlainTextEdit()
        form.addRow("A:", self.to_edit)
        form.addRow("Sujet:", self.subject_edit)
        form.addRow("Corps:", self.body_edit)
        self.body_layout.addLayout(form)
        row = QHBoxLayout()
        draft = QPushButton("Créer brouillon")
        draft.clicked.connect(self._draft)
        row.addWidget(draft)
        send = QPushButton("Confirmer envoi")
        send.clicked.connect(self._confirm_send)
        row.addWidget(send)
        self.body_layout.addLayout(row)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.body_layout.addWidget(self.output, 1)

    def _draft(self) -> None:
        res = self.call_tool(
            "draft",
            to=self.to_edit.text().strip(),
            subject=self.subject_edit.text().strip(),
            body=self.body_edit.toPlainText(),
        )
        self._draft_id = self._extract_draft_id(res)
        self.output.setPlainText(json_dumps(res))
        self.set_status("Brouillon", bool(res.get("ok") and self._draft_id))

    def _issue_confirm_token(self) -> str:
        import uuid
        return uuid.uuid4().hex

    def _confirm_send(self) -> None:
        if not self._draft_id:
            self.set_status("Aucun brouillon a envoyer.", False)
            return
        answer = QMessageBox.warning(
            self,
            "Trust=0 - confirmation humaine requise",
            "Envoyer ce courriel maintenant ?\nCette action sort de Gaia.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            self.set_status("Envoi annule.", None)
            return
        token = self._issue_confirm_token()
        res = self.call_tool("confirm_send", draft_id=self._draft_id, confirm_token=token)
        if res.get("ok"):
            self._draft_id = None
        self.output.setPlainText(json_dumps(res))
        self.set_status("Envoi courriel", bool(res.get("ok")))

