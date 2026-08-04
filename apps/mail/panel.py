"""Mail app panel — Trust=0 draft + confirm_send with UI consent token."""
from __future__ import annotations

from PyQt6.QtWidgets import (
    QFormLayout,
    QHBoxLayout,
    QLineEdit,
    QListWidget,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
)

from apps.base import BaseAppPanel, json_dumps


def _extract_draft_id(res: dict) -> str | None:
    """Accept top-level draft_id or nested result.draft_id (ToolRegistry wrap)."""
    if not isinstance(res, dict) or not res.get("ok"):
        return None
    draft_id = res.get("draft_id")
    nested = res.get("result")
    if not draft_id and isinstance(nested, dict):
        draft_id = nested.get("draft_id")
    if draft_id is None:
        return None
    return str(draft_id)


def _extract_preview(res: dict, to: str, subject: str, body: str, draft_id: str | None) -> str:
    preview = ""
    if isinstance(res, dict):
        preview = res.get("preview") or ""
        nested = res.get("result")
        if not preview and isinstance(nested, dict):
            preview = nested.get("preview") or ""
    if not preview and draft_id:
        preview = f"-> {to} | {subject}\n{body[:120]}"
    return str(preview)


class MailPanel(BaseAppPanel):
    APP_ID = "mail"
    TITLE = "Courriel"
    DESCRIPTION = "Prépare des brouillons et envoie uniquement après confirmation Trust=0."
    ICON = "✉"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._draft_id = None
        self._last_result = None
        self._build_ui()

    def _build_ui(self) -> None:
        form = QFormLayout()
        self.to_edit = QLineEdit()
        self.subject_edit = QLineEdit()
        self.body_edit = QPlainTextEdit()
        form.addRow("A:", self.to_edit)
        form.addRow("Sujet:", self.subject_edit)
        form.addRow("Corps:", self.body_edit)
        self.body_layout.addLayout(form)

        self.drafts_list = QListWidget()
        self.drafts_list.currentItemChanged.connect(self._on_draft_selected)
        self.body_layout.addWidget(self.drafts_list)

        row = QHBoxLayout()
        draft = QPushButton("Créer brouillon")
        draft.clicked.connect(self._draft)
        row.addWidget(draft)
        send = QPushButton("Confirmer envoi")
        send.clicked.connect(self._confirm_send)
        row.addWidget(send)
        self.body_layout.addLayout(row)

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

    def _draft_label(self, draft_id: str, to: str, subject: str) -> str:
        to_part = to or "(sans destinataire)"
        subject_part = subject or "(sans sujet)"
        return f"{draft_id}  -> {to_part}  |  {subject_part}"

    def _on_draft_selected(self) -> None:
        item = self.drafts_list.currentItem()
        if not item:
            return
        draft_id = item.data(32)
        if draft_id:
            self._draft_id = str(draft_id)
        preview = item.data(33)
        if preview:
            self.emit_preview(str(preview))

    def _draft(self) -> None:
        to = self.to_edit.text().strip()
        subject = self.subject_edit.text().strip()
        body = self.body_edit.toPlainText()
        res = self.call_tool("draft", to=to, subject=subject, body=body)
        self._store_result(res)
        self._draft_id = _extract_draft_id(res)
        preview_text = _extract_preview(res, to, subject, body, self._draft_id)
        if self._draft_id:
            label = self._draft_label(self._draft_id, to, subject)
            self.drafts_list.addItem(label)
            row = self.drafts_list.count() - 1
            item = self.drafts_list.item(row)
            item.setData(32, self._draft_id)
            item.setData(33, preview_text)
            self.drafts_list.setCurrentRow(row)
            self.emit_preview(preview_text)
            self.set_status(f"Brouillon {self._draft_id} pret.", True)
        else:
            self.set_status(self.format_user_result(res), bool(res.get("ok")))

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
        # Token ONLY after Yes — single-use, bound to this draft_id.
        try:
            from core.confirm_tokens import issue_token

            confirm_token = issue_token("confirm_send", self._draft_id)
        except Exception as e:
            self.set_status(f"Jeton Trust=0 indisponible: {e}", False)
            return
        res = self.call_tool(
            "confirm_send",
            draft_id=self._draft_id,
            confirm_token=confirm_token,
        )
        self._store_result(res)
        if res.get("ok"):
            for row in range(self.drafts_list.count() - 1, -1, -1):
                item = self.drafts_list.item(row)
                if item and str(item.data(32)) == str(self._draft_id):
                    self.drafts_list.takeItem(row)
                    break
            self._draft_id = None
            sent_to = res.get("sent_to")
            if not sent_to and isinstance(res.get("result"), dict):
                sent_to = res["result"].get("sent_to")
            if sent_to:
                self.emit_preview(f"Envoye a {sent_to}")
            self.set_status(f"Courriel envoye a {sent_to}." if sent_to else "Courriel envoye.", True)
        else:
            self.set_status(self.format_user_result(res), False)
