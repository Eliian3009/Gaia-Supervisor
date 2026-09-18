"""Gaia-Opal v3 — Interface Glass Pro avec tous les outils.

Onglets et outils:
- Accueil: Chat, Métriques, Santé
- Chat: Chat IA, Historique
- Système: CPU, RAM, GPU, Disque, Santé, Logs
- Réseau: Wi-Fi, Bluetooth, USB, RJ45, Scan réseau
- Vision: Caméra, Micro, Détection
- Sécurité: Pare-feu, Audit, Logs
"""
import os
import sys
import bootstrap
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QFrame, QLineEdit, QTextEdit, QScrollArea,
    QProgressBar, QStackedWidget, QTabWidget, QComboBox, QCheckBox,
    QSlider, QSpinBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QGroupBox, QFormLayout, QMessageBox, QFileDialog, QInputDialog
)
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QPalette, QColor, QIcon
from ui.theme_engine import apply_theme_opal


class SidebarButton(QPushButton):
    """Bouton de navigation sidebar."""
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setMinimumHeight(44)
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)


class MetricCard(QFrame):
    """Carte métrique avec barre de progression."""
    def __init__(self, icon, label, value, color="#34d399", parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setMinimumHeight(100)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)
        
        head = QHBoxLayout()
        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet("font-size: 20px;")
        head.addWidget(icon_lbl)
        head.addStretch()
        self.value_lbl = QLabel(value)
        self.value_lbl.setStyleSheet("font-size: 12px; font-weight: 600; color: #a1a1aa;")
        head.addWidget(self.value_lbl)
        layout.addLayout(head)
        
        name_lbl = QLabel(label)
        name_lbl.setStyleSheet("color: #71717a; font-size: 11px;")
        layout.addWidget(name_lbl)
        
        self.bar = QProgressBar()
        self.bar.setMaximumHeight(4)
        self.bar.setTextVisible(False)
        self.bar.setStyleSheet(f"""
            QProgressBar {{
                background: rgba(255,255,255,0.06);
                border-radius: 2px;
            }}
            QProgressBar::chunk {{
                background: {color};
                border-radius: 2px;
            }}
        """)
        layout.addWidget(self.bar)
        
        self.setValue(int(value.replace('%', '')))
    
    def setValue(self, value):
        self._value = value
        self.value_lbl.setText(f"{value}%")
        self.bar.setValue(value)


class OllamaThread(QThread):
    """Thread pour appeler Ollama sans bloquer l'UI."""
    finished = pyqtSignal(str)
    
    def __init__(self, prompt, model="qwen3:4b"):
        super().__init__()
        self.prompt = prompt
        self.model = model
    
    def run(self):
        try:
            import requests
            response = requests.post(
                "http://127.0.0.1:11434/api/generate",
                json={"model": self.model, "prompt": self.prompt, "stream": False},
                timeout=30
            )
            data = response.json()
            reply = data.get("response", "Pas de réponse")
        except Exception as e:
            reply = f"Erreur: {e}"
        self.finished.emit(reply)


class GaiaOpalWindow(QMainWindow):
    """Fenêtre principale Gaia-Opal Glass Pro avec tous les outils."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gaia-Opal v3 — Glass Pro")
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        
        self._build_ui()
        self._start_timers()
    
    def _build_ui(self):
        central = QWidget()
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # === SIDEBAR ===
        sidebar = QWidget()
        sidebar.setFixedWidth(240)
        sidebar.setStyleSheet("background: #111114; border-right: 1px solid #131315;")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(16, 20, 16, 16)
        sidebar_layout.setSpacing(8)
        
        # Logo
        header = QHBoxLayout()
        icon = QLabel("🔥")
        icon.setStyleSheet("font-size: 28px;")
        header.addWidget(icon)
        title_box = QVBoxLayout()
        title = QLabel("Gaia-Opal")
        title.setObjectName("title")
        title_box.addWidget(title)
        subtitle = QLabel("Console IA locale")
        subtitle.setObjectName("muted")
        title_box.addWidget(subtitle)
        header.addLayout(title_box)
        header.addStretch()
        sidebar_layout.addLayout(header)
        sidebar_layout.addSpacing(24)
        
        # Navigation
        self.nav_buttons = []
        for label in ["Accueil", "Chat", "Système", "Réseau", "Vision", "Sécurité"]:
            btn = SidebarButton(f"  {label}")
            btn.clicked.connect(lambda checked, l=label: self._on_nav(l))
            sidebar_layout.addWidget(btn)
            self.nav_buttons.append(btn)
        
        if self.nav_buttons:
            self.nav_buttons[0].setChecked(True)
        
        sidebar_layout.addStretch()
        
        config_btn = SidebarButton("  ⚙️  Configuration")
        sidebar_layout.addWidget(config_btn)
        layout.addWidget(sidebar)
        
        # === CENTER (StackedWidget) ===
        self.center_stack = QStackedWidget()
        
        # Page 0: Accueil
        self._build_page_accueil()
        # Page 1: Chat
        self._build_page_chat()
        # Page 2: Système
        self._build_page_systeme()
        # Page 3: Réseau
        self._build_page_reseau()
        # Page 4: Vision
        self._build_page_vision()
        # Page 5: Sécurité
        self._build_page_securite()
        
        layout.addWidget(self.center_stack, 1)
        
        # === RIGHT PANEL ===
        right_panel = QWidget()
        right_panel.setFixedWidth(300)
        right_panel.setStyleSheet("background: #111114; border-left: 1px solid #131315;")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(16, 20, 16, 16)
        right_layout.setSpacing(16)
        
        # État Live
        live_title = QLabel("ÉTAT LIVE")
        live_title.setStyleSheet("font-size: 12px; font-weight: 600; color: #a1a1aa; letter-spacing: 0.8px;")
        right_layout.addWidget(live_title)
        
        for icon, name, state, color in [
            ("●", "Ollama", "En ligne", "#34d399"),
            ("●", "Qdrant", "Actif", "#34d399"),
            ("●", "Mini-PC", "Hors ligne", "#f87171"),
            ("●", "Réseau", "Connecté", "#34d399"),
        ]:
            row = QHBoxLayout()
            icon_lbl = QLabel(icon)
            icon_lbl.setStyleSheet(f"color: {color};")
            row.addWidget(icon_lbl)
            name_lbl = QLabel(name)
            row.addWidget(name_lbl)
            row.addStretch()
            state_lbl = QLabel(state)
            state_lbl.setStyleSheet(f"color: {color}; font-size: 11px; font-weight: 600;")
            row.addWidget(state_lbl)
            right_layout.addLayout(row)
        
        # Modèles
        models_title = QLabel("MODÈLES IA")
        models_title.setStyleSheet("font-size: 12px; font-weight: 600; color: #a1a1aa; letter-spacing: 0.8px; margin-top: 16px;")
        right_layout.addWidget(models_title)
        
        for name, size in [("Qwen3 4B", "2.5 GB"), ("Qwen3 8B", "5.2 GB"), ("Qwen3 14B", "9.3 GB")]:
            row = QHBoxLayout()
            icon_lbl = QLabel("🧠")
            row.addWidget(icon_lbl)
            name_lbl = QLabel(name)
            row.addWidget(name_lbl)
            row.addStretch()
            size_lbl = QLabel(size)
            size_lbl.setStyleSheet("color: #71717a; font-size: 11px;")
            row.addWidget(size_lbl)
            right_layout.addLayout(row)
        
        right_layout.addStretch()
        layout.addWidget(right_panel)
    
    def _build_page_accueil(self):
        """Page Accueil: Chat + Métriques + Santé."""
        page = QWidget()
        page.setStyleSheet("background: #0f1012;")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)
        
        # Header
        header = QHBoxLayout()
        welcome_box = QVBoxLayout()
        welcome = QLabel("Bienvenue 👋")
        welcome.setObjectName("title")
        welcome_box.addWidget(welcome)
        welcome_sub = QLabel("Votre assistant IA local est prêt.")
        welcome_sub.setStyleSheet("color: #a1a1aa; font-size: 14px;")
        welcome_box.addWidget(welcome_sub)
        header.addLayout(welcome_box)
        header.addStretch()
        status = QLabel("● En ligne")
        status.setStyleSheet("color: #34d399; font-weight: 600;")
        header.addWidget(status)
        layout.addLayout(header)
        
        # Métriques
        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(16)
        self.cpu_metric = MetricCard("⚡", "CPU", "23%", "#34d399")
        self.ram_metric = MetricCard("🧠", "RAM", "45%", "#fbbf24")
        self.gpu_metric = MetricCard("🎮", "GPU", "12%", "#f87171")
        self.disk_metric = MetricCard("💾", "Disque", "67%", "#60a5fa")
        metrics_layout.addWidget(self.cpu_metric)
        metrics_layout.addWidget(self.ram_metric)
        metrics_layout.addWidget(self.gpu_metric)
        metrics_layout.addWidget(self.disk_metric)
        layout.addLayout(metrics_layout)
        
        # Chat card
        chat_card = QFrame()
        chat_card.setObjectName("cardAccent")
        chat_card.setMinimumHeight(300)
        chat_layout = QVBoxLayout(chat_card)
        chat_layout.setContentsMargins(24, 24, 24, 24)
        
        chat_title = QLabel("💬 Chat IA")
        chat_title.setObjectName("title")
        chat_layout.addWidget(chat_title)
        
        chat_sub = QLabel("Commencez une conversation avec votre assistant local.")
        chat_sub.setStyleSheet("color: #a1a1aa; font-size: 13px;")
        chat_layout.addWidget(chat_sub)
        
        self.chat_area = QTextEdit()
        self.chat_area.setReadOnly(True)
        self.chat_area.setMinimumHeight(150)
        self.chat_area.setPlaceholderText("Les messages apparaîtront ici...")
        chat_layout.addWidget(self.chat_area)
        
        input_row = QHBoxLayout()
        self.chat_input = QLineEdit()
        self.chat_input.setPlaceholderText("Tapez votre message...")
        self.chat_input.setMinimumHeight(44)
        self.chat_input.returnPressed.connect(self._send_chat)
        input_row.addWidget(self.chat_input)
        
        send_btn = QPushButton("➤")
        send_btn.setObjectName("accentButton")
        send_btn.setFixedSize(44, 44)
        send_btn.clicked.connect(self._send_chat)
        input_row.addWidget(send_btn)
        chat_layout.addLayout(input_row)
        
        layout.addWidget(chat_card, 1)
        self.center_stack.addWidget(page)
    
    def _build_page_chat(self):
        """Page Chat: Chat IA + Historique."""
        page = QWidget()
        page.setStyleSheet("background: #101214;")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)
        
        # Header
        header = QHBoxLayout()
        title = QLabel("💬 Chat")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)
        
        # Historique
        history_card = QFrame()
        history_card.setObjectName("card")
        history_layout = QVBoxLayout(history_card)
        history_layout.setContentsMargins(16, 16, 16, 16)
        
        history_title = QLabel("Historique")
        history_title.setStyleSheet("font-size: 14px; font-weight: 600;")
        history_layout.addWidget(history_title)
        
        self.chat_history = QTextEdit()
        self.chat_history.setReadOnly(True)
        self.chat_history.setMaximumHeight(100)
        self.chat_history.setPlaceholderText("Aucun historique...")
        history_layout.addWidget(self.chat_history)
        
        layout.addWidget(history_card)
        
        # Chat principal
        chat_card = QFrame()
        chat_card.setObjectName("cardAccent")
        chat_layout = QVBoxLayout(chat_card)
        chat_layout.setContentsMargins(24, 24, 24, 24)
        
        self.chat_area_main = QTextEdit()
        self.chat_area_main.setReadOnly(True)
        self.chat_area_main.setMinimumHeight(200)
        self.chat_area_main.setPlaceholderText("Les messages apparaîtront ici...")
        chat_layout.addWidget(self.chat_area_main)
        
        input_row = QHBoxLayout()
        self.chat_input_main = QLineEdit()
        self.chat_input_main.setPlaceholderText("Tapez votre message...")
        self.chat_input_main.setMinimumHeight(44)
        self.chat_input_main.returnPressed.connect(self._send_chat_main)
        input_row.addWidget(self.chat_input_main)
        
        send_btn = QPushButton("➤")
        send_btn.setObjectName("accentButton")
        send_btn.setFixedSize(44, 44)
        send_btn.clicked.connect(self._send_chat_main)
        input_row.addWidget(send_btn)
        chat_layout.addLayout(input_row)
        
        layout.addWidget(chat_card, 1)
        self.center_stack.addWidget(page)
    
    def _build_page_systeme(self):
        """Page Système: CPU, RAM, GPU, Disque, Santé, Logs."""
        page = QWidget()
        page.setStyleSheet("background: #121014;")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)
        
        # Header
        header = QHBoxLayout()
        title = QLabel("💻 Système")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)
        
        # Métriques détaillées
        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(16)
        metrics_layout.addWidget(MetricCard("⚡", "CPU", "23%", "#34d399"))
        metrics_layout.addWidget(MetricCard("🧠", "RAM", "45%", "#fbbf24"))
        metrics_layout.addWidget(MetricCard("🎮", "GPU", "12%", "#f87171"))
        metrics_layout.addWidget(MetricCard("💾", "Disque", "67%", "#60a5fa"))
        layout.addLayout(metrics_layout)
        
        # Onglets système
        tabs = QTabWidget()
        
        # Tab Santé
        tab_sante = QWidget()
        sante_layout = QVBoxLayout(tab_sante)
        sante_layout.setContentsMargins(16, 16, 16, 16)
        
        sante_info = QTextEdit()
        sante_info.setReadOnly(True)
        sante_info.setPlaceholderText("État de santé du système...")
        sante_layout.addWidget(sante_info)
        
        tabs.addTab(tab_sante, "Santé")
        
        # Tab Logs
        tab_logs = QWidget()
        logs_layout = QVBoxLayout(tab_logs)
        logs_layout.setContentsMargins(16, 16, 16, 16)
        
        self.logs_area = QTextEdit()
        self.logs_area.setReadOnly(True)
        self.logs_area.setPlaceholderText("Logs système...")
        logs_layout.addWidget(self.logs_area)
        
        tabs.addTab(tab_logs, "Logs")
        
        layout.addWidget(tabs, 1)
        self.center_stack.addWidget(page)
    
    def _build_page_reseau(self):
        """Page Réseau: Wi-Fi, Bluetooth, USB, RJ45, Scan."""
        page = QWidget()
        page.setStyleSheet("background: #141210;")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)
        
        # Header
        header = QHBoxLayout()
        title = QLabel("📶 Réseau")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)
        
        # État connexions
        net_card = QFrame()
        net_card.setObjectName("card")
        net_layout = QVBoxLayout(net_card)
        net_layout.setContentsMargins(16, 16, 16, 16)
        
        for name, state, color in [
            ("Wi-Fi", "Connecté", "#34d399"),
            ("Bluetooth", "Prêt", "#34d399"),
            ("USB", "3 caméras", "#34d399"),
            ("RJ45", "Partiel", "#fbbf24"),
        ]:
            row = QHBoxLayout()
            dot = QLabel("●")
            dot.setStyleSheet(f"color: {color};")
            row.addWidget(dot)
            row.addWidget(QLabel(name))
            row.addStretch()
            state_lbl = QLabel(state)
            state_lbl.setStyleSheet(f"color: {color};")
            row.addWidget(state_lbl)
            net_layout.addLayout(row)
        
        layout.addWidget(net_card)
        
        # Scan réseau
        scan_card = QFrame()
        scan_card.setObjectName("card")
        scan_layout = QVBoxLayout(scan_card)
        scan_layout.setContentsMargins(16, 16, 16, 16)
        
        scan_title = QLabel("Scan réseau")
        scan_title.setStyleSheet("font-size: 14px; font-weight: 600;")
        scan_layout.addWidget(scan_title)
        
        scan_btn = QPushButton("🔍 Lancer un scan")
        scan_btn.setObjectName("accentButton")
        scan_btn.clicked.connect(self._scan_reseau)
        scan_layout.addWidget(scan_btn)
        
        self.scan_results = QTextEdit()
        self.scan_results.setReadOnly(True)
        self.scan_results.setPlaceholderText("Résultats du scan...")
        scan_layout.addWidget(self.scan_results)
        
        layout.addWidget(scan_card, 1)
        self.center_stack.addWidget(page)
    
    def _build_page_vision(self):
        """Page Vision: Caméra, Micro, Détection."""
        page = QWidget()
        page.setStyleSheet("background: #101412;")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)
        
        # Header
        header = QHBoxLayout()
        title = QLabel("🎤 Vision")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)
        
        # Caméra
        cam_card = QFrame()
        cam_card.setObjectName("card")
        cam_layout = QVBoxLayout(cam_card)
        cam_layout.setContentsMargins(16, 16, 16, 16)
        
        cam_title = QLabel("Caméra")
        cam_title.setStyleSheet("font-size: 14px; font-weight: 600;")
        cam_layout.addWidget(cam_title)
        
        cam_status = QLabel("● Caméra détectée: UVC HD Camera")
        cam_status.setStyleSheet("color: #34d399;")
        cam_layout.addWidget(cam_status)
        
        layout.addWidget(cam_card)
        
        # Micro
        mic_card = QFrame()
        mic_card.setObjectName("card")
        mic_layout = QVBoxLayout(mic_card)
        mic_layout.setContentsMargins(16, 16, 16, 16)
        
        mic_title = QLabel("Micro")
        mic_title.setStyleSheet("font-size: 14px; font-weight: 600;")
        mic_layout.addWidget(mic_title)
        
        mic_status = QLabel("● Micro détecté")
        mic_status.setStyleSheet("color: #34d399;")
        mic_layout.addWidget(mic_status)
        
        layout.addWidget(mic_card)
        
        # Détection
        detect_card = QFrame()
        detect_card.setObjectName("card")
        detect_layout = QVBoxLayout(detect_card)
        detect_layout.setContentsMargins(16, 16, 16, 16)
        
        detect_title = QLabel("Détection")
        detect_title.setStyleSheet("font-size: 14px; font-weight: 600;")
        detect_layout.addWidget(detect_title)
        
        detect_btn = QPushButton("👁 Activer la détection")
        detect_btn.setObjectName("accentButton")
        detect_layout.addWidget(detect_btn)
        
        layout.addWidget(detect_card)
        layout.addStretch()
        self.center_stack.addWidget(page)
    
    def _build_page_securite(self):
        """Page Sécurité: Pare-feu, Audit, Logs."""
        page = QWidget()
        page.setStyleSheet("background: #141010;")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)
        
        # Header
        header = QHBoxLayout()
        title = QLabel("🔒 Sécurité")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)
        
        # Pare-feu
        fw_card = QFrame()
        fw_card.setObjectName("card")
        fw_layout = QVBoxLayout(fw_card)
        fw_layout.setContentsMargins(16, 16, 16, 16)
        
        fw_title = QLabel("Pare-feu")
        fw_title.setStyleSheet("font-size: 14px; font-weight: 600;")
        fw_layout.addWidget(fw_title)
        
        fw_status = QLabel("● Pare-feu actif")
        fw_status.setStyleSheet("color: #34d399;")
        fw_layout.addWidget(fw_status)
        
        layout.addWidget(fw_card)
        
        # Audit
        audit_card = QFrame()
        audit_card.setObjectName("card")
        audit_layout = QVBoxLayout(audit_card)
        audit_layout.setContentsMargins(16, 16, 16, 16)
        
        audit_title = QLabel("Audit")
        audit_title.setStyleSheet("font-size: 14px; font-weight: 600;")
        audit_layout.addWidget(audit_title)
        
        audit_btn = QPushButton("🔍 Lancer un audit")
        audit_btn.setObjectName("accentButton")
        audit_btn.clicked.connect(self._lancer_audit)
        audit_layout.addWidget(audit_btn)
        
        self.audit_results = QTextEdit()
        self.audit_results.setReadOnly(True)
        self.audit_results.setPlaceholderText("Résultats de l'audit...")
        audit_layout.addWidget(self.audit_results)
        
        layout.addWidget(audit_card, 1)
        self.center_stack.addWidget(page)
    
    def _start_timers(self):
        """Démarre les timers de mise à jour."""
        import random
        self.metrics_timer = QTimer(self)
        self.metrics_timer.timeout.connect(self._update_metrics)
        self.metrics_timer.start(3000)
    
    def _update_metrics(self):
        """Met à jour les métriques système (simulation)."""
        import random
        self.cpu_metric.setValue(random.randint(10, 40))
        self.ram_metric.setValue(random.randint(30, 60))
        self.gpu_metric.setValue(random.randint(5, 25))
        self.disk_metric.setValue(random.randint(60, 75))
    
    def _on_nav(self, label):
        """Gère le clic sur un bouton de navigation."""
        for btn in self.nav_buttons:
            btn.setChecked(False)
        sender = self.sender()
        if sender in self.nav_buttons:
            sender.setChecked(True)
        
        pages = {
            "Accueil": 0,
            "Chat": 1,
            "Système": 2,
            "Réseau": 3,
            "Vision": 4,
            "Sécurité": 5,
        }
        idx = pages.get(label, 0)
        self.center_stack.setCurrentIndex(idx)
        self.statusBar().showMessage(f"Navigation: {label}")
    
    def _send_chat(self):
        """Envoie un message dans le chat (page Accueil)."""
        text = self.chat_input.text().strip()
        if not text:
            return
        
        self.chat_area.append(f"<div style='color: #fafafa; margin-bottom: 8px;'><b>Vous:</b> {text}</div>")
        self.chat_input.clear()
        self.chat_area.append(f"<div style='color: #d4956a; margin-bottom: 16px;'><b>Gaia:</b> <i>Chargement...</i></div>")
        
        scrollbar = self.chat_area.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
        
        self.ollama_thread = OllamaThread(text)
        self.ollama_thread.finished.connect(self._update_chat_reply)
        self.ollama_thread.start()
    
    def _update_chat_reply(self, reply):
        """Met à jour la réponse du chat (page Accueil)."""
        self.chat_area.setHtml(self.chat_area.toHtml().replace("<i>Chargement...</i>", reply))
        scrollbar = self.chat_area.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def _send_chat_main(self):
        """Envoie un message dans le chat (page Chat)."""
        text = self.chat_input_main.text().strip()
        if not text:
            return
        
        self.chat_area_main.append(f"<div style='color: #fafafa; margin-bottom: 8px;'><b>Vous:</b> {text}</div>")
        self.chat_input_main.clear()
        self.chat_area_main.append(f"<div style='color: #d4956a; margin-bottom: 16px;'><b>Gaia:</b> <i>Chargement...</i></div>")
        
        scrollbar = self.chat_area_main.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
        
        self.ollama_thread_main = OllamaThread(text)
        self.ollama_thread_main.finished.connect(self._update_chat_main_reply)
        self.ollama_thread_main.start()
    
    def _update_chat_main_reply(self, reply):
        """Met à jour la réponse du chat (page Chat)."""
        self.chat_area_main.setHtml(self.chat_area_main.toHtml().replace("<i>Chargement...</i>", reply))
        scrollbar = self.chat_area_main.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def _scan_reseau(self):
        """Lance un scan réseau (simulation)."""
        self.scan_results.append("🔍 Scan en cours...\n")
        self.scan_results.append("📡 Wi-Fi: Connecté\n")
        self.scan_results.append("📡 Bluetooth: Prêt\n")
        self.scan_results.append("🔌 USB: 3 caméras détectées\n")
        self.scan_results.append("🌐 RJ45: Partiel\n")
    
    def _lancer_audit(self):
        """Lance un audit de sécurité (simulation)."""
        self.audit_results.append("🔍 Audit en cours...\n")
        self.audit_results.append("✅ Pare-feu: Actif\n")
        self.audit_results.append("✅ Mises à jour: À jour\n")
        self.audit_results.append("⚠️ Mots de passe: Faibles\n")


def main():
    """Point d'entrée principal."""
    os.environ.setdefault('QT_QPA_PLATFORM', 'windows')
    app = QApplication(sys.argv)
    apply_theme_opal(app, 'Glass Pro')
    window = GaiaOpalWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
