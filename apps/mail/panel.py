"""Mail app panel — brouillons Trust=0 + configuration SMTP locale."""
from __future__ import annotations

import gaia_common as gc
from PyQt6.QtCore import QByteArray, QTimer, Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from apps.base import BaseAppPanel, json_dumps, simple_ui_enabled
from modules.email_client import extract_draft_id as _extract_draft_id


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
        self._oauth_state = None
        self._oauth_timer = QTimer(self)
        self._oauth_timer.timeout.connect(self._oauth_poll_tick)
        self._inbox_folder = "INBOX"
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        tabs = QTabWidget()
        tabs.addTab(self._build_draft_tab(), "Brouillon")
        tabs.addTab(self._build_inbox_tab(), "Boîte")
        tabs.addTab(self._build_config_tab(), "Configuration SMTP")
        tabs.addTab(self._build_oauth_tab(), "Microsoft (v1.1)")
        if simple_ui_enabled():
            self.add_action_row(
                [("📬 Actualiser", self.refresh), ("✉ Nouveau brouillon", self._focus_draft)],
                [("OAuth status", self._oauth_quick_status)],
                tooltip_map={
                    "📬 Actualiser": "Actualiser la boîte de réception et les dossiers",
                    "✉ Nouveau brouillon": "Créer un nouveau brouillon de courriel",
                    "OAuth status": "Afficher le statut de connexion OAuth Microsoft",
                },
            )
            self.install_simple_result_area(
                "Courriel local — brouillons Trust=0. OAuth Microsoft dans les options avancées."
            )
            self.add_expert_section(tabs, "Onglets Courriel complets")
        else:
            self.body_layout.addWidget(tabs)
        self._tabs = tabs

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
        draft_btn.setToolTip("Créer un nouveau brouillon de courriel local (Trust=0, confirmation requise)")
        draft_btn.clicked.connect(self._draft)
        row.addWidget(draft_btn)
        send_btn = QPushButton("Confirmer l'envoi…")
        send_btn.setToolTip("Confirmer et envoyer le brouillon via SMTP (approbation explicite requise)")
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

    def _build_inbox_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)

        hint = QPlainTextEdit()
        hint.setReadOnly(True)
        hint.setMaximumHeight(48)
        hint.setPlainText(
            "Boîte de réception — Microsoft Graph si connecté, sinon IMAP (identifiants SMTP)."
        )
        layout.addWidget(hint)

        row = QHBoxLayout()
        self.folder_combo = QComboBox()
        for fid, label in (
            ("INBOX", "Boîte de réception"),
            ("SENT", "Envoyés"),
            ("DRAFTS", "Brouillons"),
            ("TRASH", "Corbeille"),
        ):
            self.folder_combo.addItem(label, fid)
        self.folder_combo.currentIndexChanged.connect(self._on_folder_changed)
        row.addWidget(self.folder_combo)
        refresh_btn = QPushButton("Actualiser")
        refresh_btn.setToolTip("Actualiser la boîte de réception depuis le serveur IMAP")
        refresh_btn.clicked.connect(self._refresh_inbox)
        row.addWidget(refresh_btn)
        self.inbox_read_btn = QPushButton("Lu")
        self.inbox_read_btn.setToolTip("Marquer le(s) message(s) sélectionné(s) comme lu(s)")
        self.inbox_read_btn.clicked.connect(lambda: self._mark_inbox_read(True))
        row.addWidget(self.inbox_read_btn)
        self.inbox_unread_btn = QPushButton("Non lu")
        self.inbox_unread_btn.setToolTip("Marquer le(s) message(s) sélectionné(s) comme non lu(s)")
        self.inbox_unread_btn.clicked.connect(lambda: self._mark_inbox_read(False))
        row.addWidget(self.inbox_unread_btn)
        self.inbox_reply_btn = QPushButton("Répondre…")
        self.inbox_reply_btn.setToolTip("Répondre au message sélectionné (ouvre un nouveau brouillon)")
        self.inbox_reply_btn.clicked.connect(self._reply_inbox_message)
        row.addWidget(self.inbox_reply_btn)
        self.inbox_forward_btn = QPushButton("Transférer…")
        self.inbox_forward_btn.setToolTip("Transférer le message sélectionné à un autre destinataire")
        self.inbox_forward_btn.clicked.connect(self._forward_inbox_message)
        row.addWidget(self.inbox_forward_btn)
        self.inbox_search_edit = QLineEdit()
        self.inbox_search_edit.setPlaceholderText("Rechercher…")
        row.addWidget(self.inbox_search_edit, 2)
        search_btn = QPushButton("Chercher")
        search_btn.setToolTip("Rechercher des messages dans la boîte de réception")
        search_btn.clicked.connect(self._search_inbox)
        row.addWidget(search_btn)
        sync_btn = QPushButton("Sync brouillons Graph")
        sync_btn.setToolTip("Synchroniser les brouillons locaux avec le graphe de connaissance Gaia")
        sync_btn.clicked.connect(self._sync_graph_drafts)
        row.addWidget(sync_btn)
        self.inbox_delete_btn = QPushButton("Supprimer…")
        self.inbox_delete_btn.setToolTip("Supprimer le(s) message(s) sélectionné(s) de la boîte de réception")
        self.inbox_delete_btn.clicked.connect(self._delete_inbox_message)
        row.addWidget(self.inbox_delete_btn)
        row.addStretch()
        layout.addLayout(row)

        self.inbox_list = QListWidget()
        self.inbox_list.currentItemChanged.connect(self._on_inbox_selected)
        layout.addWidget(self.inbox_list)

        self.inbox_preview = QPlainTextEdit()
        self.inbox_preview.setReadOnly(True)
        self.inbox_preview.setMaximumHeight(140)
        layout.addWidget(self.inbox_preview)
        return page

    def _on_folder_changed(self) -> None:
        self._inbox_folder = self.folder_combo.currentData() or "INBOX"
        self._refresh_inbox()

    def _current_inbox_msg_id(self) -> str | None:
        item = self.inbox_list.currentItem()
        if not item:
            return None
        mid = item.data(32)
        return str(mid) if mid else None

    def _mark_inbox_read(self, is_read: bool) -> None:
        msg_id = self._current_inbox_msg_id()
        if not msg_id:
            self.set_status("Sélectionnez un message.", False)
            return
        res = self.call_tool("mark_read", message_id=msg_id, is_read=is_read)
        self._store_result(res)
        if res.get("ok"):
            self.set_status("Marqué comme lu." if is_read else "Marqué comme non lu.", True)
            self._refresh_inbox()
        else:
            self.set_status(self.format_user_result(res), False)

    def _reply_inbox_message(self) -> None:
        msg_id = self._current_inbox_msg_id()
        if not msg_id:
            self.set_status("Sélectionnez un message.", False)
            return
        body, ok = QMessageBox.getText(self, "Répondre", "Corps de la réponse :")
        if not ok or not body.strip():
            return
        answer = QMessageBox.warning(
            self, "Trust=0", "Envoyer cette réponse ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        from core.confirm_tokens import issue_token

        tok = issue_token("confirm_send", msg_id)
        res = self.call_tool("graph_reply", message_id=msg_id, body=body.strip(), confirm_token=tok)
        self._store_result(res)
        self.set_status("Réponse envoyée." if res.get("ok") else self.format_user_result(res), bool(res.get("ok")))

    def _forward_inbox_message(self) -> None:
        msg_id = self._current_inbox_msg_id()
        if not msg_id:
            self.set_status("Sélectionnez un message.", False)
            return
        to, ok1 = QMessageBox.getText(self, "Transférer", "Destinataire :")
        if not ok1 or not to.strip():
            return
        comment, ok2 = QMessageBox.getText(self, "Transférer", "Commentaire (optionnel) :")
        if not ok2:
            return
        answer = QMessageBox.warning(
            self, "Trust=0", f"Transférer vers {to.strip()} ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        from core.confirm_tokens import issue_token

        tok = issue_token("confirm_send", f"fwd:{msg_id}:{to.strip()}")
        res = self.call_tool(
            "graph_forward",
            message_id=msg_id,
            to=to.strip(),
            comment=comment.strip(),
            confirm_token=tok,
        )
        self._store_result(res)
        self.set_status("Transféré." if res.get("ok") else self.format_user_result(res), bool(res.get("ok")))

    def _search_inbox(self) -> None:
        query = self.inbox_search_edit.text().strip()
        if not query:
            self._refresh_inbox()
            return
        res = self.call_tool("search_messages", query=query, limit=20)
        self.inbox_list.clear()
        if not res.get("ok"):
            self.inbox_preview.setPlainText(self.format_user_result(res))
            return
        messages = res.get("messages") or []
        for msg in messages:
            if not isinstance(msg, dict):
                continue
            subject = msg.get("subject") or "(sans sujet)"
            sender = msg.get("from") or "?"
            date = msg.get("date") or ""
            unread = "• " if not msg.get("is_read") else ""
            label = f"{unread}{date[:10] if date else '----'}  {sender}  |  {subject}"
            self.inbox_list.addItem(label)
            row = self.inbox_list.count() - 1
            item = self.inbox_list.item(row)
            item.setData(32, msg.get("id"))
            item.setData(33, msg.get("preview") or "")
        self.inbox_preview.setPlainText(f"Recherche « {query} » : {len(messages)} résultat(s).")

    def _sync_graph_drafts(self) -> None:
        res = self.call_tool("graph_sync_drafts")
        self._store_result(res)
        if res.get("ok"):
            n = res.get("imported") or (res.get("result") or {}).get("imported") or 0
            self.set_status(f"{n} brouillon(s) Graph importé(s) localement.", True)
            self.folder_combo.setCurrentIndex(2)
        else:
            self.set_status(self.format_user_result(res), False)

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
            "OAuth Microsoft Graph : actif (onglet Microsoft + Boîte)."
        )
        layout.addWidget(note)

        row = QHBoxLayout()
        test_btn = QPushButton("Tester la connexion")
        test_btn.setToolTip('Tester la connexion SMTP/IMAP avec les parametres configures')
        test_btn.clicked.connect(self._test_smtp)
        row.addWidget(test_btn)
        save_btn = QPushButton("Enregistrer")
        save_btn.setToolTip('Enregistrer la configuration SMTP/IMAP dans config.json')
        save_btn.clicked.connect(self._save_credentials)
        row.addWidget(save_btn)
        save_srv_btn = QPushButton("Enregistrer serveurs")
        save_srv_btn.setToolTip("Enregistrer les serveurs SMTP/IMAP sans modifier les autres paramètres")
        save_srv_btn.clicked.connect(self._save_servers)
        row.addWidget(save_srv_btn)
        layout.addLayout(row)
        layout.addStretch()
        return page

    def _build_oauth_tab(self) -> QWidget:
        """OAuth Microsoft — squelette v1.1 (actif si oauth_ui_enabled ou GAIA_OAUTH_UI=1)."""
        page = QWidget()
        layout = QVBoxLayout(page)

        self.oauth_info = QPlainTextEdit()
        self.oauth_info.setReadOnly(True)
        self.oauth_info.setMaximumHeight(88)
        layout.addWidget(self.oauth_info)

        self.oauth_status = QPlainTextEdit()
        self.oauth_status.setReadOnly(True)
        self.oauth_status.setMaximumHeight(120)
        layout.addWidget(self.oauth_status)

        self.oauth_qr = QLabel("QR OAuth (Microsoft)")
        self.oauth_qr.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.oauth_qr.setMinimumHeight(160)
        self.oauth_qr.setObjectName("muted")
        layout.addWidget(self.oauth_qr)

        row = QHBoxLayout()
        self.oauth_connect_btn = QPushButton("Connecter Microsoft…")
        self.oauth_connect_btn.setToolTip("Lancer l'authentification OAuth Microsoft (v1.1) pour le courriel")
        self.oauth_connect_btn.clicked.connect(self._oauth_connect)
        row.addWidget(self.oauth_connect_btn)
        self.oauth_revoke_btn = QPushButton("Révoquer")
        self.oauth_revoke_btn.setToolTip("Revoquer le token OAuth Microsoft et deconnecter le compte")
        self.oauth_revoke_btn.clicked.connect(self._oauth_revoke)
        row.addWidget(self.oauth_revoke_btn)
        layout.addLayout(row)

        note = QPlainTextEdit()
        note.setReadOnly(True)
        note.setMaximumHeight(72)
        note.setPlainText(
            "v1.1 : device code + token chiffré (modules/oauth_qr.py).\n"
            "Activation : oauth_ui_enabled=true dans gaia.json ou GAIA_OAUTH_UI=1.\n"
            "Modèle : config/oauth.json.example → config/oauth.json"
        )
        layout.addWidget(note)
        layout.addStretch()
        return page

    def refresh(self) -> None:
        self._load_server_fields()
        self._update_cfg_status()
        self._refresh_oauth_tab()
        self._refresh_inbox()
        if hasattr(self, "friendly_result"):
            try:
                from oauth_graph import graph_enabled, unread_count
                from oauth_qr import has_token

                if graph_enabled() and has_token("microsoft"):
                    res = unread_count(folder="INBOX")
                    self.present_result("Boîte", res)
                else:
                    self.present_result(
                        "Courriel",
                        {"ok": True, "preview": "Non connecté — ouvrez OAuth dans les options avancées."},
                    )
            except Exception as exc:
                self.present_result("Courriel", {"ok": False, "error": str(exc)})

    def _focus_draft(self) -> None:
        if hasattr(self, "_tabs"):
            self._tabs.setCurrentIndex(0)
        self.set_status("Onglet brouillon", True)

    def _oauth_quick_status(self) -> None:
        res = self.call_tool("oauth_status", provider="microsoft")
        self.present_result("OAuth Microsoft", res)

    def _refresh_inbox(self) -> None:
        if not hasattr(self, "inbox_list"):
            return
        res = self.call_tool("list_messages", limit=20, folder=self._inbox_folder)
        self.inbox_list.clear()
        self.inbox_preview.clear()
        if not res.get("ok"):
            err = self.format_user_result(res)
            self.inbox_preview.setPlainText(err)
            transport = ""
        else:
            transport = res.get("transport") or (
                "microsoft_graph" if res.get("result", {}).get("transport") else "imap"
            )
            messages = res.get("messages")
            if messages is None and isinstance(res.get("result"), dict):
                messages = res["result"].get("messages")
            messages = messages or []
            for msg in messages:
                if not isinstance(msg, dict):
                    continue
                subject = msg.get("subject") or "(sans sujet)"
                sender = msg.get("from") or "?"
                date = msg.get("date") or ""
                unread = "• " if not msg.get("is_read") else ""
                label = f"{unread}{date[:10] if date else '----'}  {sender}  |  {subject}"
                self.inbox_list.addItem(label)
                row = self.inbox_list.count() - 1
                item = self.inbox_list.item(row)
                item.setData(32, msg.get("id"))
                item.setData(33, msg.get("preview") or "")
            if not messages:
                self.inbox_preview.setPlainText("Aucun message — connectez Microsoft ou configurez IMAP.")
            else:
                via = "Graph" if transport == "microsoft_graph" else "IMAP"
                self.inbox_preview.setPlainText(f"{len(messages)} message(s) via {via}.")
        can_delete = bool(self.inbox_list.count())
        self.inbox_delete_btn.setEnabled(can_delete)

    def _on_inbox_selected(self) -> None:
        item = self.inbox_list.currentItem()
        if not item:
            return
        msg_id = item.data(32)
        preview = item.data(33) or ""
        if not msg_id:
            self.inbox_preview.setPlainText(str(preview))
            return
        res = self.call_tool("get_message", message_id=str(msg_id))
        if res.get("ok"):
            body = res.get("body") or preview
            if not body and isinstance(res.get("result"), dict):
                body = res["result"].get("body") or preview
            subject = res.get("subject") or item.text()
            if not subject and isinstance(res.get("result"), dict):
                subject = res["result"].get("subject") or item.text()
            from_addr = res.get("from_addr") or res.get("from") or ""
            if not from_addr and isinstance(res.get("result"), dict):
                from_addr = res["result"].get("from_addr") or res["result"].get("from") or ""
            self.inbox_preview.setPlainText(f"De : {from_addr}\nSujet : {subject}\n\n{body}")
            self.emit_preview(self.inbox_preview.toPlainText())
        else:
            self.inbox_preview.setPlainText(preview or self.format_user_result(res))

    def _delete_inbox_message(self) -> None:
        item = self.inbox_list.currentItem()
        if not item:
            self.set_status("Sélectionnez un message.", False)
            return
        msg_id = item.data(32)
        if not msg_id:
            self.set_status("Message sans identifiant.", False)
            return
        answer = QMessageBox.warning(
            self,
            "Trust=0 — suppression",
            "Supprimer définitivement ce message ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            from core.confirm_tokens import issue_token

            confirm_token = issue_token("delete_message", str(msg_id))
        except Exception as exc:
            self.set_status(f"Jeton Trust=0 indisponible : {exc}", False)
            return
        res = self.call_tool(
            "delete_message",
            msg_id=str(msg_id),
            confirm_token=confirm_token,
            folder=self._inbox_folder,
        )
        self._store_result(res)
        if res.get("ok"):
            row = self.inbox_list.currentRow()
            self.inbox_list.takeItem(row)
            self.inbox_preview.clear()
            self.set_status("Message supprimé.", True)
        else:
            self.set_status(self.format_user_result(res), False)

    def _refresh_oauth_tab(self) -> None:
        try:
            from oauth_qr import status as oauth_status
        except Exception as exc:
            if hasattr(self, "oauth_status"):
                self.oauth_status.setPlainText(f"Module OAuth indisponible : {exc}")
            return

        st = oauth_status()
        ui_on = bool(st.get("ui_enabled"))
        prov_val = st.get("providers") or {}
        if isinstance(prov_val, list):
            prov_dict = {p: {} for p in prov_val}
        else:
            prov_dict = prov_val
        ms = prov_dict.get("microsoft") or {}
        deps = st.get("deps") or {}

        lines = [
            f"UI OAuth : {'active' if ui_on else 'aperçu (lecture seule)'}",
            f"Microsoft configuré : {'oui' if ms.get('configured') else 'non'}",
            f"Microsoft connecté : {'oui' if ms.get('connected') else 'non'}",
            f"Dépendances : segno={'oui' if deps.get('segno') else 'non'}, "
            f"requests={'oui' if deps.get('requests') else 'non'}",
            f"Config : {st.get('config_path', '')}",
        ]
        self.oauth_status.setPlainText("\n".join(lines))

        if ui_on and ms.get("connected"):
            mailbox = ""
            try:
                from oauth_graph import profile

                prof = profile()
                if prof.get("ok"):
                    mailbox = prof.get("mail") or prof.get("user_principal_name") or ""
            except Exception:
                pass
            extra = f"\nCompte : {mailbox}" if mailbox else ""
            self.oauth_info.setPlainText(
                "Connecté — envoi Graph + lecture boîte (onglet Boîte)."
                f"{extra}\nRévoquez/reconnectez si vous aviez un ancien token (scopes mis à jour)."
            )
        elif ui_on:
            self.oauth_info.setPlainText(
                "Prêt — cliquez « Connecter Microsoft… » (device code + QR sur téléphone)."
            )
        else:
            self.oauth_info.setPlainText(
                "Squelette v1.1 installé. Activez oauth_ui_enabled dans gaia.json pour tester la connexion."
            )

        self.oauth_connect_btn.setEnabled(ui_on and ms.get("configured") and not ms.get("connected"))
        self.oauth_revoke_btn.setEnabled(ui_on and bool(ms.get("connected")))

    def _oauth_connect(self) -> None:
        try:
            from oauth_qr import oauth_ui_enabled, start
        except Exception as exc:
            self.set_status(f"OAuth indisponible : {exc}", False)
            return
        if not oauth_ui_enabled():
            self.set_status("OAuth UI désactivé — oauth_ui_enabled ou GAIA_OAUTH_UI=1 requis.", False)
            return
        res = start("microsoft")
        self._store_result(res)
        if not res.get("ok"):
            self.set_status(self.format_user_result(res), False)
            self._refresh_oauth_tab()
            return
        self._oauth_state = res.get("state")
        uri = res.get("qr") or ""
        if uri.startswith("data:image/png;base64,"):
            b64 = uri.split(",", 1)[1]
            pix = QPixmap()
            pix.loadFromData(QByteArray.fromBase64(b64.encode()), "PNG")
            self.oauth_qr.setPixmap(pix)
        ucode = res.get("user_code") or ""
        self.set_status(
            f"Autorisez sur votre téléphone — code : {ucode}" if ucode else "Autorisez sur votre téléphone…",
            True,
        )
        self._oauth_timer.start(4000)

    def _oauth_poll_tick(self) -> None:
        if not self._oauth_state:
            return
        try:
            from oauth_qr import poll
        except Exception:
            self._oauth_timer.stop()
            return
        res = poll(self._oauth_state)
        if res.get("authorized"):
            self._oauth_timer.stop()
            self._oauth_state = None
            self.set_status("Microsoft connecté — token stocké chiffré.", True)
            self._refresh_oauth_tab()
            return
        if not res.get("ok"):
            self._oauth_timer.stop()
            self.set_status(self.format_user_result(res), False)

    def _oauth_revoke(self) -> None:
        answer = QMessageBox.question(
            self,
            "Révoquer Microsoft",
            "Supprimer le token OAuth local pour ce PC ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        res = self.call_tool("oauth_revoke", provider="microsoft")
        self._oauth_timer.stop()
        self._oauth_state = None
        self.oauth_qr.clear()
        self._refresh_oauth_tab()
        self.set_status(
            "Token Microsoft révoqué." if res.get("ok") else self.format_user_result(res),
            bool(res.get("ok")),
        )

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

    def _send_backend(self) -> str:
        """Retourne graph | smtp | none selon la config disponible."""
        try:
            from oauth_qr import has_token, oauth_ui_enabled

            if oauth_ui_enabled() and has_token("microsoft"):
                return "graph"
        except Exception:
            pass
        try:
            from email_client import has_credentials

            if has_credentials():
                return "smtp"
        except Exception:
            pass
        return "none"

    def _confirm_send(self) -> None:
        backend = self._send_backend()
        if backend == "none":
            self.set_status(
                "Aucun canal d'envoi — connectez Microsoft (onglet v1.1) ou configurez SMTP.",
                False,
            )
            return
        if not self._draft_id:
            self.set_status("Aucun brouillon à envoyer.", False)
            return
        via = "Microsoft Graph" if backend == "graph" else "SMTP"
        answer = QMessageBox.warning(
            self,
            "Trust=0 — confirmation requise",
            f"Envoyer ce courriel via {via} ?\nCette action sort de Gaia vers le réseau.",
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
        tool = "graph_send_draft" if backend == "graph" else "confirm_send"
        res = self.call_tool(
            tool,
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
