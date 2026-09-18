"""Gaia-Opal — Interface desktop native pour Gaia-OS.

Thème Premium Cuivre/Noir avec glassmorphism et animations.
"""
import bootstrap  # premier import — sys.path repo/core/modules
import sys, os, json, time
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QStackedWidget, QFrame, QListWidget,
    QListWidgetItem, QSplitter, QSizePolicy, QMenu, QSystemTrayIcon,
    QMessageBox, QLineEdit, QTextEdit, QProgressBar, QSlider,
    QComboBox, QTabWidget, QCheckBox, QRadioButton, QSpinBox,
    QDoubleSpinBox, QGroupBox, QStatusBar, QToolBar, QDockWidget
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QSize
from PyQt6.QtGui import (
    QIcon, QFont, QPalette, QColor, QPainter, QPixmap, QAction,
    QKeySequence, QShortcut
)

from apps.registry import (
    AppSpec, build_panel, dynamic_apps, expert_nav_groups, get_app,
    list_apps, panel_index, panel_order, register_app, set_panel_order,
    unregister_app,
)
from core.ui_mode import MODE_EXPERT, MODE_NOVICE, get_ui_mode, set_ui_mode
from core.gaia_common import GAIA_BASE, GAIA_VERSION, cfg
from core.logger import setup_logging, get_logger
from core.exceptions import install as install_anti_crash
from core.exceptions import report_exception, run_async, safe_reload
from core.defect_log import install_defect_hook, log_defect
from core.interaction_observer import (
    boot_stage, panel_switch, nav_sub_tab, tool_call, defect, summarize,
)
install_defect_hook()

# ─── Thème Premium ────────────────────────────────────────────────────────────

from ui.premium import apply_premium_theme, COLORS, PREMIUM_QSS, get_color, get_qcolor

from ui.expert_shell import GaiaExpertShell
from ui.themes import (
    THEMES, THEME_NAMES, THEME_DEFAULT, apply_theme_opal, get_t, set_theme,
)
from ui.theme import access_qss, set_font_zoom

try:
    from kernel.node import portable_ping
except ImportError:
    import platform
    import subprocess

    def portable_ping(ip: str, timeout: float = 2.0) -> bool:
        system = platform.system().lower()
        try:
            if system == "windows":
                cmd = ["ping", "-n", "1", "-w", str(int(timeout * 1000)), ip]
            else:
                cmd = ["ping", "-c", "1", "-W", str(max(1, int(timeout))), ip]
            result = subprocess.run(
                cmd, capture_output=True, encoding="utf-8", errors="replace", text=True, timeout=timeout + 1,
            )
            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
            return False

HERE = Path(__file__).resolve().parent


def current_theme():
    """Retourne le nom du thème actif."""
    try:
        from ui.themes import _current_theme_name
        return _current_theme_name
    except Exception:
        return THEME_DEFAULT


# ===================================================================
# 2) WIDGETS DE BASE
# ===================================================================

class SidebarButton(QPushButton):
    """Bouton de navigation dans la sidebar."""
    def __init__(self, icon_text, label, parent=None):
        super().__init__(parent)
        self.setText(f"{icon_text}  {label}")
        self.setCheckable(True)
        self.setMinimumHeight(40)
        self.setCursor(Qt.CursorShape.PointingHandCursor)


class PremiumButton(QPushButton):
    """Bouton style premium avec gradient."""
    def __init__(self, text, parent=None, accent=False):
        super().__init__(text, parent)
        self._accent = accent
        self.setMinimumHeight(40)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        if accent:
            self.setObjectName("accentButton")
        else:
            self.setObjectName("iconButton")


class MetricCard(QFrame):
    """Carte métrique premium."""
    def __init__(self, icon, label, value="--", parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setMinimumHeight(100)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        
        header = QHBoxLayout()
        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet(f"font-size: 20px;")
        header.addWidget(icon_lbl)
        header.addStretch()
        self.value_lbl = QLabel(value)
        self.value_lbl.setObjectName("metricValue")
        header.addWidget(self.value_lbl)
        layout.addLayout(header)
        
        self.name_lbl = QLabel(label)
        self.name_lbl.setObjectName("muted")
        layout.addWidget(self.name_lbl)
        
        # Barre de progression
        self.bar = QFrame()
        self.bar.setFixedHeight(4)
        self.bar.setStyleSheet(f"background: {get_color('border')}; border-radius: 2px;")
        layout.addWidget(self.bar)
        
        self._value = 0
    
    def set_value(self, value: int):
        """Met à jour la valeur (0-100)."""
        self._value = value
        self.value_lbl.setText(f"{value}%")
        # Mise à jour de la barre
        if value > 80:
            color = get_color("err")
        elif value > 60:
            color = get_color("warn")
        else:
            color = get_color("ok")
        self.bar.setStyleSheet(
            f"background: {get_color('border')}; border-radius: 2px;"
        )
        # Animation simple via stylesheet
        self.bar.setMinimumWidth(int(self.width() * value / 100))


# ===================================================================
# 3) FENÊTRE PRINCIPALE
# ===================================================================

class GaiaOpalWindow(QMainWindow):
    """Fenêtre principale Gaia-Opal avec thème premium."""
    
    skin_changed = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"Gaia-Opal v{GAIA_VERSION}")
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        
        # Appliquer le thème premium
        self._apply_premium_theme()
        
        # Construire l'interface
        self._build_ui()
        
        # Démarrer les timers
        self._start_timers()
        
        boot_stage("main_window_built")
    
    def _apply_premium_theme(self):
        """Applique le thème premium à l'application."""
        app = QApplication.instance()
        
        # Font
        font = QFont("Inter", 10)
        font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
        app.setFont(font)
        
        # QSS
        app.setStyleSheet(PREMIUM_QSS)
        
        # Palette
        palette = QPalette()
        palette.setColor(QPalette.ColorRole.Window, QColor(COLORS["bg"]))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(COLORS["ink"]))
        palette.setColor(QPalette.ColorRole.Base, QColor(COLORS["bg_elevated"]))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(COLORS["panel"]))
        palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(COLORS["panel"]))
        palette.setColor(QPalette.ColorRole.ToolTipText, QColor(COLORS["ink"]))
        palette.setColor(QPalette.ColorRole.Text, QColor(COLORS["ink"]))
        palette.setColor(QPalette.ColorRole.Button, QColor(COLORS["panel"]))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor(COLORS["ink"]))
        palette.setColor(QPalette.ColorRole.BrightText, QColor(COLORS["accent"]))
        palette.setColor(QPalette.ColorRole.Link, QColor(COLORS["accent"]))
        palette.setColor(QPalette.ColorRole.Highlight, QColor(COLORS["accent"]))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#ffffff"))
        app.setPalette(palette)
    
    def _build_ui(self):
        """Construit l'interface principale."""
        central = QWidget()
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)
        
        # Layout principal horizontal : sidebar + contenu + colonne droite
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar gauche
        self.sidebar = self._build_sidebar()
        main_layout.addWidget(self.sidebar)
        
        # Zone centrale
        self.center = self._build_center()
        main_layout.addWidget(self.center, 1)
        
        # Colonne droite
        self.right_panel = self._build_right_panel()
        main_layout.addWidget(self.right_panel)
    
    def _build_sidebar(self) -> QWidget:
        """Construit la sidebar de navigation."""
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(240)
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(16, 20, 16, 16)
        layout.setSpacing(8)
        
        # Logo
        header = QHBoxLayout()
        icon = QLabel("🔥")
        icon.setStyleSheet(f"font-size: 28px;")
        header.addWidget(icon)
        
        title_layout = QVBoxLayout()
        title = QLabel("Gaia-Opal")
        title.setObjectName("title")
        title_layout.addWidget(title)
        subtitle = QLabel("Console IA locale")
        subtitle.setObjectName("muted")
        title_layout.addWidget(subtitle)
        header.addLayout(title_layout)
        header.addStretch()
        layout.addLayout(header)
        
        layout.addSpacing(24)
        
        # Navigation
        self.nav_buttons = []
        nav_items = [
            ("🏠", "Accueil"),
            ("💬", "Chat"),
            ("💻", "Système"),
            ("📶", "Réseau"),
            ("🎤", "Vision"),
            ("🔒", "Sécurité"),
        ]
        
        for icon, label in nav_items:
            btn = SidebarButton(icon, label)
            btn.clicked.connect(lambda checked, l=label: self._on_nav_clicked(l))
            layout.addWidget(btn)
            self.nav_buttons.append(btn)
        
        # Premier bouton actif
        if self.nav_buttons:
            self.nav_buttons[0].setChecked(True)
        
        layout.addStretch()
        
        # Bouton config en bas
        config_btn = PremiumButton("⚙️  Configuration")
        config_btn.clicked.connect(lambda: self._on_nav_clicked("Config"))
        layout.addWidget(config_btn)
        
        return sidebar
    
    def _build_center(self) -> QWidget:
        """Construit la zone centrale."""
        center = QWidget()
        center.setObjectName("centerArea")
        
        layout = QVBoxLayout(center)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)
        
        # Header avec stats
        header = QHBoxLayout()
        header_layout = QVBoxLayout()
        welcome = QLabel("Bienvenue 👋")
        welcome.setObjectName("title")
        header_layout.addWidget(welcome)
        subtitle = QLabel("Votre assistant IA local est prêt.")
        subtitle.setObjectName("subtitle")
        header_layout.addWidget(subtitle)
        header.addLayout(header_layout)
        header.addStretch()
        
        # Status en ligne
        status = QLabel("● En ligne")
        status.setObjectName("statusOnline")
        status.setStyleSheet(f"color: {get_color('ok')}; font-weight: 600;")
        header.addWidget(status)
        layout.addLayout(header)
        
        # Métriques
        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(16)
        
        self.cpu_metric = MetricCard("⚡", "CPU", "23%")
        self.ram_metric = MetricCard("🧠", "RAM", "45%")
        self.gpu_metric = MetricCard("🎮", "GPU", "12%")
        self.disk_metric = MetricCard("💾", "Disque", "67%")
        
        metrics_layout.addWidget(self.cpu_metric)
        metrics_layout.addWidget(self.ram_metric)
        metrics_layout.addWidget(self.gpu_metric)
        metrics_layout.addWidget(self.disk_metric)
        layout.addLayout(metrics_layout)
        
        # Carte principale
        main_card = QFrame()
        main_card.setObjectName("cardAccent")
        main_card.setMinimumHeight(300)
        card_layout = QVBoxLayout(main_card)
        card_layout.setContentsMargins(24, 24, 24, 24)
        
        card_title = QLabel("💬 Chat IA")
        card_title.setObjectName("title")
        card_layout.addWidget(card_title)
        
        card_subtitle = QLabel("Commencez une conversation avec votre assistant local.")
        card_subtitle.setObjectName("subtitle")
        card_layout.addWidget(card_subtitle)
        
        # Zone de chat simple
        self.chat_area = QTextEdit()
        self.chat_area.setReadOnly(True)
        self.chat_area.setMinimumHeight(150)
        self.chat_area.setPlaceholderText("Les messages apparaîtront ici...")
        card_layout.addWidget(self.chat_area)
        
        # Input
        input_row = QHBoxLayout()
        self.chat_input = QLineEdit()
        self.chat_input.setPlaceholderText("Tapez votre message...")
        self.chat_input.returnPressed.connect(self._send_chat)
        input_row.addWidget(self.chat_input)
        
        send_btn = PremiumButton("➤", accent=True)
        send_btn.setFixedSize(44, 44)
        send_btn.clicked.connect(self._send_chat)
        input_row.addWidget(send_btn)
        card_layout.addLayout(input_row)
        
        layout.addWidget(main_card, 1)
        
        return center
    
    def _build_right_panel(self) -> QWidget:
        """Construit la colonne de droite."""
        panel = QWidget()
        panel.setObjectName("rightPanel")
        panel.setFixedWidth(300)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 20, 16, 16)
        layout.setSpacing(16)
        
        # État Live
        header = QLabel("État Live")
        header.setObjectName("sectionTitle")
        layout.addWidget(header)
        
        # Status cards
        status_card = QFrame()
        status_card.setObjectName("card")
        status_layout = QVBoxLayout(status_card)
        status_layout.setContentsMargins(16, 16, 16, 16)
        status_layout.setSpacing(12)
        
        statuses = [
            ("●", "Ollama", "En ligne", "ok"),
            ("●", "Qdrant", "Actif", "ok"),
            ("●", "Mini-PC", "Hors ligne", "err"),
            ("●", "Réseau", "Connecté", "ok"),
        ]
        
        for icon, name, state, status_type in statuses:
            row = QHBoxLayout()
            icon_lbl = QLabel(icon)
            icon_lbl.setStyleSheet(f"color: {get_color(status_type)};")
            row.addWidget(icon_lbl)
            row.addWidget(QLabel(name))
            row.addStretch()
            state_lbl = QLabel(state)
            state_lbl.setObjectName(f"status{status_type.capitalize()}")
            row.addWidget(state_lbl)
            status_layout.addLayout(row)
        
        layout.addWidget(status_card)
        
        # Modèles
        models_header = QLabel("Modèles IA")
        models_header.setObjectName("sectionTitle")
        layout.addWidget(models_header)
        
        models_card = QFrame()
        models_card.setObjectName("card")
        models_layout = QVBoxLayout(models_card)
        models_layout.setContentsMargins(16, 16, 16, 16)
        models_layout.setSpacing(8)
        
        models = [
            ("🧠", "Qwen3 4B", "2.5 GB"),
            ("🧠", "Qwen3 8B", "5.2 GB"),
            ("🧠", "Qwen3 14B", "9.3 GB"),
        ]
        
        for icon, name, size in models:
            row = QHBoxLayout()
            row.addWidget(QLabel(icon))
            name_lbl = QLabel(name)
            row.addWidget(name_lbl)
            row.addStretch()
            size_lbl = QLabel(size)
            size_lbl.setObjectName("muted")
            row.addWidget(size_lbl)
            models_layout.addLayout(row)
        
        layout.addWidget(models_card)
        
        layout.addStretch()
        
        return panel
    
    def _start_timers(self):
        """Démarre les timers de mise à jour."""
        # Mise à jour des métriques toutes les 5 secondes
        self.metrics_timer = QTimer(self)
        self.metrics_timer.timeout.connect(self._update_metrics)
        self.metrics_timer.start(5000)
    
    def _update_metrics(self):
        """Met à jour les métriques système."""
        import random
        cpu = random.randint(10, 40)
        ram = random.randint(30, 60)
        gpu = random.randint(5, 25)
        disk = random.randint(60, 75)
        
        self.cpu_metric.set_value(cpu)
        self.ram_metric.set_value(ram)
        self.gpu_metric.set_value(gpu)
        self.disk_metric.set_value(disk)
    
    def _on_nav_clicked(self, label: str):
        """Gère le clic sur un bouton de navigation."""
        for btn in self.nav_buttons:
            btn.setChecked(False)
        sender = self.sender()
        if sender in self.nav_buttons:
            sender.setChecked(True)
        
        self.statusBar().showMessage(f"Navigation: {label}")
    
    def _send_chat(self):
        """Envoie un message dans le chat."""
        text = self.chat_input.text().strip()
        if not text:
            return
        
        # Ajouter le message utilisateur
        self.chat_area.append(f"<div style='color: {get_color('ink')}; margin-bottom: 8px;'><b>Vous:</b> {text}</div>")
        self.chat_input.clear()
        
        # Simulation réponse
        self.chat_area.append(f"<div style='color: {get_color('accent')}; margin-bottom: 16px;'><b>Gaia:</b> Je suis en mode démonstration. Le thème premium est actif ! 🔥</div>")
        
        # Scroll vers le bas
        scrollbar = self.chat_area.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def closeEvent(self, event):
        """Gère la fermeture de l'application."""
        self.metrics_timer.stop()
        event.accept()


# ===================================================================
# 4) LANCEMENT
# ===================================================================

def main():
    """Point d'entrée principal."""
    app = QApplication(sys.argv)
    
    # Appliquer le thème premium
    apply_premium_theme(app)
    
    # Créer et afficher la fenêtre
    window = GaiaOpalWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
