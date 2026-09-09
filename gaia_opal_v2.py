"""Gaia-Opal v2 — Interface Glass Pro (version clean).

Basé sur le mockup validé par l'utilisateur.
Thème : Noir profond / Cuivre / Lato
"""
import os
import sys
import bootstrap
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QFrame, QLineEdit, QTextEdit, QScrollArea,
    QProgressBar, QSplitter, QStackedWidget
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QPalette, QColor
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
        
        self._value = 0
        self.setValue(int(value.replace('%', '')))
    
    def setValue(self, value):
        self._value = value
        self.value_lbl.setText(f"{value}%")
        self.bar.setValue(value)


class GaiaOpalWindow(QMainWindow):
    """Fenêtre principale Gaia-Opal Glass Pro."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gaia-Opal v2 — Glass Pro")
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
        
        # === CENTER (StackedWidget pour changer de page) ===
        self.center_stack = QStackedWidget()
        
        # Page Accueil
        self.page_accueil = QWidget()
        self.page_accueil.setStyleSheet("background: #0f1012;")
        accueil_layout = QVBoxLayout(self.page_accueil)
        accueil_layout.setContentsMargins(24, 24, 24, 24)
        accueil_layout.setSpacing(20)
        
        header_main = QHBoxLayout()
        welcome_box = QVBoxLayout()
        welcome = QLabel("Bienvenue 👋")
        welcome.setObjectName("title")
        welcome_box.addWidget(welcome)
        welcome_sub = QLabel("Votre assistant IA local est prêt.")
        welcome_sub.setStyleSheet("color: #a1a1aa; font-size: 14px;")
        welcome_box.addWidget(welcome_sub)
        header_main.addLayout(welcome_box)
        header_main.addStretch()
        status = QLabel("● En ligne")
        status.setStyleSheet("color: #34d399; font-weight: 600;")
        header_main.addWidget(status)
        accueil_layout.addLayout(header_main)
        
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
        accueil_layout.addLayout(metrics_layout)
        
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
        accueil_layout.addWidget(chat_card, 1)
        self.center_stack.addWidget(self.page_accueil)
        
        # Page Chat
        self.page_chat = QWidget()
        self.page_chat.setStyleSheet("background: #101214;")
        chat_page_layout = QVBoxLayout(self.page_chat)
        chat_page_layout.setContentsMargins(24, 24, 24, 24)
        chat_header = QLabel("💬 Chat")
        chat_header.setObjectName("title")
        chat_page_layout.addWidget(chat_header)
        chat_desc = QLabel("Conversation avec votre assistant IA.")
        chat_desc.setStyleSheet("color: #a1a1aa; font-size: 14px;")
        chat_page_layout.addWidget(chat_desc)
        self.chat_area_main = QTextEdit()
        self.chat_area_main.setReadOnly(True)
        self.chat_area_main.setPlaceholderText("Les messages apparaîtront ici...")
        chat_page_layout.addWidget(self.chat_area_main, 1)
        chat_input_row = QHBoxLayout()
        self.chat_input_main = QLineEdit()
        self.chat_input_main.setPlaceholderText("Tapez votre message...")
        self.chat_input_main.setMinimumHeight(44)
        self.chat_input_main.returnPressed.connect(self._send_chat_main)
        chat_input_row.addWidget(self.chat_input_main)
        send_btn_main = QPushButton("➤")
        send_btn_main.setObjectName("accentButton")
        send_btn_main.setFixedSize(44, 44)
        send_btn_main.clicked.connect(self._send_chat_main)
        chat_input_row.addWidget(send_btn_main)
        chat_page_layout.addLayout(chat_input_row)
        self.center_stack.addWidget(self.page_chat)
        
        # Page Système
        self.page_systeme = QWidget()
        self.page_systeme.setStyleSheet("background: #121014;")
        sys_layout = QVBoxLayout(self.page_systeme)
        sys_layout.setContentsMargins(24, 24, 24, 24)
        sys_header = QLabel("💻 Système")
        sys_header.setObjectName("title")
        sys_layout.addWidget(sys_header)
        sys_desc = QLabel("État du système et ressources.")
        sys_desc.setStyleSheet("color: #a1a1aa; font-size: 14px;")
        sys_layout.addWidget(sys_desc)
        sys_metrics = QHBoxLayout()
        sys_metrics.setSpacing(16)
        sys_metrics.addWidget(MetricCard("⚡", "CPU", "23%", "#34d399"))
        sys_metrics.addWidget(MetricCard("🧠", "RAM", "45%", "#fbbf24"))
        sys_metrics.addWidget(MetricCard("🎮", "GPU", "12%", "#f87171"))
        sys_metrics.addWidget(MetricCard("💾", "Disque", "67%", "#60a5fa"))
        sys_layout.addLayout(sys_metrics)
        sys_layout.addStretch()
        self.center_stack.addWidget(self.page_systeme)
        
        # Page Réseau
        self.page_reseau = QWidget()
        self.page_reseau.setStyleSheet("background: #141210;")
        net_layout = QVBoxLayout(self.page_reseau)
        net_layout.setContentsMargins(24, 24, 24, 24)
        net_header = QLabel("📶 Réseau")
        net_header.setObjectName("title")
        net_layout.addWidget(net_header)
        net_desc = QLabel("État des connexions réseau.")
        net_desc.setStyleSheet("color: #a1a1aa; font-size: 14px;")
        net_layout.addWidget(net_desc)
        net_info = QFrame()
        net_info.setObjectName("card")
        net_info_layout = QVBoxLayout(net_info)
        net_info_layout.setContentsMargins(16, 16, 16, 16)
        for name, state, color in [("Wi-Fi", "Connecté", "#34d399"), ("Bluetooth", "Prêt", "#34d399"), ("USB", "3 caméras", "#34d399"), ("RJ45", "Partiel", "#fbbf24")]:
            row = QHBoxLayout()
            dot = QLabel("●")
            dot.setStyleSheet(f"color: {color};")
            row.addWidget(dot)
            row.addWidget(QLabel(name))
            row.addStretch()
            state_lbl = QLabel(state)
            state_lbl.setStyleSheet(f"color: {color};")
            row.addWidget(state_lbl)
            net_info_layout.addLayout(row)
        net_layout.addWidget(net_info)
        net_layout.addStretch()
        self.center_stack.addWidget(self.page_reseau)
        
        # Page Vision
        self.page_vision = QWidget()
        self.page_vision.setStyleSheet("background: #101412;")
        vis_layout = QVBoxLayout(self.page_vision)
        vis_layout.setContentsMargins(24, 24, 24, 24)
        vis_header = QLabel("🎤 Vision")
        vis_header.setObjectName("title")
        vis_layout.addWidget(vis_header)
        vis_desc = QLabel("Caméra et micro.")
        vis_desc.setStyleSheet("color: #a1a1aa; font-size: 14px;")
        vis_layout.addWidget(vis_desc)
        vis_layout.addStretch()
        self.center_stack.addWidget(self.page_vision)
        
        # Page Sécurité
        self.page_securite = QWidget()
        self.page_securite.setStyleSheet("background: #141010;")
        sec_layout = QVBoxLayout(self.page_securite)
        sec_layout.setContentsMargins(24, 24, 24, 24)
        sec_header = QLabel("🔒 Sécurité")
        sec_header.setObjectName("title")
        sec_layout.addWidget(sec_header)
        sec_desc = QLabel("État de la sécurité.")
        sec_desc.setStyleSheet("color: #a1a1aa; font-size: 14px;")
        sec_layout.addWidget(sec_desc)
        sec_layout.addStretch()
        self.center_stack.addWidget(self.page_securite)
        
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
        """Gère le clic sur un bouton de navigation — change la page du centre."""
        for btn in self.nav_buttons:
            btn.setChecked(False)
        sender = self.sender()
        if sender in self.nav_buttons:
            sender.setChecked(True)
        
        # Mapping label → index de page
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
        """Envoie un message dans le chat (page Accueil) — connecté à Ollama."""
        text = self.chat_input.text().strip()
        if not text:
            return
        
        self.chat_area.append(f"<div style='color: #fafafa; margin-bottom: 8px;'><b>Vous:</b> {text}</div>")
        self.chat_input.clear()
        self.chat_area.append(f"<div style='color: #d4956a; margin-bottom: 16px;'><b>Gaia:</b> <i>Chargement...</i></div>")
        
        scrollbar = self.chat_area.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
        
        # Appel Ollama dans un thread
        import threading
        def call_ollama():
            try:
                import requests
                response = requests.post(
                    "http://127.0.0.1:11434/api/generate",
                    json={"model": "qwen3:4b", "prompt": text, "stream": False},
                    timeout=30
                )
                data = response.json()
                reply = data.get("response", "Pas de réponse")
            except Exception as e:
                reply = f"Erreur: {e}"
            
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(0, lambda: self._update_chat_reply(reply))
        
        threading.Thread(target=call_ollama, daemon=True).start()
    
    def _update_chat_reply(self, reply):
        """Met à jour la réponse du chat (page Accueil)."""
        self.chat_area.setHtml(self.chat_area.toHtml().replace("<i>Chargement...</i>", reply))
        scrollbar = self.chat_area.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def _send_chat_main(self):
        """Envoie un message dans le chat (page Chat) — connecté à Ollama."""
        text = self.chat_input_main.text().strip()
        if not text:
            return
        
        self.chat_area_main.append(f"<div style='color: #fafafa; margin-bottom: 8px;'><b>Vous:</b> {text}</div>")
        self.chat_input_main.clear()
        self.chat_area_main.append(f"<div style='color: #d4956a; margin-bottom: 16px;'><b>Gaia:</b> <i>Chargement...</i></div>")
        
        scrollbar = self.chat_area_main.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
        
        # Appel Ollama dans un thread
        import threading
        def call_ollama():
            try:
                import requests
                response = requests.post(
                    "http://127.0.0.1:11434/api/generate",
                    json={"model": "qwen3:4b", "prompt": text, "stream": False},
                    timeout=30
                )
                data = response.json()
                reply = data.get("response", "Pas de réponse")
            except Exception as e:
                reply = f"Erreur: {e}"
            
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(0, lambda: self._update_chat_main_reply(reply))
        
        threading.Thread(target=call_ollama, daemon=True).start()
    
    def _update_chat_main_reply(self, reply):
        """Met à jour la réponse du chat (page Chat)."""
        self.chat_area_main.setHtml(self.chat_area_main.toHtml().replace("<i>Chargement...</i>", reply))
        scrollbar = self.chat_area_main.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())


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
