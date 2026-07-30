"""apps/mail/panel.py — Email Trust=0 (draft + confirm_send via dialog)."""
from __future__ import annotations

from PyQt6.QtWidgets import (
    QLineEdit, QPushButton, QHBoxLayout, QPlainTextEdit, QLabel, QMessageBox,
)

from apps.base import BaseAppPanel


class MailPanel(BaseAppPanel):
    APP_ID = "mail"
    APP_TITLE = "Courriel"
    APP_DESCRIPTION = "Test connexion + brouillon. Envoi uniquement après confirmation (Trust=0)."
    APP_ICON = "✉"

    def build_ui(self):
        self._draft_id = None

        row = QHBoxLayout()
        self.email = QLineEdit()
        self.email.setPlaceholderText("ton@email.com")
        self.pw = QLineEdit()
        self.pw.setEchoMode(QLineEdit.EchoMode.Password)
        self.pw.setPlaceholderText("app password")
        self.pw.setMaximumWidth(160)
        row.addWidget(self.email)
        row.addWidget(self.pw)
        btn = QPushButton("🔒 Tester connexion")
        btn.setObjectName("primary")
        btn.clicked.connect(self._test)
        row.addWidget(btn)
        self.body_layout.addLayout(row)

        self.body_layout.addWidget(QLabel("Composer (brouillon → validation humaine)"))
        self.to = QLineEdit()
        self.to.setPlaceholderText("destinataire@exemple.com")
        self.subj = QLineEdit()
        self.subj.setPlaceholderText("sujet")
        self.body_txt = QPlainTextEdit()
        self.body_txt.setPlaceholderText("message…")
        self.body_txt.setMaximumHeight(100)
        self.body_layout.addWidget(self.to)
        self.body_layout.addWidget(self.subj)
        self.body_layout.addWidget(self.body_txt)

        brow = QHBoxLayout()
        self.btn_draft = QPushButton("📝 Préparer brouillon")
        self.btn_draft.setObjectName("primary")
        self.btn_draft.clicked.connect(self._draft)
        brow.addWidget(self.btn_draft)
        self.btn_send = QPushButton("📤 Confirmer envoi")
        self.btn_send.setEnabled(False)
        self.btn_send.clicked.connect(self._confirm_send)
        brow.addWidget(self.btn_send)
        self.body_layout.addLayout(brow)

        self.out = QPlainTextEdit()
        self.out.setReadOnly(True)
        self.body_layout.addWidget(self.out, 1)

    def refresh(self):
        self.set_status("Courriel prêt — pas d'envoi auto (Trust=0)")

    def _test(self):
        email = self.email.text().strip()
        pw = self.pw.text()
        if not email or not pw:
            self.set_status("Email + app password requis", error=True)
            return
        r = self.call_tool("test_connection", email_addr=email, app_password=pw)
        self.out.setPlainText(self.fmt_json(r))
        if isinstance(r, dict) and r.get("ok"):
            self.set_status("Connexion OK")
            self.pw.clear()
        else:
            self.set_status(str((r or {}).get("error", "échec")), error=True)

    def _draft(self):
        to = self.to.text().strip()
        subj = self.subj.text().strip()
        body = self.body_txt.toPlainText()
        if not to or not subj:
            self.set_status("Destinataire et sujet requis", error=True)
            return
        r = self.call_tool("draft", to=to, subject=subj, body=body)
        self.out.setPlainText(self.fmt_json(r))
        if isinstance(r, dict) and r.get("ok"):
            self._draft_id = r.get("draft_id") or (r.get("result") or {}).get("draft_id")
            # unwrap nested
            if not self._draft_id and isinstance(r.get("result"), dict):
                self._draft_id = r["result"].get("draft_id")
            self.btn_send.setEnabled(bool(self._draft_id))
            self.set_status("Brouillon prêt — confirme pour envoyer")
        else:
            self.set_status(str((r or {}).get("error", "échec draft")), error=True)

    def _confirm_send(self):
        if not self._draft_id:
            self.set_status("Aucun brouillon", error=True)
            return
        reply = QMessageBox.question(
            self,
            "Confirmer l'envoi",
            f"Envoyer le brouillon {self._draft_id} ?\n(Trust=0 — action irréversible)",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            self.set_status("Envoi annulé")
            return
        r = self.call_tool("confirm_send", draft_id=self._draft_id)
        self.out.setPlainText(self.fmt_json(r))
        self.btn_send.setEnabled(False)
        self._draft_id = None
        if isinstance(r, dict) and r.get("ok"):
            self.set_status("Envoyé")
            self.body_txt.clear()
        else:
            # unwrap nested ok from ToolRegistry wrapping
            inner = r.get("result") if isinstance(r, dict) else None
            if isinstance(inner, dict) and inner.get("ok"):
                self.set_status("Envoyé")
                self.body_txt.clear()
            else:
                err = (inner or r or {}).get("error", "échec envoi") if isinstance(inner or r, dict) else "échec"
                self.set_status(str(err), error=True)
