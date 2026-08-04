"""Mail app panel — brouillons Trust=0 + configuration SMTP locale."""
from __future__ import annotations

import gaia_common as gc
from PyQt6.QtWidgets import (
    QFormLayout,
    QHBoxLayout,
    QLineEdit,
    QListWidget,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QTabWidget,
    QWidget,
)

from apps.base import BaseAppPanel, json_dumps


def _extract_draft_id(res: dict) -> str | None:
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
        preview = f"→ {to} | {subject}\n{body[:120]}"
    return str(preview)


class MailPanel(BaseAppPanel):
    APP_ID = "mail"
    TITLE = "Courriel"
    DESCRIPTION = (
        "Brouillons locaux et envoi SMTP optionnel — confirmation humaine obligatoire. "
        "OAuth Microsoft : v1.1."
    )
    ICON = "✉"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._draft_id = None
        self._last_result = None
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        tabs = QTabWidget()
        tabs.addTab(self._build_draft_tab(), "Brouillon")
        tabs.addTab(self._build_config_tab(), "Configuration SMTP")
        tabs.addTab(self._build_oauth_tab(), "Microsoft (v1.1)")
        self.body_layout.addWidget(tabs)

    def _build_draft_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)

        form = QFormLayout()
        self.to_edit = QLineEdit()
        self.subject_edit = QLineEdit()
        self.body_edit = QPlainTextEdit()
        form.addRow("À :", self.to_edit)
        form.addRow("Sujet :", self.subject_edit)
        form.addRow("Corps :", self.body_edit)
        layout.addLayout(form)

        self.drafts_list = QListWidget()
        self.drafts_list.currentItemChanged.connect(self._on_draft_selected)
        layout.addWidget(self.drafts_list)

        row = QHBoxLayout()
        draft_btn = QPushButton("Créer brouillon")
        draft_btn.clicked.connect(self._draft)
        row.addWidget(draft_btn)
        send_btn = QPushButton("Confirmer l'envoi…")
        send_btn.clicked.connect(self._confirm_send)
        row.addWidget(send_btn)
        layout.addLayout(row)

        bottom = QHBoxLayout()
        self.brut_btn = QPushButton("Brut")
        self.brut_btn.setCheckable(True)
        self.brut_btn.toggled.connect(self._toggle_brut)
        bottom.addWidget(self.brut_btn)
        bottom.addStretch()
        layout.addLayout(bottom)

        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setVisible(False)
        self.output.setMaximumHeight(100)
        layout.addWidget(self.output)
        return page

    def _build_config_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)

        self.cfg_status = QPlainTextEdit()
        self.cfg_status.setReadOnly(True)
        self.cfg_status.setMaximumHeight(72)
        layout.addWidget(self.cfg_status)

        form = QFormLayout()
        self.email_edit = QLineEdit()
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.smtp_host_edit = QLineEdit()
        self.smtp_port_edit = QLineEdit()
        self.imap_host_edit = QLineEdit()
        form.addRow("Adresse e-mail :", self.email_edit)
        form.addRow("Mot de passe d'application :", self.password_edit)
        form.addRow("Serveur SMTP :", self.smtp_host_edit)
        form.addRow("Port SMTP :", self.smtp_port_edit)
        form.addRow("Serveur IMAP :", self.imap_host_edit)
        layout.addLayout(form)

        note = QPlainTextEdit()
        note.setReadOnly(True)
        note.setMaximumHeight(56)
        note.setPlainText(
            "Trust=0 : identifiants chiffrés localement (jamais dans le dépôt). "
            "Gmail : utilisez un mot de passe d'application 16 caractères. "
            "OAuth Microsoft Graph : prévu en v1.1."
        )
        layout.addWidget(note)

        row = QHBoxLayout()
        test_btn = QPushButton("Tester la connexion")
        test_btn.clicked.connect(self._test_smtp)
        row.addWidget(test_btn)
        save_btn = QPushButton("Enregistrer")
        save_btn.clicked.connect(self._save_credentials)
        row.addWidget(save_btn)
        save_srv_btn = QPushButton("Enregistrer serveurs")
        save_srv_btn.clicked.connect(self._save_servers)
        row.addWidget(save_srv_btn)
        layout.addLayout(row)
        layout.addStretch()
        return page

    def _build_oauth_tab(self) -> QWidget:
        """Placeholder OAuth Microsoft — module oauth_qr branché en v1.1."""
        page = QWidget()
        layout = QVBoxLayout(page)

        info = QPlainTextEdit()
        info.setReadOnly(True)
        info.setPlainText(
            "Connexion Microsoft 365 / Outlook via OAuth2 (device code + QR).\n\n"
            "Statut v1.0 : brouillons locaux et SMTP optionnel uniquement.\n"
            "v1.1 : ce panneau appellera modules/oauth_qr.py (Trust=0, token chiffré).\n\n"
            "Prérequis futurs : config/oauth.json avec client_id Microsoft, "
            "packages segno + requests."
        )
        layout.addWidget(info)

        oauth_conf = gc.GAIA_BASE / "config" / "oauth.json"
        status = QPlainTextEdit()
        status.setReadOnly(True)
        status.setMaximumHeight(48)
        if oauth_conf.exists():
            status.setPlainText(f"Fichier détecté : {oauth_conf} (configuration non active en v1.0).")
        else:
            status.setPlainText(
                f"Fichier absent : {oauth_conf}\n"
                "Créez-le avant v1.1 avec {\"microsoft\": \"<client_id>\"}."
            )
        layout.addWidget(status)

        preview_btn = QPushButton("Aperçu module OAuth (lecture seule)")
        preview_btn.setEnabled(False)
        preview_btn.setToolTip("Activation prévue en v1.1 — modules/oauth_qr.py")
        layout.addWidget(preview_btn)
        layout.addStretch()
        return page

    def refresh(self) -> None:
        self._load_server_fields()
        self._update_cfg_status()

    def _load_server_fields(self) -> None:
        self.smtp_host_edit.setText(str(gc.cfg("smtp_host", "smtp.gmail.com")))
        self.smtp_port_edit.setText(str(gc.cfg("smtp_port", 587)))
        self.imap_host_edit.setText(str(gc.cfg("imap_host", "imap.gmail.com")))

    def _update_cfg_status(self) -> None:
        try:
            from email_client import has_credentials

            creds = has_credentials()
        except Exception:
            creds = False
        lines = [
            f"Identifiants chiffrés : {'oui' if creds else 'non'}",
            f"SMTP : {gc.cfg('smtp_host')}:{gc.cfg('smtp_port')}",
            f"IMAP : {gc.cfg('imap_host')}:{gc.cfg('imap_port', 993)}",
        ]
        if not creds:
            lines.append("→ Configurez ci-dessous ou envoyez uniquement des brouillons locaux.")
        self.cfg_status.setPlainText("\n".join(lines))

    def _save_servers(self) -> None:
        try:
            port = int(self.smtp_port_edit.text().strip() or "587")
            gc.set_cfg("smtp_host", self.smtp_host_edit.text().strip() or "smtp.gmail.com")
            gc.set_cfg("smtp_port", port)
            gc.set_cfg("imap_host", self.imap_host_edit.text().strip() or "imap.gmail.com")
            gc.set_cfg("imap_port", 993)
            self._update_cfg_status()
            self.set_status("Serveurs SMTP/IMAP enregistrés dans gaia.json (base).", True)
        except ValueError:
            self.set_status("Port SMTP invalide.", False)

    def _test_smtp(self) -> None:
        email = self.email_edit.text().strip()
        pwd = self.password_edit.text()
        if not email or not pwd:
            self.set_status("E-mail et mot de passe d'application requis pour le test.", False)
            return
        res = self.call_tool("test_connection", email_addr=email, app_password=pwd)
        self._store_result(res)
        ok = bool(res.get("ok"))
        self.set_status(self.format_user_result(res), ok)
        if ok:
            self.emit_preview(f"Connexion IMAP OK\n{json_dumps(res)}")

    def _save_credentials(self) -> None:
        email = self.email_edit.text().strip()
        pwd = self.password_edit.text()
        if not email or not pwd:
            self.set_status("E-mail et mot de passe requis.", False)
            return
        answer = QMessageBox.question(
            self,
            "Enregistrer les identifiants",
            "Chiffrer et stocker localement ces identifiants ?\nGaia ne les affichera plus en clair.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        res = self.call_tool("save_credentials", email_addr=email, app_password=pwd)
        self._store_result(res)
        if res.get("ok"):
            self.password_edit.clear()
            self._update_cfg_status()
        self.set_status(self.format_user_result(res), bool(res.get("ok")))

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
        return f"{draft_id}  → {to_part}  |  {subject_part}"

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
            self.set_status(f"Brouillon {self._draft_id} prêt.", True)
        else:
            self.set_status(self.format_user_result(res), bool(res.get("ok")))

    def _confirm_send(self) -> None:
        try:
            from email_client import has_credentials

            if not has_credentials():
                self.set_status(
                    "Aucun identifiant SMTP — créez un brouillon ou configurez l'onglet SMTP.",
                    False,
                )
                return
        except Exception:
            pass
        if not self._draft_id:
            self.set_status("Aucun brouillon à envoyer.", False)
            return
        answer = QMessageBox.warning(
            self,
            "Trust=0 — confirmation requise",
            "Envoyer ce courriel maintenant ?\nCette action sort de Gaia vers le réseau.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            self.set_status("Envoi annulé.", None)
            return
        try:
            from core.confirm_tokens import issue_token

            confirm_token = issue_token("confirm_send", self._draft_id)
        except Exception as exc:
            self.set_status(f"Jeton Trust=0 indisponible : {exc}", False)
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
                self.emit_preview(f"Envoyé à {sent_to}")
            self.set_status(
                f"Courriel envoyé à {sent_to}." if sent_to else "Courriel envoyé.",
                True,
            )
        else:
            self.set_status(self.format_user_result(res), False)
