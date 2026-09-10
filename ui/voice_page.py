"""Page Voix pour Gaia-Opal."""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QTextEdit,
    QTabWidget, QLineEdit, QTableWidget, QTableWidgetItem, QHeaderView,
    QGroupBox, QFormLayout, QComboBox, QMessageBox, QFileDialog, QSlider
)
from PyQt6.QtCore import Qt, QTimer

from modules.voice_engine import voice_engine


class VoicePage(QWidget):
    """Page du module Voix (TTS + STT)."""
    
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
        title = QLabel("🎙️ Voix")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        
        self.status_label = QLabel("Vérification...")
        self.status_label.setStyleSheet("color: #fbbf24; font-size: 12px;")
        header.addWidget(self.status_label)
        layout.addLayout(header)
        
        # Onglets
        tabs = QTabWidget()
        
        tabs.addTab(self._create_tts_widget(), "🔊 Synthèse (TTS)")
        tabs.addTab(self._create_stt_widget(), "🎤 Reconnaissance (STT)")
        tabs.addTab(self._create_voices_widget(), "🗣 Voix disponibles")
        
        layout.addWidget(tabs, 1)
    
    def _check_availability(self):
        """Vérifie la disponibilité des moteurs vocaux."""
        available = []
        
        try:
            import edge_tts
            available.append("edge-tts")
        except ImportError:
            pass
        
        try:
            import pyttsx3
            available.append("pyttsx3")
        except ImportError:
            pass
        
        try:
            import whisper
            available.append("whisper")
        except ImportError:
            pass
        
        if available:
            self.status_label.setText(f"✅ {', '.join(available)} disponibles")
            self.status_label.setStyleSheet("color: #34d399; font-size: 12px;")
        else:
            self.status_label.setText("❌ Aucun moteur vocal installé")
            self.status_label.setStyleSheet("color: #f87171; font-size: 12px;")
    
    def _create_tts_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Zone de texte
        layout.addWidget(QLabel("Texte à synthétiser:"))
        
        self.tts_text = QTextEdit()
        self.tts_text.setPlaceholderText("Entrez le texte que vous souhaitez entendre...")
        self.tts_text.setMaximumHeight(150)
        layout.addWidget(self.tts_text)
        
        # Options
        options = QHBoxLayout()
        
        options.addWidget(QLabel("Méthode:"))
        self.tts_method = QComboBox()
        self.tts_method.addItems(["edge-tts", "pyttsx3"])
        options.addWidget(self.tts_method)
        
        options.addWidget(QLabel("Voix:"))
        self.tts_voice = QComboBox()
        voices = voice_engine.get_available_voices()
        for v in voices:
            self.tts_voice.addItem(f"{v['name']} ({v['gender']})", v["id"])
        options.addWidget(self.tts_voice)
        
        options.addStretch()
        layout.addLayout(options)
        
        # Bouton synthétiser
        tts_btn = QPushButton("🔊 Synthétiser")
        tts_btn.setObjectName("accentButton")
        tts_btn.clicked.connect(self._synthesize)
        layout.addWidget(tts_btn)
        
        # Statut
        self.tts_status = QLabel("Prêt")
        self.tts_status.setStyleSheet("color: #a1a1aa;")
        layout.addWidget(self.tts_status)
        
        layout.addStretch()
        return widget
    
    def _create_stt_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Options
        options = QHBoxLayout()
        
        options.addWidget(QLabel("Méthode:"))
        self.stt_method = QComboBox()
        self.stt_method.addItems(["whisper", "windows"])
        options.addWidget(self.stt_method)
        
        options.addWidget(QLabel("Durée (s):"))
        self.stt_duration = QSlider(Qt.Orientation.Horizontal)
        self.stt_duration.setMinimum(1)
        self.stt_duration.setMaximum(30)
        self.stt_duration.setValue(5)
        options.addWidget(self.stt_duration)
        
        self.duration_label = QLabel("5s")
        options.addWidget(self.duration_label)
        self.stt_duration.valueChanged.connect(lambda v: self.duration_label.setText(f"{v}s"))
        
        options.addStretch()
        layout.addLayout(options)
        
        # Bouton enregistrer
        stt_btn = QPushButton("🎤 Enregistrer")
        stt_btn.setObjectName("accentButton")
        stt_btn.clicked.connect(self._record)
        layout.addWidget(stt_btn)
        
        # Résultat
        layout.addWidget(QLabel("Transcription:"))
        self.stt_result = QTextEdit()
        self.stt_result.setReadOnly(True)
        self.stt_result.setPlaceholderText("La transcription apparaîtra ici...")
        layout.addWidget(self.stt_result)
        
        return widget
    
    def _create_voices_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Tableau des voix
        self.voices_table = QTableWidget()
        self.voices_table.setHorizontalHeaderLabels(["ID", "Nom", "Genre"])
        self.voices_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.voices_table)
        
        # Rafraîchir
        refresh_btn = QPushButton("🔄 Rafraîchir")
        refresh_btn.clicked.connect(self._refresh_voices)
        layout.addWidget(refresh_btn)
        
        self._refresh_voices()
        return widget
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Actions
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _synthesize(self):
        """Synthétise le texte en parole."""
        text = self.tts_text.toPlainText().strip()
        if not text:
            QMessageBox.warning(self, "Erreur", "Entrez du texte")
            return
        
        method = self.tts_method.currentText()
        voice_id = self.tts_voice.currentData()
        
        self.tts_status.setText("⏳ Synthèse en cours...")
        self.tts_status.setStyleSheet("color: #fbbf24;")
        
        try:
            if method == "edge-tts":
                import asyncio
                asyncio.run(voice_engine.speak_edge_tts(text, voice_id))
            else:
                voice_engine.speak_pyttsx3(text)
            
            self.tts_status.setText("✅ Synthèse terminée")
            self.tts_status.setStyleSheet("color: #34d399;")
        except Exception as e:
            self.tts_status.setText(f"❌ Erreur: {e}")
            self.tts_status.setStyleSheet("color: #f87171;")
    
    def _record(self):
        """Enregistre et transcrit l'audio."""
        method = self.stt_method.currentText()
        duration = self.stt_duration.value()
        
        self.stt_result.setText("⏳ Enregistrement en cours...")
        
        try:
            text = voice_engine.listen(duration, method)
            if text:
                self.stt_result.setText(text)
            else:
                self.stt_result.setText("❌ Aucun texte détecté")
        except Exception as e:
            self.stt_result.setText(f"❌ Erreur: {e}")
    
    def _refresh_voices(self):
        """Rafraîchit la liste des voix."""
        self.voices_table.setRowCount(0)
        voices = voice_engine.get_available_voices()
        
        for v in voices:
            row = self.voices_table.rowCount()
            self.voices_table.insertRow(row)
            self.voices_table.setItem(row, 0, QTableWidgetItem(v.get("id", "")))
            self.voices_table.setItem(row, 1, QTableWidgetItem(v.get("name", "")))
            self.voices_table.setItem(row, 2, QTableWidgetItem(v.get("gender", "")))
