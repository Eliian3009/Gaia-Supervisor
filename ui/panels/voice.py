"""ui/panels/voice.py — VoicePanel : écoute micro -> STT -> LLM -> TTS (M3).

Migré depuis gaia_opal_panels.py. URLs serveur via gaia_common.cfg (pas de port en dur).
"""
import threading
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit, QLineEdit
)
from PyQt6.QtCore import Qt, QTimer

from ui.themes import get_t
from ui.panels.base import PanelBase
import gaia_common as gc


def _server_base():
    host = gc.cfg("server_host", "127.0.0.1")
    port = gc.cfg("server_port", 8001)
    return f"http://{host}:{port}"


class VoicePanel(PanelBase):
    """Panneau voix : écoute micro -> STT -> LLM -> TTS"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("voice")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        t = get_t()
        title = QLabel("🎤  Voix Locale (M3 - STT/TTS)")
        title.setStyleSheet(f"font-size:14px; font-weight:600; color:{t['accent']};")
        layout.addWidget(title)

        # Contrôles
        ctrl = QHBoxLayout()
        self.btn_listen = QPushButton("🎤 ÉCOUTER")
        self.btn_listen.setObjectName("primary")
        self.btn_stop = QPushButton("■ STOP")
        self.btn_stop.setObjectName("primary")
        self.btn_test = QPushButton("🧪 TEST TTS")
        self.btn_speak = QPushButton("🔊 PARLER")
        ctrl.addWidget(self.btn_listen)
        ctrl.addWidget(self.btn_stop)
        ctrl.addWidget(self.btn_test)
        ctrl.addWidget(self.btn_speak)
        ctrl.addStretch()
        layout.addLayout(ctrl)

        # Transcript
        self.transcript = QTextEdit()
        self.transcript.setReadOnly(True)
        self.transcript.setMaximumHeight(120)
        self.transcript.setPlaceholderText("Transcription en temps réel...")
        self.transcript.setStyleSheet(f"""
            QTextEdit {{ background:{t['panel2']}; color:{t['ink']};
                border:1px solid {t['line']}; border-radius:6px; padding:8px;
                font-family:'Consolas',monospace; font-size:12px; }}
        """)
        layout.addWidget(QLabel("📝 Transcript :"))
        layout.addWidget(self.transcript)

        # Réponse Gaia
        self.reply = QTextEdit()
        self.reply.setReadOnly(True)
        self.reply.setMaximumHeight(100)
        self.reply.setPlaceholderText("Réponse de Gaia...")
        self.reply.setStyleSheet(f"""
            QTextEdit {{ background:{t['panel']}; color:{t['accent']};
                border:1px solid {t['accent']}; border-radius:6px; padding:8px;
                font-family:'Consolas',monospace; font-size:12px; }}
        """)
        layout.addWidget(QLabel("🤖 Réponse Gaia :"))
        layout.addWidget(self.reply)

        # Input texte pour TTS direct
        tts_row = QHBoxLayout()
        self.tts_input = QLineEdit()
        self.tts_input.setPlaceholderText("Texte à dire (TTS direct)...")
        self.btn_tts = QPushButton("🔊 DIRE")
        self.btn_tts.setObjectName("primary")
        tts_row.addWidget(self.tts_input)
        tts_row.addWidget(self.btn_tts)
        layout.addLayout(tts_row)

        # Connexions
        self.btn_listen.clicked.connect(self.start_listen)
        self.btn_stop.clicked.connect(self.stop_listen)
        self.btn_test.clicked.connect(self.test_voice)
        self.btn_speak.clicked.connect(lambda: self.speak_reply())
        self.btn_tts.clicked.connect(self.tts_direct)
        self.tts_input.returnPressed.connect(self.tts_direct)

    def start_listen(self):
        self._call_api("POST", "/api/voice/start")
        self.transcript.append("🎤 Écoute démarrée...")
        self.btn_listen.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self._poll_transcript()

    def stop_listen(self):
        self._call_api("POST", "/api/voice/stop")
        self.transcript.append("■ Écoute arrêtée")
        self.btn_listen.setEnabled(True)
        self.btn_stop.setEnabled(False)

    def _poll_transcript(self):
        def _do():
            data = self._call_api("GET", "/api/voice/transcript")
            if data:
                txt = f"🎤 You: {data.get('transcript','')}\n🤖 Gaia: {data.get('reply','')}"
                QTimer.singleShot(0, lambda t=txt: self.transcript.setPlainText(t))
            if self.btn_stop.isEnabled():  # still listening
                QTimer.singleShot(1000, self._poll_transcript)
        threading.Thread(target=_do, daemon=True).start()

    def test_voice(self):
        self.transcript.setPlainText("Test en cours...")
        data = self._call_api("POST", "/api/voice/test", {"text": "Bonjour Gaia, test voix locale."})
        if data:
            self.transcript.setPlainText(f"🎤 Test: {data.get('transcript')}\n🤖 Gaia: {data.get('reply')}\n🔊 Spoken: {data.get('spoken')}")

    def speak_reply(self):
        text = self.reply.toPlainText().replace("🤖 Gaia: ", "").strip()
        if text:
            self._call_api("POST", "/api/speak", {"text": text})

    def tts_direct(self):
        text = self.tts_input.text().strip()
        if text:
            self._call_api("POST", "/api/speak", {"text": text})
            self.tts_input.clear()

    def _call_api(self, method, endpoint, payload=None):
        import requests
        try:
            url = f"{_server_base()}{endpoint}"
            if method == "GET":
                r = requests.get(url, timeout=5)
            else:
                r = requests.post(url, json=payload, timeout=15)
            if r.status_code == 200:
                return r.json()
        except Exception as e:
            self.transcript.append(f"⚠️ API error: {e}")
        return None

    def closeEvent(self, ev):
        self.stop_listen()
        super().closeEvent(ev)
