#!/usr/bin/env python3
"""Gaia-Opal LEGACY panels (Camera, Voice, Agenda, …) — non branchés dans apps.registry.

.. deprecated:: v1.0.0-opal
   Le shell actif utilise ``apps/*/panel.py`` via ``apps.registry.AppSpec``.
   Contenu migré vers ``apps/*/panel.py``. Suppression prévue en v1.1
   — voir ``legacy/README.md``.
"""
import sys, os, json, subprocess, threading, time, socket, warnings

warnings.warn(
    "gaia_opal_panels.py est déprécié — utiliser apps.registry",
    DeprecationWarning,
    stacklevel=2,
)
from pathlib import Path
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame,
    QListWidget, QListWidgetItem, QProgressBar, QTextEdit, QLineEdit,
    QGridLayout, QScrollArea, QSizePolicy, QComboBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QSize, QThread
from PyQt6.QtGui import QFont, QPalette, QColor, QPixmap, QImage, QPainter

import bootstrap
import gaia_common as gc

# Theme access
from gaia_opal import get_t, apply_theme_opal, THEMES, THEME_NAMES, current_theme

# ====================================================================
# PANEL: AGENDA (M4 - daily_agent + smart_agenda)
# ====================================================================
class AgendaPanel(QFrame):
    """Panneau agenda : aujourd'hui, semaine, échéances - connecté à daily_agent"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("agenda")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        t = get_t()
        title = QLabel("📋  Agenda Quotidien (M4)")
        title.setStyleSheet(f"font-size:14px; font-weight:600; color:{t['accent']};")
        layout.addWidget(title)

        # Boutons actions
        btn_row = QHBoxLayout()
        self.btn_refresh = QPushButton("🔄 Rafraîchir")
        self.btn_today = QPushButton("📅 Aujourd'hui")
        self.btn_week = QPushButton("📆 Cette semaine")
        for b in (self.btn_refresh, self.btn_today, self.btn_week):
            b.setObjectName("primary")
        btn_row.addWidget(self.btn_refresh)
        btn_row.addWidget(self.btn_today)
        btn_row.addWidget(self.btn_week)
        btn_row.addStretch()
        layout.addLayout(btn_row)

        # Zone contenu
        self.content = QTextEdit()
        self.content.setReadOnly(True)
        self.content.setStyleSheet(f"""
            QTextEdit {{
                background:{t['panel2']}; color:{t['ink']};
                border:1px solid {t['line']}; border-radius:6px; padding:8px;
                font-family:'Consolas','Courier New',monospace; font-size:12px;
            }}
        """)
        layout.addWidget(self.content, 1)

        # Connexions
        self.btn_refresh.clicked.connect(self.load_today)
        self.btn_today.clicked.connect(self.load_today)
        self.btn_week.clicked.connect(self.load_week)

        # Chargement initial
        self.load_today()

    def _call_daily(self, method: str, *args):
        """Appelle daily_agent via subprocess (isolé dans venv Gaia)"""
        try:
            result = subprocess.run(
                [r"D:\Gaia\.venv313\Scripts\python.exe", "-c",
                 f"import sys; sys.path.insert(0, r'C:\\Users\\sangoku\\Documents\\Gaia-Vault\\03-Projects\\Gaia-Supervisor'); "
                 f"import daily_agent as da; "
                 f"print(getattr(da, '{method}')(*{args}))"],
                capture_output=True, text=True, timeout=10, cwd=r"C:\Users\sangoku\Documents\Gaia-Vault\03-Projects\Gaia-Supervisor"
            )
            return result.stdout.strip() if result.returncode == 0 else f"Erreur: {result.stderr}"
        except Exception as e:
            return f"Erreur: {e}"

    def load_today(self):
        self.content.setPlainText("Chargement...")
        QTimer.singleShot(50, lambda: self.content.setPlainText(self._call_daily("get_today")))

    def load_week(self):
        self.content.setPlainText("Chargement...")
        QTimer.singleShot(50, lambda: self.content.setPlainText(self._call_daily("get_week")))


# ====================================================================
# PANEL: CAMERA (M1 - flux MJPEG + vision)
# ====================================================================
class CameraPanel(QFrame):
    """Panneau caméra : flux MJPEG live + contrôles + détection visage"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("camera")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        t = get_t()
        title = QLabel("📷  Caméra Live (M1 - MJPEG)")
        title.setStyleSheet(f"font-size:14px; font-weight:600; color:{t['accent']};")
        layout.addWidget(title)

        # Contrôles
        ctrl = QHBoxLayout()
        self.cam_sel = QComboBox()
        self.cam_sel.addItem("Caméra 0", 0)
        self.cam_sel.addItem("Caméra 1", 1)
        self.cam_sel.addItem("Caméra 2", 2)
        self.btn_start = QPushButton("▶ DÉMARRER")
        self.btn_start.setObjectName("primary")
        self.btn_stop = QPushButton("■ ARRÊTER")
        self.btn_stop.setObjectName("primary")
        self.btn_snap = QPushButton("📸 SNAPSHOT")
        self.btn_desc = QPushButton("👁 DÉCRIRE (Vision)")
        ctrl.addWidget(QLabel("Source:"))
        ctrl.addWidget(self.cam_sel)
        ctrl.addWidget(self.btn_start)
        ctrl.addWidget(self.btn_stop)
        ctrl.addWidget(self.btn_snap)
        ctrl.addWidget(self.btn_desc)
        ctrl.addStretch()
        layout.addLayout(ctrl)

        # Flux vidéo (QLabel + QTimer polling MJPEG)
        self.video_label = QLabel("CAMÉRA ARRÊTÉE")
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video_label.setMinimumSize(640, 360)
        self.video_label.setStyleSheet(f"""
            QLabel {{
                background:#050505; border:1px solid {t['line']};
                border-radius:8px; color:{t['muted']};
                font-family:'Consolas',monospace; font-size:14px;
            }}
        """)
        layout.addWidget(self.video_label, 1)

        # Status
        self.status_lbl = QLabel("[ OFF ]")
        self.status_lbl.setObjectName("muted")
        self.status_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_lbl)

        # Description vision
        self.vision_out = QTextEdit()
        self.vision_out.setReadOnly(True)
        self.vision_out.setMaximumHeight(100)
        self.vision_out.setStyleSheet(f"""
            QTextEdit {{ background:{t['panel2']}; color:{t['ink']};
                border:1px solid {t['line']}; border-radius:6px; padding:6px;
                font-family:'Consolas',monospace; font-size:11px; }}
        """)
        layout.addWidget(self.vision_out)

        # MJPEG polling thread
        self._thread = None
        self._running = False
        self._session = None

        # Connexions
        self.btn_start.clicked.connect(self.start_camera)
        self.btn_stop.clicked.connect(self.stop_camera)
        self.btn_snap.clicked.connect(self.snapshot)
        self.btn_desc.clicked.connect(self.describe)

        # Charger liste caméras
        self.refresh_cameras()

    def refresh_cameras(self):
        try:
            import devices
            cams = devices.list_cameras()
            self.cam_sel.clear()
            for c in cams:
                self.cam_sel.addItem(f"{c['name']} (#{c['index']})", c['index'])
            if not cams:
                self.cam_sel.addItem("Aucune caméra", -1)
        except Exception as e:
            self.cam_sel.clear()
            self.cam_sel.addItem(f"Erreur: {e}", -1)

    def start_camera(self):
        if self._running:
            return
        cam_idx = self.cam_sel.currentData()
        if cam_idx < 0:
            self.status_lbl.setText("Aucune caméra sélectionnée")
            return
        self._running = True
        self.status_lbl.setText("[ CONNEXION... ]")
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)

        # Démarre le thread de polling MJPEG
        self._thread = threading.Thread(target=self._mjpeg_loop, args=(cam_idx,), daemon=True)
        self._thread.start()

    def stop_camera(self):
        self._running = False
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.status_lbl.setText("[ OFF ]")
        self.video_label.setText("CAMÉRA ARRÊTÉE")

    def _mjpeg_loop(self, cam_idx):
        import requests, time
        from io import BytesIO
        from PIL import Image

        url = f"http://127.0.0.1:8001/video_feed?cam={cam_idx}&quality=60"
        while self._running:
            try:
                resp = requests.get(url, stream=True, timeout=5)
                if resp.status_code != 200:
                    time.sleep(0.5)
                    continue
                # MJPEG multipart parsing simple
                for chunk in resp.iter_content(chunk_size=4096):
                    if not self._running:
                        break
                    # Chercher frame JPEG (\xff\xd8 ... \xff\xd9)
                    pass  # Simplifié - en prod utiliser un vrai parseur MJPEG
                # Pour l'instant, polling simple d'une image statique
                img_resp = requests.get(f"http://127.0.0.1:8001/video_feed?cam={cam_idx}&single=1", timeout=3)
                if img_resp.status_code == 200 and img_resp.content:
                    # Convertir en QPixmap via QImage
                    img = QImage.fromData(img_resp.content)
                    if not img.isNull():
                        pix = QPixmap.fromImage(img).scaled(
                            640, 360, Qt.AspectRatioMode.KeepAspectRatio,
                            Qt.TransformationMode.SmoothTransformation)
                        # Update UI depuis thread principal
                        QTimer.singleShot(0, lambda p=pix: self._update_frame(p))
                time.sleep(0.1)  # ~10 fps
            except Exception:
                time.sleep(0.5)

    def _update_frame(self, pixmap):
        self.video_label.setPixmap(pixmap)
        self.status_lbl.setText("[ LIVE ]")
        self.status_lbl.setStyleSheet(f"color:{get_t()['green']}; font-weight:600;")

    def snapshot(self):
        if not self._running:
            return
        # Demander snapshot au serveur
        try:
            import requests
            cam_idx = self.cam_sel.currentData()
            r = requests.get(f"http://127.0.0.1:8001/api/snapshot?cam={cam_idx}", timeout=5)
            if r.status_code == 200:
                self.status_lbl.setText("📸 Snapshot OK")
        except Exception as e:
            self.status_lbl.setText(f"Snapshot err: {e}")

    def describe(self):
        """Appelle /api/describe (vision gemma4) sur la frame courante"""
        try:
            import requests
            cam_idx = self.cam_sel.currentData()
            r = requests.post("http://127.0.0.1:8001/api/describe", json={"cam": cam_idx}, timeout=15)
            if r.status_code == 200:
                data = r.json()
                self.vision_out.setPlainText(data.get("description", "pas de réponse"))
            else:
                self.vision_out.setPlainText(f"Erreur {r.status_code}: {r.text}")
        except Exception as e:
            self.vision_out.setPlainText(f"Erreur: {e}")

    def closeEvent(self, ev):
        self.stop_camera()
        super().closeEvent(ev)


# ====================================================================
# PANEL: VOICE (M3 - STT + TTS local)
# ====================================================================
class VoicePanel(QFrame):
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
                self.transcript.setPlainText(f"🎤 You: {data.get('transcript','')}\n🤖 Gaia: {data.get('reply','')}")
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
            url = f"http://127.0.0.1:8001{endpoint}"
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


# ====================================================================
# PANEL: PRESENCE (M7 - détection présence + alertes ntfy)
# ====================================================================
class PresencePanel(QFrame):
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
        # Démarre le thread présence dans supervisor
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
            url = f"http://127.0.0.1:8001{endpoint}"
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


# ====================================================================
# PANEL: NETWORK (scan + diagnostic)
# ====================================================================
class NetworkPanel(QFrame):
    """Panneau réseau : scan LAN, diagnostic, nœuds cluster"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("network")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        t = get_t()
        title = QLabel("🌐  Réseau & Cluster Gaia")
        title.setStyleSheet(f"font-size:14px; font-weight:600; color:{t['accent']};")
        layout.addWidget(title)

        # Nœuds cluster
        nodes_row = QHBoxLayout()
        self.node_cards = {}
        for name, ip in [("VM Orchestrateur", "10.0.0.10"), ("PC Puissance", "10.0.0.1"), ("Mini-PC Tête", "10.0.0.2")]:
            card = QFrame()
            card.setFixedSize(180, 90)
            card.setStyleSheet(f"QFrame {{ background:{t['panel']}; border:1px solid {t['line']}; border-radius:8px; }}")
            cl = QVBoxLayout(card)
            lbl_name = QLabel(name)
            lbl_name.setStyleSheet(f"font-weight:600; color:{t['accent']};")
            lbl_ip = QLabel(ip)
            lbl_ip.setObjectName("dim")
            lbl_status = QLabel("●")
            lbl_status.setStyleSheet(f"font-size:18px; color:{t['dim']};")
            cl.addWidget(lbl_name, alignment=Qt.AlignmentFlag.AlignCenter)
            cl.addWidget(lbl_ip, alignment=Qt.AlignmentFlag.AlignCenter)
            cl.addWidget(lbl_status, alignment=Qt.AlignmentFlag.AlignCenter)
            nodes_row.addWidget(card)
            self.node_cards[name] = {"ip": ip, "status_lbl": lbl_status}
        nodes_row.addStretch()
        layout.addLayout(nodes_row)

        # Actions
        act_row = QHBoxLayout()
        self.btn_scan = QPushButton("🔍 SCAN LAN")
        self.btn_scan.setObjectName("primary")
        self.btn_ping_all = QPushButton("📡 PING ALL")
        self.btn_ollama = QPushButton("🤖 TEST OLLAMA")
        act_row.addWidget(self.btn_scan)
        act_row.addWidget(self.btn_ping_all)
        act_row.addWidget(self.btn_ollama)
        act_row.addStretch()
        layout.addLayout(act_row)

        # Résultats
        self.results = QTextEdit()
        self.results.setReadOnly(True)
        self.results.setStyleSheet(f"""
            QTextEdit {{ background:{t['panel2']}; color:{t['ink']};
                border:1px solid {t['line']}; border-radius:6px; padding:8px;
                font-family:'Consolas',monospace; font-size:11px; }}
        """)
        layout.addWidget(QLabel("📋 Résultats :"))
        layout.addWidget(self.results, 1)

        # Connexions
        self.btn_scan.clicked.connect(self.scan_lan)
        self.btn_ping_all.clicked.connect(self.ping_all)
        self.btn_ollama.clicked.connect(self.test_ollama)

        # Timer auto-ping
        self._timer = QTimer(self)
        self._timer.timeout.connect(self.ping_all)
        self._timer.start(30000)
        self.ping_all()

    def ping_all(self):
        import subprocess, threading
        def _do():
            out = []
            for name, info in self.node_cards.items():
                ip = info["ip"]
                try:
                    r = subprocess.run(["ping", "-n", "1", "-w", "800", ip],
                                       capture_output=True, timeout=2)
                    online = r.returncode == 0
                    color = get_t()['green'] if online else get_t()['red']
                    status = "ONLINE" if online else "OFFLINE"
                    QTimer.singleShot(0, lambda n=name, c=color, s=status:
                                      self._update_node(n, c, s))
                    out.append(f"{name} ({ip}): {status}")
                except Exception as e:
                    out.append(f"{name} ({ip}): ERREUR {e}")
            self.results.setPlainText("\n".join(out))
        threading.Thread(target=_do, daemon=True).start()

    def _update_node(self, name, color, status):
        info = self.node_cards.get(name)
        if info:
            info["status_lbl"].setStyleSheet(f"font-size:18px; color:{color};")
            info["status_lbl"].setToolTip(status)

    def scan_lan(self):
        self.results.setPlainText("Scan LAN en cours...")
        import subprocess, threading
        def _do():
            try:
                r = subprocess.run(["arp", "-a"], capture_output=True, text=True, timeout=5)
                self.results.setPlainText(r.stdout or "Aucun résultat")
            except Exception as e:
                self.results.setPlainText(f"Erreur: {e}")
        threading.Thread(target=_do, daemon=True).start()

    def test_ollama(self):
        self.results.setPlainText("Test Ollama...")
        import requests, threading
        def _do():
            try:
                r = requests.get("http://10.0.0.1:11434/api/tags", timeout=5)
                if r.status_code == 200:
                    models = [m['name'] for m in r.json().get('models', [])]
                    self.results.setPlainText(f"✅ Ollama OK ({len(models)} modèles)\n" + "\n".join(models[:10]))
                else:
                    self.results.setPlainText(f"❌ HTTP {r.status_code}")
            except Exception as e:
                self.results.setPlainText(f"❌ Erreur: {e}")
        threading.Thread(target=_do, daemon=True).start()

    def closeEvent(self, ev):
        self._timer.stop()
        super().closeEvent(ev)


# ====================================================================
# PANEL: TERMINAL (shell intégré)
# ====================================================================
class TerminalPanel(QFrame):
    """Terminal intégré (PowerShell / bash)"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("terminal")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)

        t = get_t()
        # Toolbar
        bar = QHBoxLayout()
        self.shell_sel = QComboBox()
        self.shell_sel.addItems(["PowerShell 5.1", "bash (Git)", "cmd.exe"])
        self.btn_clear = QPushButton("🗑 CLEAR")
        self.btn_send = QPushButton("▶ ENVOYER")
        self.btn_send.setObjectName("primary")
        self.input = QLineEdit()
        self.input.setPlaceholderText("Commande... (Entrée pour exécuter)")
        bar.addWidget(QLabel("Shell:"))
        bar.addWidget(self.shell_sel)
        bar.addWidget(self.input, 1)
        bar.addWidget(self.btn_send)
        bar.addWidget(self.btn_clear)
        layout.addLayout(bar)

        # Output
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setStyleSheet(f"""
            QTextEdit {{ background:#050505; color:#5fd38a;
                border:1px solid {t['line']}; border-radius:6px; padding:8px;
                font-family:'Consolas','Courier New',monospace; font-size:12px; }}
        """)
        layout.addWidget(self.output, 1)

        self.proc = None
        self._start_shell()

        self.btn_send.clicked.connect(self.send_cmd)
        self.btn_clear.clicked.connect(lambda: self.output.clear())
        self.input.returnPressed.connect(self.send_cmd)
        self.shell_sel.currentIndexChanged.connect(self._start_shell)

    def _start_shell(self):
        if self.proc:
            try: self.proc.terminate()
            except: pass
        shell = self.shell_sel.currentText()
        if "PowerShell" in shell:
            self.proc = subprocess.Popen(["powershell.exe", "-NoLogo", "-NoExit", "-Command", "-"],
                                         stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                         stderr=subprocess.STDOUT, text=True, bufsize=1)
        elif "bash" in shell:
            self.proc = subprocess.Popen(["bash.exe", "-i"],
                                         stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                         stderr=subprocess.STDOUT, text=True, bufsize=1)
        else:
            self.proc = subprocess.Popen(["cmd.exe"],
                                         stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                         stderr=subprocess.STDOUT, text=True, bufsize=1)
        self._read_loop()

    def _read_loop(self):
        def _do():
            while self.proc and self.proc.poll() is None:
                line = self.proc.stdout.readline()
                if line:
                    QTimer.singleShot(0, lambda l=line: self.output.append(l.rstrip()))
        import threading
        threading.Thread(target=_do, daemon=True).start()

    def send_cmd(self):
        cmd = self.input.text().strip()
        if cmd and self.proc:
            self.proc.stdin.write(cmd + "\n")
            self.proc.stdin.flush()
            self.output.append(f"> {cmd}")
            self.input.clear()

    def closeEvent(self, ev):
        if self.proc:
            try: self.proc.terminate()
            except: pass
        super().closeEvent(ev)


# ====================================================================
# PANEL: FILES (explorateur)
# ====================================================================
class FilesPanel(QFrame):
    """Explorateur de fichiers simple"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("files")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)

        t = get_t()
        bar = QHBoxLayout()
        self.path_edit = QLineEdit(r"C:\Users\sangoku\Documents\Gaia-Vault\03-Projects\Gaia-Supervisor")
        self.btn_go = QPushButton("📁 OUVRIR")
        self.btn_up = QPushButton("⬆ PARENT")
        self.btn_refresh = QPushButton("🔄")
        bar.addWidget(self.path_edit, 1)
        bar.addWidget(self.btn_up)
        bar.addWidget(self.btn_refresh)
        bar.addWidget(self.btn_go)
        layout.addLayout(bar)

        self.list = QListWidget()
        self.list.setStyleSheet(f"""
            QListWidget {{ background:{t['panel2']}; color:{t['ink']};
                border:1px solid {t['line']}; border-radius:6px; font-size:12px; }}
        """)
        self.list.itemDoubleClicked.connect(self.on_double_click)
        layout.addWidget(self.list, 1)

        self.btn_go.clicked.connect(self.load_dir)
        self.btn_up.clicked.connect(self.go_up)
        self.btn_refresh.clicked.connect(self.load_dir)
        self.path_edit.returnPressed.connect(self.load_dir)

        self.load_dir()

    def load_dir(self):
        path = Path(self.path_edit.text())
        self.list.clear()
        try:
            for p in sorted(path.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower())):
                icon = "📁" if p.is_dir() else "📄"
                size = f" ({p.stat().st_size} B)" if p.is_file() else ""
                item = QListWidgetItem(f"{icon} {p.name}{size}")
                item.setData(Qt.ItemDataRole.UserRole, str(p))
                self.list.addItem(item)
        except Exception as e:
            self.list.addItem(f"❌ Erreur: {e}")

    def go_up(self):
        path = Path(self.path_edit.text()).parent
        self.path_edit.setText(str(path))
        self.load_dir()

    def on_double_click(self, item):
        path = Path(item.data(Qt.ItemDataRole.UserRole))
        if path.is_dir():
            self.path_edit.setText(str(path))
            self.load_dir()
        else:
            os.startfile(str(path))  # Windows open


# ====================================================================
# EXPORT
# ====================================================================
__all__ = [
    "AgendaPanel", "CameraPanel", "VoicePanel",
    "PresencePanel", "NetworkPanel", "TerminalPanel", "FilesPanel"
]