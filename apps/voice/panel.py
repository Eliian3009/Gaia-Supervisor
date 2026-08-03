"""Voice app panel."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLineEdit, QListWidget, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel


class VoicePanel(BaseAppPanel):
    APP_ID = "voice"
    TITLE = "Voix"
    DESCRIPTION = "Périphériques audio et synthèse vocale locale."
    ICON = "🔊"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        row = QHBoxLayout()
        self.text = QLineEdit()
        self.text.setPlaceholderText("Texte à prononcer")
        row.addWidget(self.text, 1)
        devices = QPushButton("Audio devices")
        devices.clicked.connect(self._devices)
        row.addWidget(devices)
        speak = QPushButton("Speak")
        speak.clicked.connect(self._speak)
        row.addWidget(speak)
        self.body_layout.addLayout(row)
        self.device_list = QListWidget()
        self.body_layout.addWidget(self.device_list)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.body_layout.addWidget(self.output, 1)

    def refresh(self) -> None:
        self._devices()

    def _devices(self) -> None:
        res = self.call_tool("list_audio_devices")
        self.device_list.clear()
        data = res.get("result") if res.get("ok") else {}
        if not isinstance(data, dict):
            data = res if res.get("ok") else {}
        for group in ("mics", "speakers"):
            for dev in (data or {}).get(group, []) or []:
                if isinstance(dev, dict):
                    self.device_list.addItem(f"{group}: #{dev.get('index')} {dev.get('name')}")
                else:
                    self.device_list.addItem(f"{group}: {dev}")
        self.show_tool_result(res, title="Peripheriques audio", output=self.output)

    def _speak(self) -> None:
        text = self.text.text().strip()
        res = self.call_tool("speak", text=text)
        self.show_tool_result(res, title=f"Synthese: {text[:40] or '(vide)'}", output=self.output)
