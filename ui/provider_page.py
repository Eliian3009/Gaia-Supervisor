"""Page Gestionnaire de Providers pour Gaia-Opal."""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QTextEdit,
    QTabWidget, QLineEdit, QTableWidget, QTableWidgetItem, QHeaderView,
    QGroupBox, QFormLayout, QComboBox, QMessageBox, QFileDialog, QCheckBox
)
from PyQt6.QtCore import Qt

from modules.provider_manager import provider_manager, SUPPORTED_PROVIDERS


class ProviderPage(QWidget):
    """Page du gestionnaire de providers IA."""
    
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self._build_ui()
        self._refresh_status()
    
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        # Header
        header = QHBoxLayout()
        title = QLabel("🔑 Providers")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        
        self.status_label = QLabel("Vérification...")
        self.status_label.setStyleSheet("color: #fbbf24; font-size: 12px;")
        header.addWidget(self.status_label)
        layout.addLayout(header)
        
        # Onglets
        tabs = QTabWidget()
        
        tabs.addTab(self._create_keys_widget(), "🔐 Clés API")
        tabs.addTab(self._create_import_widget(), "📥 Import/Export")
        tabs.addTab(self._create_generate_widget(), "⚙️ Générer")
        tabs.addTab(self._create_status_widget(), "📊 Statut")
        
        layout.addWidget(tabs, 1)
    
    def _create_keys_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Formulaire
        form = QFormLayout()
        
        self.provider_combo = QComboBox()
        for pid, info in SUPPORTED_PROVIDERS.items():
            label = f"{info['name']} ({info['status_label']})"
            if not info.get("env_var"):
                label += " — local"
            self.provider_combo.addItem(label, pid)
        form.addRow("Provider:", self.provider_combo)
        
        self.key_input = QLineEdit()
        self.key_input.setPlaceholderText("Collez la clé API ici...")
        self.key_input.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow("Clé:", self.key_input)
        
        self.show_key_check = QCheckBox("Afficher la clé")
        self.show_key_check.toggled.connect(self._toggle_key_visibility)
        form.addRow("", self.show_key_check)
        
        layout.addLayout(form)
        
        # Boutons
        btn_layout = QHBoxLayout()
        
        add_btn = QPushButton("✅ Ajouter")
        add_btn.clicked.connect(self._add_key)
        btn_layout.addWidget(add_btn)
        
        remove_btn = QPushButton("🗑 Supprimer")
        remove_btn.clicked.connect(self._remove_key)
        btn_layout.addWidget(remove_btn)
        
        open_url_btn = QPushButton("🔗 Ouvrir page clé")
        open_url_btn.clicked.connect(self._open_key_url)
        btn_layout.addWidget(open_url_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        # Tableau
        self.keys_table = QTableWidget()
        self.keys_table.setHorizontalHeaderLabels(["Provider", "Statut", "Limites", "Clé"])
        self.keys_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.keys_table)
        
        self._refresh_keys()
        return widget
    
    def _create_import_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Import .env
        env_group = QGroupBox("Importer un .env")
        env_layout = QVBoxLayout(env_group)
        
        env_btn = QPushButton("📄 Importer .env")
        env_btn.clicked.connect(self._import_env)
        env_layout.addWidget(env_btn)
        
        self.env_status = QLabel("Aucun .env importé")
        self.env_status.setStyleSheet("color: #a1a1aa;")
        env_layout.addWidget(self.env_status)
        
        layout.addWidget(env_group)
        
        # Import opencode.json
        json_group = QGroupBox("Importer un opencode.json")
        json_layout = QVBoxLayout(json_group)
        
        json_btn = QPushButton("🧩 Importer opencode.json")
        json_btn.clicked.connect(self._import_opencode)
        json_layout.addWidget(json_btn)
        
        self.json_status = QLabel("Aucun opencode.json importé")
        self.json_status.setStyleSheet("color: #a1a1aa;")
        json_layout.addWidget(self.json_status)
        
        layout.addWidget(json_group)
        
        layout.addStretch()
        return widget
    
    def _create_generate_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Générer opencode.json
        gen_group = QGroupBox("Générer la configuration")
        gen_layout = QVBoxLayout(gen_group)
        
        gen_btn = QPushButton("⚙️ Générer opencode.json")
        gen_btn.clicked.connect(self._generate_opencode)
        gen_layout.addWidget(gen_btn)
        
        self.gen_status = QLabel("En attente...")
        self.gen_status.setStyleSheet("color: #a1a1aa;")
        gen_layout.addWidget(self.gen_status)
        
        layout.addWidget(gen_group)
        
        # Télécharger
        dl_group = QGroupBox("Télécharger")
        dl_layout = QVBoxLayout(dl_group)
        
        dl_btn = QPushButton("💾 Télécharger opencode.json")
        dl_btn.clicked.connect(self._download_opencode)
        dl_layout.addWidget(dl_btn)
        
        self.dl_status = QLabel("En attente...")
        self.dl_status.setStyleSheet("color: #a1a1aa;")
        dl_layout.addWidget(self.dl_status)
        
        layout.addWidget(dl_group)
        
        layout.addStretch()
        return widget
    
    def _create_status_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        
        self.status_text = QTextEdit()
        self.status_text.setReadOnly(True)
        layout.addWidget(self.status_text)
        
        refresh_btn = QPushButton("🔄 Rafraîchir")
        refresh_btn.clicked.connect(self._refresh_status)
        layout.addWidget(refresh_btn)
        
        return widget
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Actions
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _toggle_key_visibility(self, checked):
        if checked:
            self.key_input.setEchoMode(QLineEdit.EchoMode.Normal)
        else:
            self.key_input.setEchoMode(QLineEdit.EchoMode.Password)
    
    def _add_key(self):
        pid = self.provider_combo.currentData()
        info = SUPPORTED_PROVIDERS.get(pid) or {}
        if not info.get("env_var"):
            QMessageBox.information(
                self, "Provider local",
                f"{info.get('name', pid)} n'a pas besoin de clé API.",
            )
            return
        key = self.key_input.text().strip()
        
        if not key:
            QMessageBox.warning(self, "Erreur", "Entrez une clé API")
            return
        
        provider_manager.set_key(pid, key)
        self.key_input.clear()
        self._refresh_keys()
        QMessageBox.information(self, "Succès", f"Clé {SUPPORTED_PROVIDERS[pid]['name']} ajoutée")
    
    def _remove_key(self):
        row = self.keys_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Erreur", "Sélectionnez une clé")
            return
        
        pid = self.keys_table.item(row, 0).data(Qt.ItemDataRole.UserRole)
        provider_manager.remove_key(pid)
        self._refresh_keys()
    
    def _open_key_url(self):
        import webbrowser
        pid = self.provider_combo.currentData()
        url = SUPPORTED_PROVIDERS[pid]["key_url"]
        if url:
            webbrowser.open(url)
    
    def _refresh_keys(self):
        self.keys_table.setRowCount(0)
        stored = provider_manager.get_all_keys()
        for pid, info in SUPPORTED_PROVIDERS.items():
            row = self.keys_table.rowCount()
            self.keys_table.insertRow(row)
            name_item = QTableWidgetItem(info["name"])
            name_item.setData(Qt.ItemDataRole.UserRole, pid)
            self.keys_table.setItem(row, 0, name_item)
            self.keys_table.setItem(row, 1, QTableWidgetItem(info["status_label"]))
            self.keys_table.setItem(row, 2, QTableWidgetItem(info.get("limits", "")))
            if not info.get("env_var"):
                key_label = "local — aucune clé"
            elif pid in stored:
                key = stored[pid]
                key_label = "***" + key[-4:] if len(key) >= 4 else "***"
            else:
                key_label = "non configuré"
            self.keys_table.setItem(row, 3, QTableWidgetItem(key_label))
    
    def _import_env(self):
        path, _ = QFileDialog.getOpenFileName(self, "Importer .env", "", "Env Files (*.env)")
        if path:
            count = provider_manager.import_env_file(path)
            self.env_status.setText(f"{count} clés importées")
            self._refresh_keys()
    
    def _import_opencode(self):
        path, _ = QFileDialog.getOpenFileName(self, "Importer opencode.json", "", "JSON Files (*.json)")
        if path:
            count = provider_manager.import_opencode_file(path)
            self.json_status.setText(f"{count} clé(s) importée(s) depuis {path}")
            self._refresh_keys()
    
    def _generate_opencode(self):
        config = provider_manager.generate_opencode_json()
        self.gen_status.setText(f"Config générée: {len(config.get('providers', {}))} providers")
    
    def _download_opencode(self):
        path = provider_manager.download_opencode_json()
        if path:
            self.dl_status.setText(f"Téléchargé: {path}")
            QMessageBox.information(self, "Succès", f"opencode.json sauvegardé:\n{path}")
    
    def _refresh_status(self):
        from modules.provider_manager import ollama_live_status

        status = provider_manager.get_status()
        ollama = status.get("ollama") or ollama_live_status()
        if ollama.get("online"):
            models = ", ".join(ollama.get("models") or []) or "(aucun modèle)"
            ollama_line = f"🟢 Ollama en ligne — {ollama.get('host')}:{ollama.get('port')} — {models}"
        else:
            err = ollama.get("error") or "injoignable"
            ollama_line = f"🔴 Ollama hors ligne — {ollama.get('host')}:{ollama.get('port')} — {err}"
        text = f"""=== Statut du gestionnaire de providers ===

{ollama_line}

Total providers: {status['total_providers']}
Clés configurées: {status['configured']}
Providers gratuits: {status['free']}
Providers essai: {status['trial']}
Providers payants: {status['paid']}

=== Providers configurés ===
"""
        for pid in provider_manager.get_configured_providers():
            info = SUPPORTED_PROVIDERS[pid]
            text += f"  ✅ {info['name']} ({info['status_label']})\n"
        
        text += "\n=== Providers locaux / gratuits ===\n"
        for pid in provider_manager.get_free_providers():
            info = SUPPORTED_PROVIDERS[pid]
            text += f"  🟢 {info['name']}\n"
        
        self.status_text.setText(text)
        if ollama.get("online"):
            self.status_label.setText(f"🟢 Ollama live · {status['configured']} clés")
            self.status_label.setStyleSheet("color: #34d399; font-size: 12px;")
        else:
            self.status_label.setText(f"🔴 Ollama hors ligne · {status['configured']} clés")
            self.status_label.setStyleSheet("color: #fbbf24; font-size: 12px;")
