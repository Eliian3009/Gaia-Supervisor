"""Page DeepTutor pour Gaia-Opal."""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QTextEdit,
    QTabWidget, QLineEdit, QTableWidget, QTableWidgetItem, QHeaderView,
    QGroupBox, QFormLayout, QComboBox, QMessageBox
)
from PyQt6.QtCore import Qt
import json

from modules.deeptutor_module import deeptutor_module


class DeepTutorPage(QWidget):
    """Page d'intégration DeepTutor."""
    
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self._build_ui()
        self._check_availability()
    
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        # Header
        header = QHBoxLayout()
        title = QLabel("🎓 DeepTutor")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        
        self.status_label = QLabel("Vérification...")
        self.status_label.setStyleSheet("color: #fbbf24; font-size: 12px;")
        header.addWidget(self.status_label)
        layout.addLayout(header)
        
        # Onglets
        tabs = QTabWidget()
        
        tabs.addTab(self._create_chat_widget(), "💬 Chat")
        tabs.addTab(self._create_kb_widget(), "📚 Knowledge Base")
        tabs.addTab(self._create_memory_widget(), "🧠 Memory")
        tabs.addTab(self._create_skills_widget(), "⚡ Skills")
        tabs.addTab(self._create_notebook_widget(), "📝 Notebook")
        tabs.addTab(self._create_config_widget(), "⚙️ Config")
        
        layout.addWidget(tabs, 1)
    
    def _check_availability(self):
        """Vérifie si DeepTutor est disponible."""
        if deeptutor_module.is_available:
            self.status_label.setText("✅ DeepTutor disponible")
            self.status_label.setStyleSheet("color: #34d399; font-size: 12px;")
        else:
            self.status_label.setText("❌ DeepTutor non disponible")
            self.status_label.setStyleSheet("color: #f87171; font-size: 12px;")
    
    def _create_chat_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Historique
        self.chat_history = QTextEdit()
        self.chat_history.setReadOnly(True)
        self.chat_history.setMinimumHeight(200)
        layout.addWidget(self.chat_history)
        
        # Input
        input_row = QHBoxLayout()
        self.chat_input = QLineEdit()
        self.chat_input.setPlaceholderText("Tapez votre message...")
        self.chat_input.returnPressed.connect(self._send_chat)
        input_row.addWidget(self.chat_input)
        
        send_btn = QPushButton("➤ Envoyer")
        send_btn.setObjectName("accentButton")
        send_btn.clicked.connect(self._send_chat)
        input_row.addWidget(send_btn)
        layout.addLayout(input_row)
        
        return widget
    
    def _create_kb_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Actions
        actions = QHBoxLayout()
        kb_refresh_btn = QPushButton("🔄 Rafraîchir")
        kb_refresh_btn.clicked.connect(self._refresh_kb)
        actions.addWidget(kb_refresh_btn)
        
        kb_search_input = QLineEdit()
        kb_search_input.setPlaceholderText("Rechercher...")
        self.kb_search_input = kb_search_input
        actions.addWidget(kb_search_input)
        
        kb_search_btn = QPushButton("🔍")
        kb_search_btn.clicked.connect(self._search_kb)
        actions.addWidget(kb_search_btn)
        layout.addLayout(actions)
        
        # Tableau
        self.kb_table = QTableWidget()
        self.kb_table.setHorizontalHeaderLabels(["Nom", "Chemin", "Documents"])
        self.kb_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.kb_table)
        
        return widget
    
    def _create_memory_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Actions
        actions = QHBoxLayout()
        mem_refresh_btn = QPushButton("🔄 Rafraîchir")
        mem_refresh_btn.clicked.connect(self._refresh_memory)
        actions.addWidget(mem_refresh_btn)
        
        mem_search_input = QLineEdit()
        mem_search_input.setPlaceholderText("Rechercher...")
        self.mem_search_input = mem_search_input
        actions.addWidget(mem_search_input)
        
        mem_search_btn = QPushButton("🔍")
        mem_search_btn.clicked.connect(self._search_memory)
        actions.addWidget(mem_search_btn)
        layout.addLayout(actions)
        
        # Tableau
        self.memory_table = QTableWidget()
        self.memory_table.setHorizontalHeaderLabels(["Contenu", "Tags", "Date"])
        self.memory_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.memory_table)
        
        return widget
    
    def _create_skills_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Actions
        actions = QHBoxLayout()
        skill_refresh_btn = QPushButton("🔄 Rafraîchir")
        skill_refresh_btn.clicked.connect(self._refresh_skills)
        actions.addWidget(skill_refresh_btn)
        
        skill_search_input = QLineEdit()
        skill_search_input.setPlaceholderText("Rechercher...")
        self.skill_search_input = skill_search_input
        actions.addWidget(skill_search_input)
        
        skill_search_btn = QPushButton("🔍")
        skill_search_btn.clicked.connect(self._search_skills)
        actions.addWidget(skill_search_btn)
        layout.addLayout(actions)
        
        # Tableau
        self.skills_table = QTableWidget()
        self.skills_table.setHorizontalHeaderLabels(["Nom", "Description", "Version"])
        self.skills_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.skills_table)
        
        return widget
    
    def _create_notebook_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Actions
        actions = QHBoxLayout()
        nb_refresh_btn = QPushButton("🔄 Rafraîchir")
        nb_refresh_btn.clicked.connect(self._refresh_notebooks)
        actions.addWidget(nb_refresh_btn)
        layout.addLayout(actions)
        
        # Tableau
        self.notebook_table = QTableWidget()
        self.notebook_table.setHorizontalHeaderLabels(["Nom", "Entités", "Modifié"])
        self.notebook_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.notebook_table)
        
        return widget
    
    def _create_config_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Actions
        actions = QHBoxLayout()
        config_btn = QPushButton("⚙️ Afficher la config")
        config_btn.clicked.connect(self._show_config)
        actions.addWidget(config_btn)
        
        doctor_btn = QPushButton("🩺 Doctor")
        doctor_btn.clicked.connect(self._run_doctor)
        actions.addWidget(doctor_btn)
        layout.addLayout(actions)
        
        # Résultat
        self.config_result = QTextEdit()
        self.config_result.setReadOnly(True)
        layout.addWidget(self.config_result)
        
        return widget
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Actions
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _send_chat(self):
        """Envoie un message au chat."""
        text = self.chat_input.text().strip()
        if not text:
            return
        
        self.chat_history.append(f"Vous: {text}")
        self.chat_input.clear()
        self.chat_history.append("DeepTutor: [réfléchit...]")
        
        reply = deeptutor_module.chat(text)
        if reply:
            # Remplacer la ligne "réfléchit..."
            history = self.chat_history.toPlainText()
            if "[réfléchit...]" in history:
                history = history.replace("[réfléchit...]", reply)
                self.chat_history.setPlainText(history)
            else:
                self.chat_history.append(f"DeepTutor: {reply}\n")
    
    def _refresh_kb(self):
        """Rafraîchit la liste des knowledge bases."""
        self.kb_table.setRowCount(0)
        kbs = deeptutor_module.kb_list()
        for kb in kbs:
            row = self.kb_table.rowCount()
            self.kb_table.insertRow(row)
            self.kb_table.setItem(row, 0, QTableWidgetItem(kb.get("name", "")))
            self.kb_table.setItem(row, 1, QTableWidgetItem(kb.get("path", "")))
            self.kb_table.setItem(row, 2, QTableWidgetItem(str(kb.get("doc_count", 0))))
    
    def _search_kb(self):
        """Recherche dans les knowledge bases."""
        query = self.kb_search_input.text().strip()
        if not query:
            return
        
        self.kb_table.setRowCount(0)
        results = deeptutor_module.kb_search(query)
        for r in results:
            row = self.kb_table.rowCount()
            self.kb_table.insertRow(row)
            self.kb_table.setItem(row, 0, QTableWidgetItem(r.get("name", "")))
            self.kb_table.setItem(row, 1, QTableWidgetItem(r.get("path", "")))
            self.kb_table.setItem(row, 2, QTableWidgetItem(f"Score: {r.get('score', 0):.2f}"))
    
    def _refresh_memory(self):
        """Rafraîchit la liste des entrées mémoire."""
        self.memory_table.setRowCount(0)
        entries = deeptutor_module.memory_list()
        for entry in entries:
            row = self.memory_table.rowCount()
            self.memory_table.insertRow(row)
            self.memory_table.setItem(row, 0, QTableWidgetItem(entry.get("content", "")[:50]))
            self.memory_table.setItem(row, 1, QTableWidgetItem(", ".join(entry.get("tags", []))))
            self.memory_table.setItem(row, 2, QTableWidgetItem(entry.get("created_at", "")))
    
    def _search_memory(self):
        """Recherche dans la mémoire."""
        query = self.mem_search_input.text().strip()
        if not query:
            return
        
        self.memory_table.setRowCount(0)
        results = deeptutor_module.memory_search(query)
        for r in results:
            row = self.memory_table.rowCount()
            self.memory_table.insertRow(row)
            self.memory_table.setItem(row, 0, QTableWidgetItem(r.get("content", "")[:50]))
            self.memory_table.setItem(row, 1, QTableWidgetItem(", ".join(r.get("tags", []))))
            self.memory_table.setItem(row, 2, QTableWidgetItem(r.get("score", "")))
    
    def _refresh_skills(self):
        """Rafraîchit la liste des skills."""
        self.skills_table.setRowCount(0)
        skills = deeptutor_module.skill_list()
        for skill in skills:
            row = self.skills_table.rowCount()
            self.skills_table.insertRow(row)
            self.skills_table.setItem(row, 0, QTableWidgetItem(skill.get("name", "")))
            self.skills_table.setItem(row, 1, QTableWidgetItem(skill.get("description", "")[:60]))
            self.skills_table.setItem(row, 2, QTableWidgetItem(skill.get("version", "")))
    
    def _search_skills(self):
        """Recherche des skills."""
        query = self.skill_search_input.text().strip()
        if not query:
            return
        
        self.skills_table.setRowCount(0)
        results = deeptutor_module.skill_search(query)
        for r in results:
            row = self.skills_table.rowCount()
            self.skills_table.insertRow(row)
            self.skills_table.setItem(row, 0, QTableWidgetItem(r.get("name", "")))
            self.skills_table.setItem(row, 1, QTableWidgetItem(r.get("description", "")[:60]))
            self.skills_table.setItem(row, 2, QTableWidgetItem(r.get("version", "")))
    
    def _refresh_notebooks(self):
        """Rafraîchit la liste des notebooks."""
        self.notebook_table.setRowCount(0)
        notebooks = deeptutor_module.notebook_list()
        for nb in notebooks:
            row = self.notebook_table.rowCount()
            self.notebook_table.insertRow(row)
            self.notebook_table.setItem(row, 0, QTableWidgetItem(nb.get("name", "")))
            self.notebook_table.setItem(row, 1, QTableWidgetItem(str(nb.get("entity_count", 0))))
            self.notebook_table.setItem(row, 2, QTableWidgetItem(nb.get("modified_at", "")))
    
    def _show_config(self):
        """Affiche la configuration."""
        config = deeptutor_module.config_show()
        self.config_result.setText(json.dumps(config, indent=2, ensure_ascii=False))
    
    def _run_doctor(self):
        """Lance le diagnostic."""
        ok, output = deeptutor_module.doctor()
        if ok:
            self.config_result.setText(f"✅ Doctor OK\n\n{output}")
        else:
            self.config_result.setText(f"❌ Doctor erreur\n\n{output}")
