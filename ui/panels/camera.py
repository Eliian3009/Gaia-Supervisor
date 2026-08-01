"""ui/panels/camera.py — CameraPanel : flux MJPEG live + contrôles + vision (M1).

Migré depuis gaia_opal_panels.py. URLs serveur via gaia_common.cfg (pas de port en dur).
"""
import threading
from pathlib import Path

from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit, QComboBox
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPixmap, QImage

from ui.themes import get_t
from ui.panels.base import PanelBase
import gaia_common as gc


def _server_base():
    """Base URL du serveur Gaia (norme : host/port via config, pas en dur)."""
    host = gc.cfg("server_host", "127.0.0.1")
    port = gc.cfg("server_port", 8001)
    return f"http://{host}:{port}"


class CameraPanel(PanelBase):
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
        base = _server_base()
        url = f"{base}/video_feed?cam={cam_idx}&quality=60"
        while self._running:
            try:
                img_resp = requests.get(f"{base}/video_feed?cam={cam_idx}&single=1", timeout=3)
                if img_resp.status_code == 200 and img_resp.content:
                    img = QImage.fromData(img_resp.content)
                    if not img.isNull():
                        pix = QPixmap.fromImage(img).scaled(
                            640, 360, Qt.AspectRatioMode.KeepAspectRatio,
                            Qt.TransformationMode.SmoothTransformation)
                        QTimer.singleShot(0, lambda p=pix: self._update_frame(p))
                time.sleep(0.1)
            except Exception:
                time.sleep(0.5)

    def _update_frame(self, pixmap):
        self.video_label.setPixmap(pixmap)
        self.status_lbl.setText("[ LIVE ]")
        self.status_lbl.setStyleSheet(f"color:{get_t()['green']}; font-weight:600;")

    def snapshot(self):
        if not self._running:
            return
        try:
            import requests
            cam_idx = self.cam_sel.currentData()
            base = _server_base()
            r = requests.get(f"{base}/api/snapshot?cam={cam_idx}", timeout=5)
            if r.status_code == 200:
                self.status_lbl.setText("📸 Snapshot OK")
        except Exception as e:
            self.status_lbl.setText(f"Snapshot err: {e}")

    def describe(self):
        """Appelle /api/describe (vision gemma4) sur la frame courante"""
        try:
            import requests
            cam_idx = self.cam_sel.currentData()
            base = _server_base()
            r = requests.post(f"{base}/api/describe", json={"cam": cam_idx}, timeout=15)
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
