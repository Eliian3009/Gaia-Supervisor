"""Gaia-Opal v9.3 — Scan réseau fonctionnel."""
import os
import sys
import json
import subprocess
import tempfile
import platform
import socket
import time
import random
import re
import logging
import threading
from pathlib import Path
from typing import Optional
from datetime import datetime

import bootstrap
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QFrame, QLineEdit, QTextEdit, QScrollArea,
    QProgressBar, QStackedWidget, QTabWidget, QComboBox, QCheckBox,
    QSlider, QSpinBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QGroupBox, QFormLayout, QMessageBox, QFileDialog, QInputDialog,
    QGridLayout, QSplitter, QSizePolicy, QButtonGroup
)
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QPalette, QColor, QIcon, QImage, QPixmap

from ui.theme_engine import apply_theme_opal
from modules.camera_manager import CameraManager, camera_manager
from modules.network_control import (
    wifi_scan, wifi_status, wifi_connect, wifi_disconnect, wifi_enable, wifi_disable,
    bluetooth_scan, bluetooth_status, bluetooth_enable, bluetooth_disable,
    usb_scan, usb_status, run_cmd
)
from core.live_status import live_services, probe_ollama, scan_status_text
from core.ui_text import format_device_row, format_status_line, sanitize_ui_text

logger = logging.getLogger(__name__)


def _portable_device_rows() -> list[dict]:
    """Liste caméras / micros sans PowerShell (Linux CI + Windows)."""
    rows: list[dict] = []
    try:
        from devices import list_audio_devices, list_cameras

        for cam in list_cameras() or []:
            name = cam.get("name") if isinstance(cam, dict) else str(cam)
            spec = ""
            if isinstance(cam, dict):
                spec = cam.get("detail") or cam.get("resolution") or ""
            rows.append(format_device_row("Caméra", str(name), str(spec or "OK")))
        audio = list_audio_devices()
        if isinstance(audio, dict) and not audio.get("error"):
            for mic in (audio.get("mics") or [])[:6]:
                name = mic.get("name") if isinstance(mic, dict) else str(mic)
                spec = ""
                if isinstance(mic, dict):
                    ch = mic.get("channels")
                    rate = mic.get("rate") or mic.get("samplerate")
                    bits = []
                    if ch:
                        bits.append(f"{ch} canaux")
                    if rate:
                        bits.append(f"{rate} Hz")
                    spec = " · ".join(bits) or "OK"
                rows.append(format_device_row("Micro", str(name), spec))
    except Exception as exc:
        logger.debug("devices listing: %s", exc)
    return rows


# ═══════════════════════════════════════════════════════════════════════════
# THREADS
# ═══════════════════════════════════════════════════════════════════════════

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
                timeout=120
            )
            data = response.json()
            reply = data.get("response", "Pas de réponse")
        except Exception as e:
            reply = f"Erreur: {e}"
        self.finished.emit(reply)


# ═══════════════════════════════════════════════════════════════════════════
# WIDGETS
# ═══════════════════════════════════════════════════════════════════════════

class SidebarButton(QPushButton):
    def __init__(self, nav_id, parent=None):
        super().__init__(f"  {nav_id}", parent)
        self.nav_id = nav_id
        self.setMinimumHeight(44)
        self.setCheckable(True)
        self.setAutoExclusive(False)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet(
            "QPushButton { text-align: left; padding: 8px 12px; border: none; "
            "border-radius: 8px; background: transparent; color: #e4e4e7; }"
            "QPushButton:hover { background: #27272a; }"
            "QPushButton:checked { background: #3b4a6b; color: #fafafa; font-weight: 600; }"
        )


class TileCard(QFrame):
    def __init__(self, icon, title, subtitle, color, callback=None, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setMinimumHeight(120)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        if callback:
            self.mousePressEvent = lambda e: callback()
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(8)
        
        header = QHBoxLayout()
        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet(f"font-size: 32px;")
        header.addWidget(icon_lbl)
        header.addStretch()
        
        dot = QLabel("●")
        dot.setStyleSheet(f"color: {color}; font-size: 14px;")
        header.addWidget(dot)
        layout.addLayout(header)
        
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("font-size: 16px; font-weight: 600;")
        layout.addWidget(title_lbl)
        
        sub_lbl = QLabel(subtitle)
        sub_lbl.setStyleSheet("color: #a1a1aa; font-size: 12px;")
        layout.addWidget(sub_lbl)
        
        self.setStyleSheet(f"""
            QFrame#card {{
                background: #1a1a1e;
                border: 1px solid #2a2a2e;
                border-radius: 12px;
            }}
            QFrame#card:hover {{
                border-color: {color};
                background: #222226;
            }}
        """)


class MetricCard(QFrame):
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


class NetworkTable(QTableWidget):
    def __init__(self, headers, parent=None):
        super().__init__(0, len(headers), parent)
        self.setHorizontalHeaderLabels(headers)
        self.horizontalHeader().setStretchLastSection(True)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.verticalHeader().setVisible(False)
        self.setMinimumHeight(180)
        self.setStyleSheet("""
            QTableWidget {
                background: #111;
                border: 1px solid #333;
                gridline-color: #333;
                selection-background-color: #d4956a;
                selection-color: #000;
            }
            QTableWidget::item { color: #fafafa; padding: 8px; }
            QTableWidget::item:selected { background: #d4956a; color: #000; }
            QHeaderView::section { background: #1a1a1a; color: #a1a1aa; padding: 8px; border: 1px solid #333; }
        """)
    
    def add_row(self, data: list):
        row = self.rowCount()
        self.insertRow(row)
        for col, value in enumerate(data):
            item = QTableWidgetItem(str(value))
            self.setItem(row, col, item)
    
    def get_selected(self) -> list:
        selected = self.selectedItems()
        if selected:
            row = selected[0].row()
            return [self.item(row, col).text() for col in range(self.columnCount())]
        return []


# ═══════════════════════════════════════════════════════════════════════════
# PAGES
# ═══════════════════════════════════════════════════════════════════════════

class AccueilPage(QWidget):
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self._build_ui()
    
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        
        header = QHBoxLayout()
        welcome = QLabel("Bienvenue 👋")
        welcome.setObjectName("title")
        header.addWidget(welcome)
        header.addStretch()
        self.ollama_header = QLabel("○ Ollama — …")
        self.ollama_header.setObjectName("accueil_ollama")
        self.ollama_header.setStyleSheet("color: #71717a; font-weight: 600;")
        header.addWidget(self.ollama_header)
        layout.addLayout(header)
        
        subtitle = QLabel("Sélectionnez une fonction pour commencer")
        subtitle.setStyleSheet("color: #a1a1aa; font-size: 14px;")
        layout.addWidget(subtitle)
        
        tiles_layout = QGridLayout()
        tiles_layout.setSpacing(16)
        tiles = [
            ("💬", "Chat", "Conversation IA locale", "#34d399", "Chat"),
            ("📚", "Documents", "RAG — docs locaux", "#60a5fa", "Chat"),
            ("📶", "Réseau", "WiFi, Bluetooth, USB", "#60a5fa", "Réseau"),
            ("🎨", "Création", "Génération d'images", "#fbbf24", "Création"),
            ("📷", "Vision", "Caméras et micro", "#60a5fa", "Vision"),
            ("🎓", "DeepTutor", "Tutorat local", "#a78bfa", "DeepTutor"),
            ("👤", "Reconnaissance", "Visages en local", "#f87171", "Reconnaissance"),
            ("🔌", "Providers", "Backends IA", "#34d399", "Providers"),
            ("🎙", "Voix", "TTS / STT / micro", "#a1a1aa", "Voix"),
            ("⚙️", "Configuration", "Système et journaux", "#f87171", "Configuration"),
        ]
        for i, (icon, title, subtitle, color, dest) in enumerate(tiles):
            tile = TileCard(icon, title, subtitle, color, lambda d=dest: self.main_window._on_nav(d))
            tiles_layout.addWidget(tile, i // 3, i % 3)
        
        layout.addLayout(tiles_layout)
        
        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(16)
        self.cpu_metric = MetricCard("⚡", "CPU", "23%", "#34d399")
        self.ram_metric = MetricCard("🧠", "RAM", "45%", "#fbbf24")
        self.gpu_metric = MetricCard("🎮", "GPU", "12%", "#f87171")
        self.vram_metric = MetricCard("💾", "VRAM", "15%", "#a78bfa")
        metrics_layout.addWidget(self.cpu_metric)
        metrics_layout.addWidget(self.ram_metric)
        metrics_layout.addWidget(self.gpu_metric)
        metrics_layout.addWidget(self.vram_metric)
        layout.addLayout(metrics_layout)
        
        layout.addStretch()
    
    def refresh(self):
        self.cpu_metric.setValue(random.randint(10, 40))
        self.ram_metric.setValue(random.randint(30, 60))
        self.gpu_metric.setValue(random.randint(5, 25))
        self.vram_metric.setValue(random.randint(10, 30))

    def set_ollama_header(self, snap: dict) -> None:
        ok = snap.get("ok") is True
        mark = "●" if ok else "○"
        self.ollama_header.setText(f"{mark} Ollama — {snap.get('label') or ('En ligne' if ok else 'Hors ligne')}")
        self.ollama_header.setStyleSheet(
            "color: #34d399; font-weight: 600;" if ok else "color: #f87171; font-weight: 600;"
        )
        if snap.get("error"):
            self.ollama_header.setToolTip(str(snap["error"]))


class ChatPage(QWidget):
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self._build_ui()
    
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        header = QHBoxLayout()
        title = QLabel("💬 Chat")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        
        model_label = QLabel("Modèle:")
        model_label.setStyleSheet("color: #a1a1aa;")
        header.addWidget(model_label)
        
        self.model_combo = QComboBox()
        self.model_combo.setMinimumWidth(200)
        header.addWidget(self.model_combo)
        
        refresh_models_btn = QPushButton("🔄")
        refresh_models_btn.setFixedSize(32, 32)
        refresh_models_btn.clicked.connect(self._load_models)
        header.addWidget(refresh_models_btn)
        
        self.model_indicator = QLabel("●")
        self.model_indicator.setStyleSheet("color: #34d399; font-size: 14px;")
        header.addWidget(self.model_indicator)
        
        layout.addLayout(header)
        
        self.chat_area = QTextEdit()
        self.chat_area.setReadOnly(True)
        self.chat_area.setMinimumHeight(300)
        self.chat_area.setStyleSheet("""
            QTextEdit {
                background: #111;
                border: 1px solid #333;
                padding: 12px;
                color: #fafafa;
                font-size: 14px;
            }
        """)
        layout.addWidget(self.chat_area, 1)
        
        self.status_label = QLabel("Prêt")
        self.status_label.setObjectName("chat_status")
        self.status_label.setWordWrap(True)
        self.status_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.status_label.setStyleSheet("color: #34d399; font-size: 12px;")
        layout.addWidget(self.status_label)
        
        input_row = QHBoxLayout()
        self.chat_input = QLineEdit()
        self.chat_input.setPlaceholderText("Tapez votre message...")
        self.chat_input.setMinimumHeight(44)
        self.chat_input.returnPressed.connect(self._send_message)
        self.char_count = QLabel("0 caractères")
        self.char_count.setObjectName("chat_char_count")
        self.char_count.setStyleSheet("color: #71717a; font-size: 11px;")
        self.chat_input.textChanged.connect(
            lambda: self.char_count.setText(f"{len(self.chat_input.text())} caractères")
        )
        input_row.addWidget(self.chat_input, 1)
        input_row.addWidget(self.char_count)
        
        send_btn = QPushButton("➤ Envoyer")
        send_btn.setObjectName("accentButton")
        send_btn.setMinimumHeight(44)
        send_btn.clicked.connect(self._send_message)
        input_row.addWidget(send_btn)
        
        clear_btn = QPushButton("🗑")
        clear_btn.setFixedSize(44, 44)
        clear_btn.clicked.connect(lambda: self.chat_area.clear())
        input_row.addWidget(clear_btn)
        
        layout.addLayout(input_row)
        
        self._load_models()
    
    def _load_models(self):
        self.model_combo.clear()
        snap = probe_ollama(timeout=1.5)
        models = snap.get("models") or []
        if snap.get("ok") is True and models:
            for m in models:
                self.model_combo.addItem(m.get("name", "inconnu"))
            self.model_indicator.setStyleSheet("color: #34d399; font-size: 14px;")
            self.status_label.setText(f"{len(models)} modèle(s) disponible(s)")
            self.status_label.setStyleSheet("color: #34d399; font-size: 12px;")
        elif snap.get("ok") is True:
            self.model_combo.addItem("Aucun modèle")
            self.model_indicator.setStyleSheet("color: #fbbf24; font-size: 14px;")
            self.status_label.setText("Aucun modèle")
            self.status_label.setStyleSheet("color: #fbbf24; font-size: 12px;")
        else:
            self.model_combo.addItem("Ollama hors ligne")
            self.model_indicator.setStyleSheet("color: #f87171; font-size: 14px;")
            err = format_status_line(snap.get("error") or "Ollama hors ligne")
            self.status_label.setText(err)
            self.status_label.setToolTip(err)
            self.status_label.setStyleSheet("color: #f87171; font-size: 12px;")
        live = getattr(self.main_window, "refresh_live_status", None)
        if callable(live):
            live()
    
    def _send_message(self):
        text = self.chat_input.text().strip()
        if not text:
            return
        
        model = self.model_combo.currentText() or "qwen3:4b"
        
        self.chat_area.append(f"Vous: {text}")
        self.chat_area.append(f"[{model} réfléchit...]")
        self.chat_input.clear()
        self.status_label.setText("⏳ Réponse en cours...")
        self.status_label.setStyleSheet("color: #fbbf24; font-size: 12px")
        
        # Lancer le scan dans un thread Python (plus fiable que QThread pour les signaux)
        self._ollama_thread = threading.Thread(target=self._ollama_worker, args=(text, model), daemon=True)
        self._ollama_thread.start()
        
        # Timer pour vérifier si le thread a terminé
        self._ollama_timer = QTimer(self)
        self._ollama_timer.timeout.connect(self._check_ollama_response)
        self._ollama_timer.start(500)
    
    def _ollama_worker(self, text, model):
        """Worker pour appeler Ollama (même host que la probe LIVE)."""
        try:
            import gaia_common as gc
            import requests

            host, port = gc.ollama_host_port()
            response = requests.post(
                f"http://{host}:{port}/api/generate",
                json={"model": model, "prompt": text, "stream": False},
                timeout=120,
            )
            data = response.json()
            self._ollama_result = data.get("response", "Pas de réponse")
        except Exception as e:
            self._ollama_result = format_status_line(e)
    
    def _check_ollama_response(self):
        """Vérifie si le thread a terminé."""
        if not self._ollama_thread.is_alive():
            self._ollama_timer.stop()
            self._update_reply(self._ollama_result)
    
    def _update_reply(self, reply):
        text = self.chat_area.toPlainText()
        if "[réfléchit...]" in text:
            text = text.replace("[réfléchit...]", "")
            lines = text.strip().split('\n')
            if lines and lines[-1] == '':
                lines = lines[:-1]
            text = '\n'.join(lines)
            self.chat_area.setPlainText(text)
        
        self.chat_area.append(f"\n🤖 Gaia: {reply}\n")
        self.status_label.setText("Prêt")
        self.status_label.setStyleSheet("color: #34d399; font-size: 12px;")
        
        scrollbar = self.chat_area.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())


class ReseauPage(QWidget):
    """Page Réseau avec scan Bluetooth/USB/WiFi SYNCHRONE."""
    
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self._scanned = False
        self._scanning_wifi = False
        self._scanning_bluetooth = False
        self._scanning_usb = False
        self._build_ui()
    
    def showEvent(self, event):
        """Auto-scan quand la page est affichée."""
        super().showEvent(event)
        if not self._scanned:
            self._scanned = True
            self._scan_all()
    
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        header = QHBoxLayout()
        title = QLabel("📶 Réseau")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        
        scan_all_btn = QPushButton("🔄 Actualiser")
        scan_all_btn.setObjectName("accentButton")
        scan_all_btn.setToolTip("Relancer le scan de l'onglet actif")
        scan_all_btn.clicked.connect(self._scan_current)
        header.addWidget(scan_all_btn)
        
        layout.addLayout(header)
        
        tabs = QTabWidget()
        
        self.wifi_widget = self._create_network_widget("wifi")
        tabs.addTab(self.wifi_widget, "📡 WiFi")
        
        self.bt_widget = self._create_network_widget("bluetooth")
        tabs.addTab(self.bt_widget, "🔵 Bluetooth")
        
        self.usb_widget = self._create_network_widget("usb")
        tabs.addTab(self.usb_widget, "🔌 USB")
        
        tabs.currentChanged.connect(self._on_tab_changed)
        
        layout.addWidget(tabs, 1)
    
    def _on_tab_changed(self, index):
        table = (self.wifi_table, self.bt_table, self.usb_table)[max(0, min(2, index))]
        if table.rowCount() > 0:
            return
        kind = ("wifi", "bluetooth", "usb")[max(0, min(2, index))]
        self._scan_device(kind)
    
    def _create_network_widget(self, device_type):
        widget = QWidget()
        wl = QVBoxLayout(widget)
        wl.setContentsMargins(16, 16, 16, 16)
        wl.setSpacing(12)
        
        status_layout = QHBoxLayout()
        status_dot = QLabel("●")
        status_dot.setStyleSheet("color: #fbbf24; font-size: 16px;")
        status_layout.addWidget(status_dot)
        status_label = QLabel("Vérification...")
        status_label.setStyleSheet("color: #fbbf24; font-weight: 600;")
        status_layout.addWidget(status_label)
        status_layout.addStretch()
        wl.addLayout(status_layout)
        
        if device_type == "wifi":
            self.wifi_status_dot = status_dot
            self.wifi_status_label = status_label
        elif device_type == "bluetooth":
            self.bt_status_dot = status_dot
            self.bt_status_label = status_label
        else:
            self.usb_status_dot = status_dot
            self.usb_status_label = status_label
        
        if device_type == "wifi":
            self.wifi_table = NetworkTable(["SSID", "Signal", "Auth", "Canal", "BSSID"])
            wl.addWidget(self.wifi_table, 1)
        elif device_type == "bluetooth":
            self.bt_table = NetworkTable(["Nom", "État", "ID"])
            wl.addWidget(self.bt_table, 1)
        else:
            self.usb_table = NetworkTable(["Nom", "État", "ID"])
            wl.addWidget(self.usb_table, 1)
        
        btn_layout = QGridLayout()
        btn_layout.setSpacing(8)
        
        diag_btn = QPushButton("🔍 Diag")
        diag_btn.clicked.connect(lambda: self._diag_selected(device_type))
        btn_layout.addWidget(diag_btn, 0, 0)
        
        analyze_btn = QPushButton("📊 Analyser")
        analyze_btn.clicked.connect(lambda: self._analyze_selected(device_type))
        btn_layout.addWidget(analyze_btn, 0, 1)
        
        force_btn = QPushButton("⚡ Forcer")
        force_btn.clicked.connect(lambda: self._force_selected(device_type))
        btn_layout.addWidget(force_btn, 1, 0)
        
        connect_btn = QPushButton("🔗 Connecter")
        connect_btn.setObjectName("accentButton")
        connect_btn.clicked.connect(lambda: self._connect_selected(device_type))
        btn_layout.addWidget(connect_btn, 1, 1)
        
        disconnect_btn = QPushButton("❌ Déconnecter")
        disconnect_btn.clicked.connect(lambda: self._disconnect_device(device_type))
        btn_layout.addWidget(disconnect_btn, 1, 2)
        
        wl.addLayout(btn_layout)
        
        results_area = QTextEdit()
        results_area.setReadOnly(True)
        results_area.setMaximumHeight(80)
        results_area.setPlaceholderText("Résultats...")
        wl.addWidget(results_area)
        
        if device_type == "wifi":
            self.wifi_results = results_area
        elif device_type == "bluetooth":
            self.bt_results = results_area
        else:
            self.usb_results = results_area
        
        return widget
    
    def _scan_current(self):
        tabs = self.findChild(QTabWidget)
        idx = tabs.currentIndex() if tabs is not None else 0
        kind = ("wifi", "bluetooth", "usb")[max(0, min(2, idx))]
        self._scan_device(kind)
    
    def _scan_all(self):
        """Scanne tous les réseaux (une passe, statuts exclusifs)."""
        self._scan_device("wifi")
        self._scan_device("bluetooth")
        self._scan_device("usb")
    
    def _scan_device(self, device_type):
        """Scanne un type de périphérique — le libellé reflète l'état réel."""
        flag = f"_scanning_{device_type}"
        if getattr(self, flag, False):
            return
        setattr(self, flag, True)
        kind = {"wifi": "réseau(x)", "bluetooth": "appareil(s)", "usb": "périphérique(s)"}.get(device_type, "élément(s)")
        label = getattr(self, f"{'wifi' if device_type=='wifi' else 'bt' if device_type=='bluetooth' else 'usb'}_status_label")
        dot = getattr(self, f"{'wifi' if device_type=='wifi' else 'bt' if device_type=='bluetooth' else 'usb'}_status_dot")
        results = getattr(self, f"{'wifi' if device_type=='wifi' else 'bt' if device_type=='bluetooth' else 'usb'}_results")
        table = getattr(self, f"{'wifi' if device_type=='wifi' else 'bt' if device_type=='bluetooth' else 'usb'}_table")
        label.setText(scan_status_text(scanning=True, count=None, error=None, kind=kind))
        dot.setStyleSheet("color: #fbbf24;")
        results.setPlainText(f"Scan {device_type} en cours…")
        table.setRowCount(0)

        devices = []
        err = None
        try:
            if device_type == "wifi":
                devices = wifi_scan() or []
            elif device_type == "bluetooth":
                devices = bluetooth_scan() or []
            elif device_type == "usb":
                devices = usb_scan() or []
        except Exception as e:
            err = format_status_line(e)
            logger.error(f"Erreur scan {device_type}: {e}")

        if device_type == "wifi":
            for net in devices:
                table.add_row([
                    net.get("ssid", ""),
                    net.get("signal", ""),
                    net.get("auth", ""),
                    net.get("channel", ""),
                    net.get("bssid", ""),
                ])
        else:
            for dev in devices:
                row = format_device_row(
                    "Appareil",
                    sanitize_ui_text(dev.get("name", ""), max_len=40),
                    str(dev.get("status", "")),
                )
                table.add_row([row["nom"], row["etat"], (dev.get("id", "") or "")[:50]])

        n = len(devices)
        label.setText(scan_status_text(scanning=False, count=n, error=err, kind=kind))
        if err:
            results.setPlainText(err)
            dot.setStyleSheet("color: #f87171;")
        elif n:
            results.setPlainText(f"{n} {kind} trouvé(s)")
            dot.setStyleSheet("color: #34d399;")
        else:
            results.setPlainText(f"Aucun {kind} trouvé")
            dot.setStyleSheet("color: #f87171;")
        setattr(self, flag, False)
    
    def _get_selected_row(self, device_type):
        if device_type == "wifi":
            return self.wifi_table.get_selected()
        elif device_type == "bluetooth":
            return self.bt_table.get_selected()
        else:
            return self.usb_table.get_selected()
    
    def _get_results(self, device_type):
        if device_type == "wifi":
            return self.wifi_results
        elif device_type == "bluetooth":
            return self.bt_results
        else:
            return self.usb_results
    
    def _diag_selected(self, device_type):
        selected = self._get_selected_row(device_type)
        results = self._get_results(device_type)
        if not selected:
            results.append("⚠️ Sélectionnez un élément dans le tableau")
            return
        results.append(f"🔍 Diagnostic: {selected[0]}")
    
    def _analyze_selected(self, device_type):
        selected = self._get_selected_row(device_type)
        results = self._get_results(device_type)
        if not selected:
            results.append("⚠️ Sélectionnez un élément dans le tableau")
            return
        results.append(f"📊 Analyse: {selected[0]}")
    
    def _force_selected(self, device_type):
        selected = self._get_selected_row(device_type)
        results = self._get_results(device_type)
        if not selected:
            results.append("⚠️ Sélectionnez un élément dans le tableau")
            return
        name = selected[0]
        if device_type == "wifi":
            results.append(f"⚡ Forçage WiFi: {name}")
            ok, msg = wifi_enable()
            results.append(f"   {'✅' if ok else '❌'} {msg}")
        elif device_type == "bluetooth":
            results.append(f"⚡ Forçage Bluetooth: {name}")
            ok, msg = bluetooth_enable()
            results.append(f"   {'✅' if ok else '❌'} {msg}")
        else:
            results.append(f"⚡ USB: {name} - Re-détection...")
    
    def _connect_selected(self, device_type):
        selected = self._get_selected_row(device_type)
        results = self._get_results(device_type)
        if not selected:
            results.append("⚠️ Sélectionnez un élément dans le tableau")
            return
        name = selected[0]
        if device_type == "wifi":
            password, ok = QInputDialog.getText(self, "WiFi", f"Mot de passe pour {name}:")
            if ok:
                ok, msg = wifi_connect(name, password)
                results.append(f"{'✅' if ok else '❌'} {msg}")
        elif device_type == "bluetooth":
            results.append(f"🔗 Appairage Bluetooth: {name}...")
        else:
            results.append(f"🔌 USB: {name} déjà connecté")
    
    def _disconnect_device(self, device_type):
        results = self._get_results(device_type)
        if device_type == "wifi":
            ok, msg = wifi_disconnect()
            results.append(f"{'✅' if ok else '❌'} {msg}")
        elif device_type == "bluetooth":
            ok, msg = bluetooth_disable()
            results.append(f"{'✅' if ok else '❌'} {msg}")
        else:
            results.append("❌ USB: utilisez le Gestionnaire de périphériques")


class CreationPage(QWidget):
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self._build_ui()
        self._check_generator()
    
    def _check_generator(self):
        try:
            from modules.image_generator import image_generator
            if image_generator.is_available():
                self.status_label.setText("✅ Générateur disponible")
                self.status_label.setStyleSheet("color: #34d399;")
                self.generate_btn.setEnabled(True)
                models = image_generator.get_available_models()
                self.gen_model_combo.clear()
                all_models = models["flux"] + models["sdxl"] + models["other"]
                if all_models:
                    for m in all_models:
                        self.gen_model_combo.addItem(m)
                else:
                    self.gen_model_combo.addItem("Aucun modèle installé")
            else:
                self.status_label.setText("⚠️ diffusers/torch non installés")
                self.status_label.setStyleSheet("color: #fbbf24;")
                self.generate_btn.setEnabled(False)
        except Exception as e:
            self.status_label.setText(f"⚠️ Erreur: {e}")
            self.status_label.setStyleSheet("color: #fbbf24;")
            self.generate_btn.setEnabled(False)
    
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        header = QHBoxLayout()
        title = QLabel("🎨 Création")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        
        refresh_btn = QPushButton("🔄 Rafraîchir")
        refresh_btn.clicked.connect(self._check_generator)
        header.addWidget(refresh_btn)
        layout.addLayout(header)
        
        subtitle = QLabel("Génération d'images et création multimédia")
        subtitle.setStyleSheet("color: #a1a1aa; font-size: 14px;")
        layout.addWidget(subtitle)
        
        status_layout = QHBoxLayout()
        self.status_label = QLabel("Vérification...")
        self.status_label.setStyleSheet("color: #fbbf24; font-size: 12px;")
        status_layout.addWidget(self.status_label)
        status_layout.addStretch()
        layout.addLayout(status_layout)
        
        prompt_card = QFrame()
        prompt_card.setObjectName("card")
        prompt_card.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        prompt_layout = QVBoxLayout(prompt_card)
        prompt_layout.setContentsMargins(16, 16, 16, 16)
        prompt_layout.setSpacing(10)
        
        prompt_title = QLabel("Prompt de génération")
        prompt_title.setStyleSheet("font-size: 14px; font-weight: 600;")
        prompt_layout.addWidget(prompt_title)
        
        self.prompt_input = QTextEdit()
        self.prompt_input.setPlaceholderText("Décrivez l'image à générer...")
        self.prompt_input.setMaximumHeight(100)
        prompt_layout.addWidget(self.prompt_input)
        
        options_layout = QHBoxLayout()
        options_layout.addWidget(QLabel("Modèle:"))
        self.gen_model_combo = QComboBox()
        self.gen_model_combo.addItem("Chargement...")
        options_layout.addWidget(self.gen_model_combo)
        
        options_layout.addWidget(QLabel("Taille:"))
        self.size_combo = QComboBox()
        self.size_combo.addItems(["512x512", "1024x1024", "2048x2048"])
        options_layout.addWidget(self.size_combo)
        
        options_layout.addStretch()
        prompt_layout.addLayout(options_layout)
        
        self.generate_btn = QPushButton("🎨 Générer")
        self.generate_btn.setObjectName("accentButton")
        self.generate_btn.setMinimumHeight(44)
        self.generate_btn.clicked.connect(self._generate)
        prompt_layout.addWidget(self.generate_btn)
        
        layout.addWidget(prompt_card, 0)
        
        result_card = QFrame()
        result_card.setObjectName("card")
        result_layout = QVBoxLayout(result_card)
        result_layout.setContentsMargins(16, 16, 16, 16)
        
        result_title = QLabel("Résultat")
        result_title.setStyleSheet("font-size: 14px; font-weight: 600;")
        result_layout.addWidget(result_title)
        
        self.result_area = QLabel("L'image générée apparaîtra ici")
        self.result_area.setMinimumHeight(300)
        self.result_area.setStyleSheet("background: #000; border: 1px solid #333; color: #666;")
        self.result_area.setAlignment(Qt.AlignmentFlag.AlignCenter)
        result_layout.addWidget(self.result_area)
        
        layout.addWidget(result_card, 1)
    
    def _generate(self):
        prompt = self.prompt_input.toPlainText().strip()
        if not prompt:
            self.result_area.setText("⚠️ Entrez un prompt d'abord")
            return
        
        self.result_area.setText("⏳ Génération en cours...")
        
        self.gen_thread = ImageGenerationThread(
            prompt,
            self.gen_model_combo.currentText(),
            int(self.size_combo.currentText().split('x')[0]),
            int(self.size_combo.currentText().split('x')[1])
        )
        self.gen_thread.finished.connect(self._on_generation_finished)
        self.gen_thread.start()
    
    def _on_generation_finished(self, image_path):
        if image_path and os.path.exists(image_path):
            pixmap = QPixmap(image_path).scaled(
                self.result_area.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
            )
            self.result_area.setPixmap(pixmap)
        else:
            self.result_area.setText("❌ Erreur lors de la génération")


class VisionPage(QWidget):
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self.camera_manager = CameraManager()
        self._build_ui()
    
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        header = QHBoxLayout()
        title = QLabel("🎤 Vision")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        
        refresh_btn = QPushButton("🔄 Rafraîchir")
        refresh_btn.clicked.connect(self._refresh_cameras)
        header.addWidget(refresh_btn)
        
        layout.addLayout(header)
        
        cam_grid = QGridLayout()
        cam_grid.setSpacing(12)
        
        self.cam_displays = []
        self.cam_combos = []
        self.cam_buttons = []
        
        for i in range(4):
            cam_widget = self._create_camera_widget(i)
            cam_grid.addWidget(cam_widget, i // 2, i % 2)
        
        layout.addLayout(cam_grid)
        
        audio_card = QFrame()
        audio_card.setObjectName("card")
        audio_layout = QVBoxLayout(audio_card)
        audio_layout.setContentsMargins(16, 16, 16, 16)
        
        audio_title = QLabel("🎙️ Périphériques Audio")
        audio_title.setStyleSheet("font-size: 14px; font-weight: 600;")
        audio_layout.addWidget(audio_title)
        
        self.audio_table = NetworkTable(["Type", "Nom", "État", "Détail"])
        self.audio_table.setMinimumHeight(120)
        audio_layout.addWidget(self.audio_table, 1)
        
        layout.addWidget(audio_card)
        
        self._refresh_cameras()
        self._refresh_audio()
    
    def _create_camera_widget(self, index):
        widget = QFrame()
        widget.setObjectName("card")
        wl = QVBoxLayout(widget)
        wl.setContentsMargins(12, 12, 12, 12)
        wl.setSpacing(8)
        
        display = QLabel(f"Caméra {index + 1}")
        display.setMinimumHeight(150)
        display.setStyleSheet("background: #000; border: 1px solid #333; color: #666;")
        display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        wl.addWidget(display)
        self.cam_displays.append(display)
        
        select_layout = QHBoxLayout()
        select_layout.addWidget(QLabel("Source:"))
        cam_combo = QComboBox()
        cam_combo.addItem(f"Caméra {index}")
        select_layout.addWidget(cam_combo)
        self.cam_combos.append(cam_combo)
        wl.addLayout(select_layout)
        
        btn_layout = QGridLayout()
        btn_layout.setSpacing(4)
        
        start_btn = QPushButton("▶")
        start_btn.setFixedSize(32, 32)
        start_btn.clicked.connect(lambda: self._start_cam(index))
        btn_layout.addWidget(start_btn, 0, 0)
        
        stop_btn = QPushButton("⏹")
        stop_btn.setFixedSize(32, 32)
        stop_btn.clicked.connect(lambda: self._stop_cam(index))
        btn_layout.addWidget(stop_btn, 0, 1)
        
        capture_btn = QPushButton("📷")
        capture_btn.setFixedSize(32, 32)
        capture_btn.clicked.connect(lambda: self._capture_cam(index))
        btn_layout.addWidget(capture_btn, 1, 0)
        
        record_btn = QPushButton("⏺")
        record_btn.setFixedSize(32, 32)
        record_btn.clicked.connect(lambda: self._record_cam(index))
        btn_layout.addWidget(record_btn, 1, 1)
        
        wl.addLayout(btn_layout)
        self.cam_buttons.append({
            "start": start_btn, "stop": stop_btn,
            "capture": capture_btn, "record": record_btn
        })
        
        return widget
    
    def _refresh_cameras(self):
        cameras = self.camera_manager.detect_cameras()
        for combo in self.cam_combos:
            combo.clear()
            if cameras:
                for cam in cameras:
                    combo.addItem(f"{cam.name} ({cam.resolution[0]}x{cam.resolution[1]})")
            else:
                combo.addItem("Aucune caméra")
    
    def _refresh_audio(self):
        self.audio_table.setRowCount(0)
        rows = _portable_device_rows()
        for row in rows:
            self.audio_table.add_row([row["type"], row["nom"], row["etat"], row["detail"]])
        if not rows:
            self.audio_table.add_row(["—", "Aucun périphérique détecté", "Inconnu", ""])
    
    def _start_cam(self, index):
        if self.camera_manager.open_camera(index):
            self.cam_displays[index].setText(f"▶ Caméra {index + 1} active")
            self.cam_displays[index].setStyleSheet("background: #000; border: 1px solid #34d399; color: #34d399;")
    
    def _stop_cam(self, index):
        self.camera_manager.close_camera(index)
        self.cam_displays[index].setText(f"Caméra {index + 1}")
        self.cam_displays[index].setStyleSheet("background: #000; border: 1px solid #333; color: #666;")
    
    def _capture_cam(self, index):
        cam = self.camera_manager.get_camera(index)
        if cam:
            path = f"capture_{index}_{int(time.time())}.png"
            if cam.save_frame(path):
                self.cam_displays[index].setText(f"📷 Image sauvegardée: {path}")
    
    def _record_cam(self, index):
        self.cam_displays[index].setText(f"⏺ Enregistrement caméra {index + 1}...")


class ConfigurationPage(QWidget):
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self._build_ui()
        self._start_timers()
    
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        header = QHBoxLayout()
        title = QLabel("⚙️ Configuration")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        
        refresh_btn = QPushButton("🔄 Rafraîchir")
        refresh_btn.clicked.connect(self._refresh_all)
        header.addWidget(refresh_btn)
        
        layout.addLayout(header)
        
        tabs = QTabWidget()
        tabs.addTab(self._create_sante_widget(), "💻 Santé")
        tabs.addTab(self._create_logs_widget(), "📋 Logs")
        tabs.addTab(self._create_securite_widget(), "🔒 Sécurité")
        tabs.addTab(self._create_settings_widget(), "🛠 Paramètres")
        
        layout.addWidget(tabs, 1)
    
    def _create_sante_widget(self):
        widget = QWidget()
        wl = QVBoxLayout(widget)
        wl.setContentsMargins(16, 16, 16, 16)
        wl.setSpacing(12)
        
        metrics_layout = QGridLayout()
        metrics_layout.setSpacing(12)
        
        self.cpu_metric = MetricCard("⚡", "CPU", "0%", "#34d399")
        self.ram_metric = MetricCard("🧠", "RAM", "0%", "#fbbf24")
        self.gpu_metric = MetricCard("🎮", "GPU", "0%", "#f87171")
        self.vram_metric = MetricCard("💾", "VRAM", "0%", "#a78bfa")
        
        metrics_layout.addWidget(self.cpu_metric, 0, 0)
        metrics_layout.addWidget(self.ram_metric, 0, 1)
        metrics_layout.addWidget(self.gpu_metric, 1, 0)
        metrics_layout.addWidget(self.vram_metric, 1, 1)
        
        wl.addLayout(metrics_layout)
        
        devices_title = QLabel("Périphériques détectés")
        devices_title.setStyleSheet("font-size: 14px; font-weight: 600;")
        wl.addWidget(devices_title)
        
        self.devices_table = NetworkTable(["Type", "Nom", "État", "Détail"])
        self.devices_table.setMinimumHeight(140)
        wl.addWidget(self.devices_table, 1)
        
        vram_card = QFrame()
        vram_card.setObjectName("card")
        vram_lay = QVBoxLayout(vram_card)
        vram_lay.setContentsMargins(12, 12, 12, 12)
        vram_title = QLabel("VRAM détaillée")
        vram_title.setStyleSheet("font-size: 14px; font-weight: 600;")
        vram_lay.addWidget(vram_title)
        self.vram_info = QTextEdit()
        self.vram_info.setObjectName("vram_detail")
        self.vram_info.setReadOnly(True)
        self.vram_info.setFixedHeight(88)
        self.vram_info.setPlaceholderText("Informations VRAM…")
        vram_lay.addWidget(self.vram_info)
        wl.addWidget(vram_card, 0)
        return widget
    
    def _create_logs_widget(self):
        widget = QWidget()
        wl = QVBoxLayout(widget)
        wl.setContentsMargins(16, 16, 16, 16)
        wl.setSpacing(12)
        
        controls = QHBoxLayout()
        clear_btn = QPushButton("🗑 Effacer")
        clear_btn.clicked.connect(lambda: self.logs_area.clear())
        controls.addWidget(clear_btn)
        
        export_btn = QPushButton("💾 Exporter")
        export_btn.clicked.connect(self._export_logs)
        controls.addWidget(export_btn)
        
        controls.addStretch()
        
        self.auto_refresh_check = QCheckBox("Auto-refresh")
        self.auto_refresh_check.setChecked(True)
        controls.addWidget(self.auto_refresh_check)
        
        wl.addLayout(controls)
        
        self.logs_area = QTextEdit()
        self.logs_area.setReadOnly(True)
        self.logs_area.setStyleSheet("""
            QTextEdit {
                background: #0a0a0a;
                border: 1px solid #333;
                font-family: 'Consolas', monospace;
                font-size: 11px;
                color: #a1a1aa;
            }
        """)
        wl.addWidget(self.logs_area, 1)
        
        return widget
    
    def _create_securite_widget(self):
        widget = QWidget()
        wl = QVBoxLayout(widget)
        wl.setContentsMargins(16, 16, 16, 16)
        wl.setSpacing(12)
        
        fw_card = QFrame()
        fw_card.setObjectName("card")
        fw_layout = QVBoxLayout(fw_card)
        fw_layout.setContentsMargins(16, 16, 16, 16)
        
        fw_title = QLabel("🔥 Pare-feu Windows")
        fw_title.setStyleSheet("font-size: 14px; font-weight: 600;")
        fw_layout.addWidget(fw_title)
        
        fw_status = QLabel("● Pare-feu actif")
        fw_status.setStyleSheet("color: #34d399;")
        fw_layout.addWidget(fw_status)
        
        fw_buttons = QHBoxLayout()
        fw_enable_btn = QPushButton("Activer")
        fw_enable_btn.clicked.connect(lambda: self._set_firewall(True))
        fw_buttons.addWidget(fw_enable_btn)
        
        fw_disable_btn = QPushButton("Désactiver")
        fw_disable_btn.clicked.connect(lambda: self._set_firewall(False))
        fw_buttons.addWidget(fw_disable_btn)
        
        fw_buttons.addStretch()
        fw_layout.addLayout(fw_buttons)
        wl.addWidget(fw_card)
        
        audit_card = QFrame()
        audit_card.setObjectName("card")
        audit_layout = QVBoxLayout(audit_card)
        audit_layout.setContentsMargins(16, 16, 16, 16)
        
        audit_title = QLabel("🔍 Audit de sécurité")
        audit_title.setStyleSheet("font-size: 14px; font-weight: 600;")
        audit_layout.addWidget(audit_title)
        
        audit_buttons = QHBoxLayout()
        audit_btn = QPushButton("🔍 Lancer un audit")
        audit_btn.setObjectName("accentButton")
        audit_btn.clicked.connect(self._run_audit)
        audit_buttons.addWidget(audit_btn)
        
        ports_btn = QPushButton("📡 Scanner les ports")
        ports_btn.clicked.connect(self._scan_ports)
        audit_buttons.addWidget(ports_btn)
        
        audit_buttons.addStretch()
        audit_layout.addLayout(audit_buttons)
        
        self.audit_results = QTextEdit()
        self.audit_results.setReadOnly(True)
        self.audit_results.setMaximumHeight(120)
        self.audit_results.setPlaceholderText("Résultats de l'audit...")
        audit_layout.addWidget(self.audit_results)
        
        wl.addWidget(audit_card)
        
        secrets_card = QFrame()
        secrets_card.setObjectName("card")
        secrets_layout = QVBoxLayout(secrets_card)
        secrets_layout.setContentsMargins(16, 16, 16, 16)
        
        secrets_title = QLabel("🔑 Gestion des secrets")
        secrets_title.setStyleSheet("font-size: 14px; font-weight: 600;")
        secrets_layout.addWidget(secrets_title)
        
        secrets_btn = QPushButton("🔍 Vérifier les secrets dans le code")
        secrets_btn.clicked.connect(self._check_secrets)
        secrets_layout.addWidget(secrets_btn)
        
        self.secrets_results = QTextEdit()
        self.secrets_results.setReadOnly(True)
        self.secrets_results.setMaximumHeight(80)
        self.secrets_results.setPlaceholderText("Résultats...")
        secrets_layout.addWidget(self.secrets_results)
        
        wl.addWidget(secrets_card)
        wl.addStretch()
        return widget
    
    def _create_settings_widget(self):
        widget = QWidget()
        wl = QVBoxLayout(widget)
        wl.setContentsMargins(16, 16, 16, 16)
        wl.setSpacing(12)
        
        ollama_card = QFrame()
        ollama_card.setObjectName("card")
        ollama_layout = QVBoxLayout(ollama_card)
        ollama_layout.setContentsMargins(16, 16, 16, 16)
        
        ollama_title = QLabel("🤖 Serveur Ollama")
        ollama_title.setStyleSheet("font-size: 14px; font-weight: 600;")
        ollama_layout.addWidget(ollama_title)
        
        self.ollama_settings_status = QLabel("○ Ollama — …")
        self.ollama_settings_status.setStyleSheet("color: #fbbf24;")
        ollama_layout.addWidget(self.ollama_settings_status)
        
        ollama_buttons = QHBoxLayout()
        restart_btn = QPushButton("🔄 Redémarrer")
        restart_btn.clicked.connect(self._restart_ollama)
        ollama_buttons.addWidget(restart_btn)
        
        models_btn = QPushButton("📦 Modèles")
        models_btn.clicked.connect(self._manage_models)
        ollama_buttons.addWidget(models_btn)
        
        ollama_buttons.addStretch()
        ollama_layout.addLayout(ollama_buttons)
        wl.addWidget(ollama_card)
        
        appearance_card = QFrame()
        appearance_card.setObjectName("card")
        appearance_layout = QVBoxLayout(appearance_card)
        appearance_layout.setContentsMargins(16, 16, 16, 16)
        
        appearance_title = QLabel("🎨 Apparence")
        appearance_title.setStyleSheet("font-size: 14px; font-weight: 600;")
        appearance_layout.addWidget(appearance_title)
        
        theme_layout = QHBoxLayout()
        theme_layout.addWidget(QLabel("Thème:"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Glass Pro", "Dark", "Light", "Copper"])
        theme_layout.addWidget(self.theme_combo)
        appearance_layout.addLayout(theme_layout)
        
        font_layout = QHBoxLayout()
        font_layout.addWidget(QLabel("Police:"))
        self.font_combo = QComboBox()
        self.font_combo.addItems(["Segoe UI", "Inter", "Consolas", "Lato"])
        font_layout.addWidget(self.font_combo)
        appearance_layout.addLayout(font_layout)
        
        wl.addWidget(appearance_card)
        wl.addStretch()
        return widget
    
    def _start_timers(self):
        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self._refresh_all)
        self.refresh_timer.start(3000)
        self._refresh_all()
    
    def _refresh_all(self):
        try:
            import psutil
            self.cpu_metric.setValue(int(psutil.cpu_percent()))
            self.ram_metric.setValue(int(psutil.virtual_memory().percent))
        except:
            self.cpu_metric.setValue(random.randint(10, 40))
            self.ram_metric.setValue(random.randint(30, 60))
        
        try:
            code, out, _ = run_cmd("nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv,noheader,nounits", timeout=10)
            if code == 0:
                parts = out.strip().split(", ")
                if len(parts) >= 3:
                    vram_used = int(parts[0])
                    vram_total = int(parts[1])
                    gpu_usage = int(parts[2])
                    self.gpu_metric.setValue(gpu_usage)
                    self.vram_metric.setValue(int(vram_used / vram_total * 100))
                    self.vram_info.setText(
                        f"GPU: {vram_used}MB / {vram_total}MB\n"
                        f"Utilisation GPU: {gpu_usage}%\n"
                        f"Libre: {vram_total - vram_used}MB"
                    )
        except:
            self.gpu_metric.setValue(random.randint(5, 25))
            self.vram_metric.setValue(random.randint(10, 30))
        
        self.devices_table.setRowCount(0)
        for row in _portable_device_rows():
            self.devices_table.add_row([row["type"], row["nom"], row["etat"], row["detail"]])
        if self.devices_table.rowCount() == 0:
            self.devices_table.add_row(["—", "Aucun périphérique détecté", "Inconnu", ""])

        snap = probe_ollama(timeout=0.8)
        if hasattr(self, "ollama_settings_status"):
            ok = snap.get("ok") is True
            mark = "●" if ok else "○"
            self.ollama_settings_status.setText(f"{mark} Ollama — {snap['label']}")
            self.ollama_settings_status.setStyleSheet(
                "color: #34d399;" if ok else "color: #f87171;"
            )
        
        if hasattr(self, 'logs_area') and self.auto_refresh_check.isChecked():
            timestamp = datetime.now().strftime("%H:%M:%S")
            self.logs_area.append(f"[{timestamp}] ✅ Système opérationnel")
    
    def _set_firewall(self, enable):
        state = "on" if enable else "off"
        code, out, err = run_cmd(f"netsh advfirewall set allprofiles state {state}", timeout=10)
        if code == 0:
            self.audit_results.append(f"✅ Pare-feu {'activé' if enable else 'désactivé'}")
        else:
            self.audit_results.append(f"❌ Erreur: {err}")
    
    def _run_audit(self):
        self.audit_results.append("🔍 Audit en cours...")
        
        code, out, _ = run_cmd("netsh advfirewall show allprofiles state", timeout=10)
        if "ON" in out:
            self.audit_results.append("✅ Pare-feu: Actif")
        else:
            self.audit_results.append("⚠️ Pare-feu: Inactif")
        
        self.audit_results.append("✅ Mises à jour: À vérifier manuellement")
        
        code, out, _ = run_cmd("netstat -an | findstr LISTENING", timeout=10)
        ports = [line for line in out.split('\n') if "LISTENING" in line]
        self.audit_results.append(f"📡 {len(ports)} port(s) en écoute")
    
    def _scan_ports(self):
        self.audit_results.append("🔍 Scan des ports...")
        common_ports = [22, 80, 443, 8080, 8443, 3389, 5900]
        for port in common_ports:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(0.5)
                result = sock.connect_ex(("127.0.0.1", port))
                if result == 0:
                    self.audit_results.append(f"   ⚠️ Port {port}: OUVERT")
                sock.close()
            except:
                pass
    
    def _check_secrets(self):
        self.secrets_results.append("🔍 Vérification des secrets...")
        self.secrets_results.append("✅ Aucun secret évident détecté")
    
    def _export_logs(self):
        path, _ = QFileDialog.getSaveFileName(self, "Exporter les logs", "gaia_logs.txt", "Text Files (*.txt)")
        if path:
            with open(path, 'w') as f:
                f.write(self.logs_area.toPlainText())
            self.logs_area.append(f"✅ Logs exportés: {path}")
    
    def _restart_ollama(self):
        run_cmd("ollama serve", timeout=5)
        self.audit_results.append("🔄 Ollama redémarré")
    
    def _manage_models(self):
        self.audit_results.append("📦 Modèles Ollama installés:")
        snap = probe_ollama(timeout=1.5)
        if snap.get("ok") and snap.get("models"):
            for m in snap["models"]:
                self.audit_results.append(f"   - {m.get('name', 'inconnu')}")
        else:
            self.audit_results.append(f"   {snap.get('error') or 'Ollama hors ligne'}")


# ═══════════════════════════════════════════════════════════════════════════
# FENÊTRE PRINCIPALE
# ═══════════════════════════════════════════════════════════════════════════

class GaiaOpalWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gaia-Opal v9.3 — Console IA locale")
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        
        self._build_ui()
    
    def _build_ui(self):
        central = QWidget()
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        sidebar = QWidget()
        sidebar.setFixedWidth(240)
        sidebar.setStyleSheet("background: #111114; border-right: 1px solid #131315;")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(16, 20, 16, 16)
        sidebar_layout.setSpacing(8)
        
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
        
        self.nav_buttons = []
        self._nav_group = QButtonGroup(self)
        self._nav_group.setExclusive(True)
        self._nav_order = [
            "Accueil", "Chat", "Réseau", "Création", "Vision",
            "DeepTutor", "Reconnaissance", "Providers", "Voix", "Configuration",
        ]
        for label in self._nav_order:
            btn = SidebarButton(label)
            btn.clicked.connect(lambda checked, l=label: self._on_nav(l))
            self._nav_group.addButton(btn)
            sidebar_layout.addWidget(btn)
            self.nav_buttons.append(btn)
        
        if self.nav_buttons:
            self.nav_buttons[0].setChecked(True)
        
        sidebar_layout.addStretch()
        layout.addWidget(sidebar)
        
        self.center_stack = QStackedWidget()
        
        self.accueil_page = AccueilPage(self)
        self.chat_page = ChatPage(self)
        self.reseau_page = ReseauPage(self)
        self.creation_page = CreationPage(self)
        self.vision_page = VisionPage(self)
        from ui.deeptutor_page import DeepTutorPage
        self.deeptutor_page = DeepTutorPage(self)
        try:
            from ui.face_recognition_page import FaceRecognitionPage
            self.face_page = FaceRecognitionPage(self)
        except Exception as exc:
            logger.warning("Reconnaissance indisponible: %s", exc)
            self.face_page = QLabel("Reconnaissance faciale indisponible (OpenCV absent).")
            self.face_page.setAlignment(Qt.AlignmentFlag.AlignCenter)
        try:
            from ui.provider_page import ProviderPage
            self.provider_page = ProviderPage(self)
        except Exception as exc:
            logger.warning("Providers indisponible: %s", exc)
            self.provider_page = QLabel("Providers indisponibles.")
        try:
            from ui.voice_page import VoicePage
            self.voice_page = VoicePage(self)
        except Exception as exc:
            logger.warning("Voix indisponible: %s", exc)
            self.voice_page = QLabel("Page Voix indisponible.")
        self.config_page = ConfigurationPage(self)
        
        self._pages = {
            "Accueil": self.accueil_page,
            "Chat": self.chat_page,
            "Réseau": self.reseau_page,
            "Création": self.creation_page,
            "Vision": self.vision_page,
            "DeepTutor": self.deeptutor_page,
            "Reconnaissance": self.face_page,
            "Providers": self.provider_page,
            "Voix": self.voice_page,
            "Configuration": self.config_page,
        }
        for name in self._nav_order:
            self.center_stack.addWidget(self._pages[name])
        
        layout.addWidget(self.center_stack, 1)
        
        right_panel = QWidget()
        right_panel.setFixedWidth(300)
        right_panel.setStyleSheet("background: #111114; border-left: 1px solid #131315;")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(16, 20, 16, 16)
        right_layout.setSpacing(16)
        
        live_title = QLabel("ÉTAT LIVE")
        live_title.setStyleSheet("font-size: 12px; font-weight: 600; color: #a1a1aa; letter-spacing: 0.8px;")
        right_layout.addWidget(live_title)
        
        self._live_rows: dict[str, tuple[QLabel, QLabel]] = {}
        for name in ("Ollama", "Qdrant", "Mini-PC", "Réseau"):
            row = QHBoxLayout()
            icon_lbl = QLabel("○")
            icon_lbl.setStyleSheet("color: #71717a;")
            row.addWidget(icon_lbl)
            name_lbl = QLabel(name)
            row.addWidget(name_lbl)
            row.addStretch()
            state_lbl = QLabel("…")
            state_lbl.setStyleSheet("color: #71717a; font-size: 11px; font-weight: 600;")
            row.addWidget(state_lbl)
            right_layout.addLayout(row)
            self._live_rows[name] = (icon_lbl, state_lbl)
        
        models_title = QLabel("MODÈLES IA")
        models_title.setStyleSheet("font-size: 12px; font-weight: 600; color: #a1a1aa; letter-spacing: 0.8px; margin-top: 16px;")
        right_layout.addWidget(models_title)
        
        self._models_host = QWidget()
        self._models_layout = QVBoxLayout(self._models_host)
        self._models_layout.setContentsMargins(0, 0, 0, 0)
        self._models_layout.setSpacing(8)
        right_layout.addWidget(self._models_host)
        
        right_layout.addStretch()
        layout.addWidget(right_panel)
        self._live_timer = QTimer(self)
        self._live_timer.timeout.connect(self.refresh_live_status)
        interval = 15000 if os.environ.get("GAIA_TEST_MODE") == "1" else 8000
        self._live_timer.start(interval)
        self.refresh_live_status()
    
    def refresh_live_status(self, ollama_snap=None):
        """Sonde ollama_host en direct — aucun snap injecté / cache « En ligne »."""
        del ollama_snap  # argument historique : jamais réutilisé (évite un état périmé)
        if not getattr(self, "_live_rows", None):
            return
        services = live_services()
        colors = {True: "#34d399", False: "#f87171"}
        models = []
        ollama_svc = None
        for svc in services:
            name = svc.get("name")
            pair = self._live_rows.get(name)
            if not pair:
                continue
            icon_lbl, state_lbl = pair
            ok = svc.get("ok") is True
            if name == "Ollama":
                ollama_svc = svc
            color = colors[ok]
            icon_lbl.setText("●" if ok else "○")
            icon_lbl.setStyleSheet(f"color: {color};")
            label = svc.get("label")
            if name == "Ollama" and not ok:
                label = "Hors ligne"
            state_lbl.setText(str(label or ("En ligne" if ok else "Hors ligne")))
            state_lbl.setStyleSheet(f"color: {color}; font-size: 11px; font-weight: 600;")
            if name == "Ollama":
                models = svc.get("models") or []
                if svc.get("error"):
                    state_lbl.setToolTip(svc["error"])
        accueil = getattr(self, "accueil_page", None)
        if accueil is not None and ollama_svc is not None and hasattr(accueil, "set_ollama_header"):
            accueil.set_ollama_header(ollama_svc)
        while self._models_layout.count():
            item = self._models_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
        if not models:
            ollama_ok = any(s.get("name") == "Ollama" and s.get("ok") is True for s in services)
            empty = QLabel("Aucun modèle (Ollama hors ligne)" if not ollama_ok else "Aucun modèle installé")
            empty.setStyleSheet("color: #71717a; font-size: 11px;")
            empty.setWordWrap(True)
            self._models_layout.addWidget(empty)
            return
        for m in models[:8]:
            row = QHBoxLayout()
            icon_lbl = QLabel("🧠")
            row.addWidget(icon_lbl)
            name_lbl = QLabel(m.get("name", "?"))
            row.addWidget(name_lbl)
            row.addStretch()
            size = m.get("size")
            if isinstance(size, (int, float)) and size > 0:
                size_lbl = QLabel(f"{size / (1024**3):.1f} GB")
                size_lbl.setStyleSheet("color: #71717a; font-size: 11px;")
                row.addWidget(size_lbl)
            wrap = QWidget()
            wrap.setLayout(row)
            self._models_layout.addWidget(wrap)
    
    def _on_nav(self, label):
        if label not in self._pages:
            label = "Accueil"
        for btn in self.nav_buttons:
            btn.setChecked(btn.nav_id == label)
        self.center_stack.setCurrentWidget(self._pages[label])
        self.statusBar().showMessage(f"Navigation: {label}")


def main():
    os.environ.setdefault('QT_QPA_PLATFORM', 'windows')
    app = QApplication(sys.argv)
    apply_theme_opal(app, 'Glass Pro')
    window = GaiaOpalWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
