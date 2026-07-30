"""apps/voice/panel.py — Voix (devices audio + TTS)."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLineEdit, QListWidget, QPushButton, QPlainTextEdit

from apps.base import BaseAppPanel


class VoicePanel(BaseAppPanel):
    APP_ID = "voice"
    APP_TITLE = "Voix"
    APP_DESCRIPTION = "Micros / enceintes + TTS Piper local"
    APP_ICON = "🎙"

    def build_ui(self):
        self.devices = QListWidget()
        self.body_layout.addWidget(self.devices, 1)
        row = QHBoxLayout()
        self.text = QLineEdit()
        self.text.setPlaceholderText("Texte à dire…")
        self.btn_speak = QPushButton("Parler")
        self.btn_speak.clicked.connect(self._speak)
        self.btn_list = QPushButton("Lister devices")
        self.btn_list.clicked.connect(self.refresh)
        row.addWidget(self.text, 1)
        row.addWidget(self.btn_speak)
        row.addWidget(self.btn_list)
        self.body_layout.addLayout(row)
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setMaximumHeight(120)
        self.body_layout.addWidget(self.log)
        self.refresh()

    def refresh(self):
        r = self.call_tool("list_audio_devices")
        self.devices.clear()
        data = r.get("result") if isinstance(r, dict) and "result" in r else r
        if isinstance(data, dict) and data.get("ok") is False:
            self.set_status(str(data.get("error")), error=True)
            return
        # list_audio_devices peut renvoyer dict {input, output} ou enveloppe
        payload = data.get("result", data) if isinstance(data, dict) else data
        if isinstance(payload, dict):
            for kind in ("input", "output", "micros", "enceintes"):
                for d in payload.get(kind) or []:
                    name = d if isinstance(d, str) else d.get("name", str(d))
                    self.devices.addItem(f"[{kind}] {name}")
            self.set_status(f"Devices: {self.devices.count()}")
        else:
            self.log.setPlainText(self.fmt_json(r))
            self.set_status("Liste devices reçue")

    def _speak(self):
        txt = self.text.text().strip()
        if not txt:
            self.set_status("Saisis un texte", error=True)
            return
        r = self.call_tool("speak", text=txt)
        self.log.setPlainText(self.fmt_json(r))
        self.show_result(r, "TTS demandé (si audio indisponible → voir log)")
