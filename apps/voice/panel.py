"""Voice app panel — vue simple."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLineEdit, QListWidget

from apps.base import BaseAppPanel
from ui.studio_flow_bar import attach_studio_flow


class VoicePanel(BaseAppPanel):
    APP_ID = "voice"
    TITLE = "Voix"
    DESCRIPTION = "Ga-ia vous parle — synthèse vocale locale."
    ICON = "🔊"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        attach_studio_flow(self, "voice")
        row = QHBoxLayout()
        self.text = QLineEdit()
        self.text.setPlaceholderText("Texte à dire à voix haute…")
        self.text.returnPressed.connect(self._speak)
        row.addWidget(self.text, 1)
        self.body_layout.addLayout(row)

        self.add_action_row(
            [("🔊 Parler", self._speak), ("🎤 Périphériques", self._devices)],
            [("Transcription cloud", self._stt_hf)],
            tooltip_map={
                "🔊 Parler": "Lire le texte à voix haute (synthèse vocale)",
                "🎤 Périphériques": "Lister les périphériques audio",
                "Transcription cloud": "Transcrire un audio via le cloud HF",
            },
        )

        self.device_list = QListWidget()
        self.device_list.setMaximumHeight(80)
        self.device_list.setVisible(False)
        self.body_layout.addWidget(self.device_list)

        self.install_simple_result_area("Saisissez un texte puis cliquez « Parler ».")

    def refresh(self) -> None:
        self._devices()

    def _speak(self) -> None:
        t = self.text.text().strip() or "Bonjour, je suis Gaia."
        self.present_result("Synthèse vocale", self.call_tool("speak", text=t))

    def _devices(self) -> None:
        res = self.call_tool("list_audio_devices")
        self.device_list.clear()
        if res.get("ok"):
            devs = res.get("result") or res.get("devices") or []
            if isinstance(devs, dict):
                devs = devs.get("devices", [])
            for d in devs[:8]:
                self.device_list.addItem(str(d) if not isinstance(d, dict) else d.get("name", str(d)))
            self.device_list.setVisible(bool(devs))
        self.present_result("Périphériques audio", res)

    def _stt_hf(self) -> None:
        self.present_result("Transcription cloud", self.call_tool("hf_transcribe", audio_path=""))
