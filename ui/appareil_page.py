"""ui/appareil_page.py — Appareil : Caméra / Reconnaissance / Micro."""
from __future__ import annotations

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTabWidget, QHBoxLayout


class AppareilPage(QWidget):
    def __init__(self, main_window, camera_widget: QWidget, face_widget: QWidget, mic_widget: QWidget, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self.camera_widget = camera_widget
        self.face_widget = face_widget
        self.mic_widget = mic_widget
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        head = QHBoxLayout()
        title = QLabel("📷 Appareil")
        title.setObjectName("title")
        head.addWidget(title)
        head.addStretch()
        layout.addLayout(head)
        hint = QLabel("Capteurs locaux — Caméra · Reconnaissance · Micro (TTS/STT)")
        hint.setObjectName("muted")
        layout.addWidget(hint)
        tabs = QTabWidget()
        tabs.addTab(camera_widget, "1 · Caméra")
        tabs.addTab(face_widget, "2 · Reconnaissance")
        tabs.addTab(mic_widget, "3 · Micro / Voix")
        layout.addWidget(tabs, 1)
        self.tabs = tabs

    def refresh(self):
        w = self.tabs.currentWidget()
        for name in ("_refresh_cameras", "_refresh_mics", "_refresh_status", "refresh"):
            fn = getattr(w, name, None)
            if callable(fn):
                fn()
                return
