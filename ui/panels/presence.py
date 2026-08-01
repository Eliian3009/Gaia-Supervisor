"""ui/panels/presence.py — PresencePanel : détection présence + alertes ntfy (M7).

Migré depuis gaia_opal_panels.py. URLs serveur via gaia_common.cfg (pas de port en dur).
"""
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit
)
from PyQt6.QtCore import Qt, QTimer

from ui.themes import get_t
from ui.panels.base import PanelBase
import gaia_common as gc


def _server_base():
    host = gc.cfg("server_host", "127.0.0.1")
    port = gc.cfg("server_port", 8001)
    return f"http://{host}:{port}"


class PresencePanel(PanelBase):
    """Panneau présence : détection visage -> tracking présence/absence"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("presence")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        t = get_t()
        title = QLabel("👁  Présence Proactive (M7)")
        title.setStyleSheet(f"font-size:14px; font-weight:600; color:{t['accent']};")
        layout.addWidget(title)

        # Status
        self.status_card = QFrame()
        self.status_card.setFixedHeight(80)
        self.status_card.setStyleSheet(f"""
            QFrame {{ background:{t['panel']}; border:2px solid {t['line']}; border-radius:10px; }}
        """)
        sc_layout = QHBoxLayout(self.status_card)
        self.led = QLabel("●")
        self.led.setStyleSheet(f"font-size:32px; color:{t['dim']};")
        sc_layout.addWidget(self.led, alignment=Qt.AlignmentFlag.AlignCenter)
        self.status_text = QLabel("EN ATTENTE\nDémarrez la caméra")
        self.status_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_text.setStyleSheet(f"font-size:14px; color:{t['ink']};")
        sc_layout.addWidget(self.status_text, 1)
        layout.addWidget(self.status_card)

        # Contrôles
        ctrl = QHBoxLayout()
        self.btn_start = QPushButton("▶ DÉMARRER PRÉSENCE")
        self.btn_start.setObjectName("primary")
        self.btn_stop = QPushButton("■ ARRÊTER")
        self.btn_stop.setObjectName("primary")
        self.btn_test_ntfy = QPushButton("🔔 TEST NTFY")
        ctrl.addWidget(self.btn_start)
        ctrl.addWidget(self.btn_stop)
        ctrl.addWidget(self.btn_test_ntfy)
        ctrl.addStretch()
        layout.addLayout(ctrl)

        # Log
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setStyleSheet(f"""
            QTextEdit {{ background:{t['panel2']}; color:{t['ink']};
                border:1px solid {t['line']}; border-radius:6px; padding:8px;
                font-family:'Consolas',monospace; font-size:11px; }}
        """)
        layout.addWidget(QLabel("📋 Journal présence :"))
        layout.addWidget(self.log, 1)

        # Connexions
        self.btn_start.clicked.connect(self.start_presence)
        self.btn_stop.clicked.connect(self.stop_presence)
        self.btn_test_ntfy.clicked.connect(self.test_ntfy)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self.poll_presence)

    def start_presence(self):
        self._call_api("POST", "/api/presence/start")
        self.log.append("▶ Démarrage présence...")
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self._timer.start(2000)

    def stop_presence(self):
        self._call_api("POST", "/api/presence/stop")
        self.log.append("■ Arrêt présence")
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self._timer.stop()
        self.led.setStyleSheet(f"font-size:32px; color:{get_t()['dim']};")
        self.status_text.setText("ARRÊTÉ")

    def poll_presence(self):
        data = self._call_api("GET", "/api/presence/status")
        if data:
            present = data.get("present", False)
            name = data.get("name", "inconnu")
            since = data.get("since", "")
            self.led.setStyleSheet(f"font-size:32px; color:{get_t()['green'] if present else get_t()['red']};")
            self.status_text.setText(f"{'PRÉSENT' if present else 'ABSENT'}\n{name} {since}")

    def test_ntfy(self):
        self._call_api("POST", "/api/presence/test_ntfy")
        self.log.append("🔔 Test ntfy envoyé")

    def _call_api(self, method, endpoint, payload=None):
        import requests
        try:
            url = f"{_server_base()}{endpoint}"
            if method == "GET":
                r = requests.get(url, timeout=5)
            else:
                r = requests.post(url, json=payload, timeout=10)
            if r.status_code == 200:
                return r.json()
        except Exception as e:
            self.log.append(f"⚠️ {e}")
        return None

    def closeEvent(self, ev):
        self._timer.stop()
        super().closeEvent(ev)
