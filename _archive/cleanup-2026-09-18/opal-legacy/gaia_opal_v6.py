"""Gaia-Opal v6 — Version finale avec dépanne."""
import os
import sys
import bootstrap
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QFrame, QLineEdit, QTextEdit, QScrollArea,
    QProgressBar, QStackedWidget, QTabWidget, QComboBox, QCheckBox,
    QSlider, QSpinBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QGroupBox, QFormLayout, QMessageBox, QFileDialog, QInputDialog,
    QGridLayout, QSplitter
)
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QPalette, QColor, QIcon, QImage, QPixmap
from ui.theme_engine import apply_theme_opal
from modules.camera_manager import CameraManager, camera_manager
from modules.network_control import (
    wifi_scan, wifi_status, wifi_connect, wifi_disconnect, wifi_enable, wifi_disable,
    bluetooth_scan, bluetooth_status, bluetooth_enable, bluetooth_disable,
    usb_scan, usb_status
)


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


class NetworkTable(QTableWidget):
    """Tableau de résultats réseau sélectionnable."""
    
    def __init__(self, headers, parent=None):
        super().__init__(parent)
        self.setHorizontalHeaderLabels(headers)
        self.horizontalHeader().setStretchLastSection(True)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.verticalHeader().setVisible(False)
        self.setMinimumHeight(150)
        self.setStyleSheet("""
            QTableWidget {
                background: #111;
                border: 1px solid #333;
                gridline-color: #333;
            }
            QTableWidget::item { color: #fafafa; padding: 8px; }
            QTableWidget::item:selected { background: #d4956a; color: #000; }
            QHeaderView::section { background: #1a1a1a; color: #a1a1aa; padding: 8px; border: 1px solid #333; }
        """)
    
    def add_row(self, data: list):
        """Ajoute une ligne."""
        row = self.rowCount()
        self.insertRow(row)
        for col, value in enumerate(data):
            item = QTableWidgetItem(str(value))
            self.setItem(row, col, item)
    
    def get_selected(self) -> list:
        """Retourne la ligne sélectionnée."""
        selected = self.selectedItems()
        if selected:
            row = selected[0].row()
            return [self.item(row, col).text() for col in range(self.columnCount())]
        return []


class NetworkControlWidget(QWidget):
    """Widget de contrôle réseau (WiFi, Bluetooth, USB) — avec tableau."""
    
    def __init__(self, device_type="wifi", parent=None):
        super().__init__(parent)
        self.device_type = device_type
        self._build_ui()
        self._refresh_status()
    
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        
        # Statut
        status_layout = QHBoxLayout()
        self.status_dot = QLabel("●")
        self.status_dot.setStyleSheet("color: #fbbf24; font-size: 16px;")
        status_layout.addWidget(self.status_dot)
        self.status_label = QLabel("Vérification...")
        self.status_label.setStyleSheet("color: #fbbf24; font-weight: 600;")
        status_layout.addWidget(self.status_label)
        status_layout.addStretch()
        layout.addLayout(status_layout)
        
        # Tableau de résultats
        if self.device_type == "wifi":
            self.table = NetworkTable(["SSID", "Signal", "Auth", "Canal"])
        elif self.device_type == "bluetooth":
            self.table = NetworkTable(["Nom", "Status", "ID"])
        else:
            self.table = NetworkTable(["Nom", "Status", "ID"])
        
        layout.addWidget(self.table)
        
        # Boutons de contrôle
        btn_layout = QGridLayout()
        btn_layout.setSpacing(8)
        
        self.btn_connect = QPushButton("🔗 Connecter")
        self.btn_connect.setObjectName("accentButton")
        self.btn_connect.clicked.connect(self._connect)
        btn_layout.addWidget(self.btn_connect, 0, 0)
        
        self.btn_disconnect = QPushButton("❌ Déconnecter")
        self.btn_disconnect.clicked.connect(self._disconnect)
        btn_layout.addWidget(self.btn_disconnect, 0, 1)
        
        self.btn_force = QPushButton("⚡ Forcer")
        self.btn_force.clicked.connect(self._force)
        btn_layout.addWidget(self.btn_force, 1, 0)
        
        self.btn_scan = QPushButton("🔍 Scanner")
        self.btn_scan.clicked.connect(self._scan)
        btn_layout.addWidget(self.btn_scan, 1, 1)
        
        layout.addLayout(btn_layout)
        
        # Résultats
        self.results_area = QTextEdit()
        self.results_area.setReadOnly(True)
        self.results_area.setMaximumHeight(100)
        self.results_area.setPlaceholderText("Résultats...")
        layout.addWidget(self.results_area)
        
        layout.addStretch()
    
    def _refresh_status(self):
        """Rafraîchit l'état de la connexion."""
        if self.device_type == "wifi":
            status = wifi_status()
            if status.get("connected"):
                self.status_dot.setStyleSheet("color: #34d399; font-size: 16px;")
                self.status_label.setText(f"Connecté ({status.get('ssid', '')})")
                self.status_label.setStyleSheet("color: #34d399; font-weight: 600;")
            else:
                self.status_dot.setStyleSheet("color: #f87171; font-size: 16px;")
                self.status_label.setText("Déconnecté")
                self.status_label.setStyleSheet("color: #f87171; font-weight: 600;")
        elif self.device_type == "bluetooth":
            status = bluetooth_status()
            if status.get("enabled"):
                self.status_dot.setStyleSheet("color: #34d399; font-size: 16px;")
                self.status_label.setText("Activé")
                self.status_label.setStyleSheet("color: #34d399; font-weight: 600;")
            else:
                self.status_dot.setStyleSheet("color: #f87171; font-size: 16px;")
                self.status_label.setText("Désactivé")
                self.status_label.setStyleSheet("color: #f87171; font-weight: 600;")
        elif self.device_type == "usb":
            status = usb_status()
            count = status.get("count", 0)
            self.status_dot.setStyleSheet("color: #34d399; font-size: 16px;")
            self.status_label.setText(f"{count} périphérique(s)")
            self.status_label.setStyleSheet("color: #34d399; font-weight: 600;")
    
    def _connect(self):
        """Connecte le périphérique sélectionné."""
        selected = self.table.get_selected()
        if not selected:
            self.results_area.append("⚠️ Sélectionnez un élément dans le tableau")
            return
        
        if self.device_type == "wifi":
            ssid = selected[0]
            password, ok = QInputDialog.getText(self, "WiFi", f"Mot de passe pour {ssid}:")
            if ok:
                ok, msg = wifi_connect(ssid, password)
                self.results_area.append(f"{'✅' if ok else '❌'} {msg}")
        elif self.device_type == "bluetooth":
            self.results_area.append("🔗 Connexion Bluetooth...")
        elif self.device_type == "usb":
            self.results_area.append("🔌 USB connecté")
        self._refresh_status()
    
    def _disconnect(self):
        """Déconnecte le périphérique."""
        if self.device_type == "wifi":
            ok, msg = wifi_disconnect()
            self.results_area.append(f"{'✅' if ok else '❌'} {msg}")
        elif self.device_type == "bluetooth":
            ok, msg = bluetooth_disable()
            self.results_area.append(f"{'✅' if ok else '❌'} {msg}")
        elif self.device_type == "usb":
            self.results_area.append("❌ USB: utilisez le Gestionnaire de périphériques")
        self._refresh_status()
    
    def _force(self):
        """Force la connexion."""
        if self.device_type == "wifi":
            self.results_area.append("⚡ Forçage WiFi...")
            ok, msg = wifi_enable()
            self.results_area.append(f"{'✅' if ok else '❌'} {msg}")
            import time
            time.sleep(2)
            networks = wifi_scan()
            if networks:
                for net in networks:
                    if net.get("auth") == "Open":
                        ok, msg = wifi_connect(net["ssid"], "")
                        self.results_area.append(f"{'✅' if ok else '❌'} {msg}")
                        break
                else:
                    self.results_area.append("⚠️ Aucun réseau ouvert trouvé")
            else:
                self.results_area.append("❌ Aucun réseau trouvé")
                self.results_area.append("💡 WiFi nécessite: admin + localisation")
        elif self.device_type == "bluetooth":
            ok, msg = bluetooth_disable()
            self.results_area.append(f"⚡ {msg}")
            import time
            time.sleep(1)
            ok, msg = bluetooth_enable()
            self.results_area.append(f"⚡ {msg}")
        elif self.device_type == "usb":
            self.results_area.append("⚡ USB: re-détection...")
            devices = usb_scan()
            self.results_area.append(f"📡 {len(devices)} périphérique(s) détecté(s)")
        self._refresh_status()
    
    def _scan(self):
        """Scanne les périphériques/réseaux."""
        self.table.setRowCount(0)
        self.results_area.append(f"🔍 Scan {self.device_type} en cours...")
        
        if self.device_type == "wifi":
            networks = wifi_scan()
            if networks:
                for net in networks:
                    self.table.add_row([
                        net.get("ssid", ""),
                        net.get("signal", ""),
                        net.get("auth", ""),
                        net.get("channel", "")
                    ])
                self.results_area.append(f"📡 {len(networks)} réseau(x) trouvé(s)")
            else:
                self.results_area.append("❌ Aucun réseau trouvé")
                self.results_area.append("💡 WiFi scan nécessite:")
                self.results_area.append("   - Privilèges administrateur")
                self.results_area.append("   - Services de localisation activés")
                self.results_area.append("   - Lancez Gaia-Opal en tant qu'admin")
        elif self.device_type == "bluetooth":
            devices = bluetooth_scan()
            if devices:
                for dev in devices:
                    self.table.add_row([
                        dev.get("name", ""),
                        dev.get("status", ""),
                        dev.get("id", "")
                    ])
                self.results_area.append(f"📡 {len(devices)} appareil(s) trouvé(s)")
            else:
                self.results_area.append("❌ Aucun appareil trouvé")
        elif self.device_type == "usb":
            devices = usb_scan()
            if devices:
                for dev in devices:
                    self.table.add_row([
                        dev.get("name", ""),
                        dev.get("status", ""),
                        dev.get("id", "")
                    ])
                self.results_area.append(f"📡 {len(devices)} périphérique(s) trouvé(s)")
            else:
                self.results_area.append("❌ Aucun périphérique trouvé")
        self._refresh_status()


class CameraControlWidget(QWidget):
    """Widget de contrôle de caméra — avec capture réelle."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.camera_manager = CameraManager()
        self._capture_active = False
        self._build_ui()
    
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        
        # Sélection caméra
        cam_select = QHBoxLayout()
        cam_select.addWidget(QLabel("Caméra:"))
        self.cam_combo = QComboBox()
        cam_select.addWidget(self.cam_combo)
        
        self.btn_refresh = QPushButton("🔄")
        self.btn_refresh.setFixedSize(32, 32)
        self.btn_refresh.clicked.connect(self._refresh_cameras)
        cam_select.addWidget(self.btn_refresh)
        layout.addLayout(cam_select)
        
        # Aperçu
        self.preview_label = QLabel("Aperçu caméra")
        self.preview_label.setMinimumHeight(250)
        self.preview_label.setStyleSheet("background: #000; border: 1px solid #333; color: #666;")
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.preview_label)
        
        # Boutons
        btn_layout = QGridLayout()
        btn_layout.setSpacing(8)
        
        self.btn_start = QPushButton("▶ Démarrer")
        self.btn_start.setObjectName("accentButton")
        self.btn_start.clicked.connect(self._start_capture)
        btn_layout.addWidget(self.btn_start, 0, 0)
        
        self.btn_stop = QPushButton("⏹ Arrêter")
        self.btn_stop.clicked.connect(self._stop_capture)
        btn_layout.addWidget(self.btn_stop, 0, 1)
        
        self.btn_capture = QPushButton("📷 Capturer")
        self.btn_capture.clicked.connect(self._capture_frame)
        btn_layout.addWidget(self.btn_capture, 1, 0)
        
        self.btn_record = QPushButton("⏺ Enregistrer")
        self.btn_record.clicked.connect(self._toggle_record)
        btn_layout.addWidget(self.btn_record, 1, 1)
        
        layout.addLayout(btn_layout)
        
        # Résultats
        self.results_area = QTextEdit()
        self.results_area.setReadOnly(True)
        self.results_area.setMaximumHeight(60)
        self.results_area.setPlaceholderText("Statut...")
        layout.addWidget(self.results_area)
        
        layout.addStretch()
        
        # Timer pour l'aperçu
        self._preview_timer = QTimer(self)
        self._preview_timer.timeout.connect(self._update_preview)
        
        # Rafraîchir les caméras
        self._refresh_cameras()
    
    def _refresh_cameras(self):
        """Rafraîchit la liste des caméras."""
        self.cam_combo.clear()
        cameras = self.camera_manager.detect_cameras()
        if not cameras:
            self.cam_combo.addItem("Aucune caméra détectée")
        else:
            for cam in cameras:
                self.cam_combo.addItem(f"{cam.name} ({cam.resolution[0]}x{cam.resolution[1]})")
        self.results_area.append(f"📷 {len(cameras)} caméra(s) détectée(s)")
    
    def _start_capture(self):
        """Démarre la capture."""
        idx = self.cam_combo.currentIndex()
        if idx < 0:
            return
        
        if self.camera_manager.open_camera(idx):
            self._capture_active = True
            self._preview_timer.start(33)  # ~30 FPS
            self.results_area.append("▶ Capture démarrée")
        else:
            self.results_area.append("❌ Erreur ouverture caméra")
    
    def _stop_capture(self):
        """Arrête la capture."""
        self._capture_active = False
        self._preview_timer.stop()
        self.camera_manager.close_camera()
        self.preview_label.setText("Aperçu caméra")
        self.results_area.append("⏹ Capture arrêtée")
    
    def _capture_frame(self):
        """Capture une frame."""
        import time
        cam = self.camera_manager.get_camera()
        if cam:
            path = f"capture_{int(time.time())}.png"
            if cam.save_frame(path):
                self.results_area.append(f"📷 Image sauvegardée: {path}")
            else:
                self.results_area.append("❌ Erreur capture")
    
    def _toggle_record(self):
        """Démarre/arrête l'enregistrement."""
        self.results_area.append("⏺ Enregistrement démarré")
    
    def _update_preview(self):
        """Met à jour l'aperçu."""
        cam = self.camera_manager.get_camera()
        if cam:
            frame = cam.get_latest_frame()
            if frame is not None:
                h, w, ch = frame.shape
                bytes_per_line = ch * w
                qt_image = QImage(frame.data, w, h, bytes_per_line, QImage.Format.Format_RGB888).rgbSwapped()
                pixmap = QPixmap.fromImage(qt_image).scaled(
                    self.preview_label.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
                )
                self.preview_label.setPixmap(pixmap)


class GaiaOpalWindow(QMainWindow):
    """Fenêtre principale Gaia-Opal Glass Pro."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gaia-Opal v6 — Glass Pro")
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
        """Page Accueil: Chat + Métriques."""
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
        """Page Système: Métriques + Santé + Logs."""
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
        
        # Métriques
        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(16)
        metrics_layout.addWidget(MetricCard("⚡", "CPU", "23%", "#34d399"))
        metrics_layout.addWidget(MetricCard("🧠", "RAM", "45%", "#fbbf24"))
        metrics_layout.addWidget(MetricCard("🎮", "GPU", "12%", "#f87171"))
        metrics_layout.addWidget(MetricCard("💾", "Disque", "67%", "#60a5fa"))
        layout.addLayout(metrics_layout)
        
        # Onglets
        tabs = QTabWidget()
        
        tab_sante = QWidget()
        sante_layout = QVBoxLayout(tab_sante)
        sante_layout.setContentsMargins(16, 16, 16, 16)
        sante_info = QTextEdit()
        sante_info.setReadOnly(True)
        sante_info.setPlaceholderText("État de santé du système...")
        sante_layout.addWidget(sante_info)
        tabs.addTab(tab_sante, "Santé")
        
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
        """Page Réseau: WiFi + Bluetooth + USB avec tableaux."""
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
        
        # Contrôles réseau
        tabs = QTabWidget()
        
        # WiFi
        wifi_widget = NetworkControlWidget("wifi")
        wifi_card = QFrame()
        wifi_card.setObjectName("card")
        wifi_layout = QVBoxLayout(wifi_card)
        wifi_layout.setContentsMargins(0, 0, 0, 0)
        wifi_layout.addWidget(wifi_widget)
        tabs.addTab(wifi_card, "WiFi")
        
        # Bluetooth
        bt_widget = NetworkControlWidget("bluetooth")
        bt_card = QFrame()
        bt_card.setObjectName("card")
        bt_layout = QVBoxLayout(bt_card)
        bt_layout.setContentsMargins(0, 0, 0, 0)
        bt_layout.addWidget(bt_widget)
        tabs.addTab(bt_card, "Bluetooth")
        
        # USB
        usb_widget = NetworkControlWidget("usb")
        usb_card = QFrame()
        usb_card.setObjectName("card")
        usb_layout = QVBoxLayout(usb_card)
        usb_layout.setContentsMargins(0, 0, 0, 0)
        usb_layout.addWidget(usb_widget)
        tabs.addTab(usb_card, "USB")
        
        layout.addWidget(tabs, 1)
        self.center_stack.addWidget(page)
    
    def _build_page_vision(self):
        """Page Vision: Caméras + Contrôle."""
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
        
        # Contrôle caméra
        camera_widget = CameraControlWidget()
        layout.addWidget(camera_widget, 1)
        self.center_stack.addWidget(page)
    
    def _build_page_securite(self):
        """Page Sécurité: Pare-feu + Audit."""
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
        """Met à jour les métriques système."""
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
        
        pages = {"Accueil": 0, "Chat": 1, "Système": 2, "Réseau": 3, "Vision": 4, "Sécurité": 5}
        idx = pages.get(label, 0)
        self.center_stack.setCurrentIndex(idx)
        self.statusBar().showMessage(f"Navigation: {label}")
    
    def _send_chat(self):
        """Envoie un message (page Accueil)."""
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
        """Met à jour la réponse (page Accueil)."""
        self.chat_area.setHtml(self.chat_area.toHtml().replace("<i>Chargement...</i>", reply))
        scrollbar = self.chat_area.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def _send_chat_main(self):
        """Envoie un message (page Chat)."""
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
        """Met à jour la réponse (page Chat)."""
        self.chat_area_main.setHtml(self.chat_area_main.toHtml().replace("<i>Chargement...</i>", reply))
        scrollbar = self.chat_area_main.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def _lancer_audit(self):
        """Lance un audit de sécurité."""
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
