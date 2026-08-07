"""ui/panels/camera.py — CameraPanel : flux MJPEG live + contrôles + vision (M1).

Migré depuis gaia_opal_panels.py. URLs serveur via gaia_common.cfg (pas de port en dur).
Snapshot = frame unique récupérée depuis /video_feed (seul endpoint réel du serveur ;
/api/snapshot n'existe pas) puis sauvegardée dans <GAIA_BASE>/snapshots/.
La liste des caméras provient de GET /api/devices (source unique de vérité serveur)."""
import threading
from datetime import datetime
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


def _snapshots_dir():
    base = Path(gc.cfg("base", r"D:\Gaia"))
    return base / "snapshots"


class CameraPanel(PanelBase):
    """Panneau caméra : flux MJPEG live + contrôles + détection visage"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("camera")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        self.title = QLabel("📷  Caméra Live (M1 - MJPEG)")
        layout.addWidget(self.title)

        # Contrôles
        ctrl = QHBoxLayout()
        self.cam_sel = QComboBox()
        self.cam_sel.setToolTip("Source caméra")
        # Rempli via _poll_devices() au démarrage (depuis /api/devices)
        self.btn_start = QPushButton("▶ DÉMARRER")
        self.btn_start.setObjectName("primary")
        self.btn_start.setToolTip("Démarre le flux vidéo live")
        self.btn_stop = QPushButton("■ ARRÊTER")
        self.btn_stop.setObjectName("primary")
        self.btn_stop.setToolTip("Arrête le flux vidéo")
        self.btn_snap = QPushButton("📸 SNAPSHOT")
        self.btn_snap.setToolTip("Capture une frame dans <GAIA_BASE>/snapshots/")
        self.btn_desc = QPushButton("👁 DÉCRIRE (Vision)")
        self.btn_desc.setToolTip("Vision IA : décrit la scène (gemma4)")
        ctrl.addWidget(QLabel("Source :"))
        ctrl.addWidget(self.cam_sel)
        ctrl.addWidget(self.btn_start)
        ctrl.addWidget(self.btn_stop)
        ctrl.addWidget(self.btn_snap)
        ctrl.addWidget(self.btn_desc)
        ctrl.addStretch()
        layout.addLayout(ctrl)

        # Flux vidéo (QLabel + QTimer polling MJPEG)
        self.video_label = QLabel("CAMÉRA ARRÊTÉE")
        self.video_label.setObjectName("video_label")
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video_label.setMinimumSize(640, 360)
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
        # Confort : changer de source pendant le live relance le flux (sans redemarrage app)
        self.cam_sel.currentIndexChanged.connect(self._on_cam_changed)

        self._apply_styles()
        # Charger liste caméras depuis le serveur (/api/devices)
        self._poll_devices()

    def _poll_devices(self):
        """Récupère la liste RÉELLE des caméras via /api/devices (thread non-bloquant)."""
        def _do():
            try:
                import requests
                host = gc.cfg("server_host", "127.0.0.1")
                port = gc.cfg("server_port", 8001)
                r = requests.get(f"http://{host}:{port}/api/devices", timeout=3)
                if r.status_code == 200:
                    cams = r.json().get("cameras", []) or []
                else:
                    cams = []
            except Exception:
                cams = []
            QTimer.singleShot(0, lambda: self._set_cameras(cams))
        threading.Thread(target=_do, daemon=True).start()

    def _set_cameras(self, cams):
        """Remplit le combo avec les caméras détectées par le serveur."""
        self.cam_sel.clear()
        if cams:
            for c in cams:
                idx = c.get("index", 0)
                name = c.get("name", f"Camera {idx}")
                self.cam_sel.addItem(f"{name} (#{idx})", idx)
            self.status_lbl.setText(f"{len(cams)} caméra(s) détectée(s)")
            # Sélectionner la première caméra détectée
            self.cam_sel.setCurrentIndex(0)
            # Auto-démarrage de la première caméra détectée
            QTimer.singleShot(500, self.start_camera)
        else:
            self.cam_sel.addItem("Aucune caméra détectée", -1)
            self.status_lbl.setText("Aucune caméra détectée")

    def _apply_styles(self):
        t = get_t()
        self.title.setStyleSheet(f"font-size:14px; font-weight:600; color:{t['accent']};")
        self.vision_out.setStyleSheet(f"""
            QTextEdit {{ background:{t['panel2']}; color:{t['ink']};
                border:1px solid {t['line']}; border-radius:6px; padding:6px;
                font-family:'Consolas',monospace; font-size:11px; }}
        """)

    def refresh_theme(self):
        self._apply_styles()

    def _start_cam_stream(self):
        """Demarre le flux cote serveur via /api/run {running:true} puis poll une frame."""
        try:
            import requests
            cam_idx = self.cam_sel.currentData()
            base = _server_base()
            # POST /api/run : c'est LUI qui demarre FFmpeg + remplit latest_jpg.
            # Sans cet appel, /video_feed ne sert aucune frame (boucle sans fin).
            r = requests.post(f"{base}/api/run",
                              json={"running": True, "cam_index": cam_idx, "quality": 60},
                              timeout=12)
            if r.status_code != 200:
                return f"Erreur /api/run HTTP {r.status_code}"
            data = r.json()
            if not data.get("running"):
                return f"Démarrage cam échoué: {data.get('error', 'inconnue')}"
            return None
        except Exception as e:
            return str(e)[:120]

    def start_camera(self):
        if self._running:
            return
        cam_idx = self.cam_sel.currentData()
        if cam_idx is None or cam_idx < 0:
            self.status_lbl.setText("Aucune caméra sélectionnée")
            return
        self._running = True
        self.status_lbl.setText("[ CONNEXION... ]")
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)

        # Demarrer le flux serveur (/api/run) en thread non-bloquant
        def _boot():
            err = self._start_cam_stream()
            QTimer.singleShot(0, lambda: self._boot_done(err, cam_idx))
        threading.Thread(target=_boot, daemon=True).start()

    def _boot_done(self, err, cam_idx):
        if err:
            self.status_lbl.setText(f"[ ERREUR ] {err}")
            self._running = False
            self.btn_start.setEnabled(True)
            self.btn_stop.setEnabled(False)
            return
        self.status_lbl.setText("[ LIVE ]")
        # Demarrer le polling des frames (mode single)
        self._thread = threading.Thread(target=self._mjpeg_loop, args=(cam_idx,), daemon=True)
        self._thread.start()

    def _stop_cam_stream(self):
        """Arrete le flux serveur (/api/run {running:false}) pour libérer FFmpeg."""
        try:
            import requests
            cam_idx = self.cam_sel.currentData()
            base = _server_base()
            requests.post(f"{base}/api/run",
                          json={"running": False, "cam_index": cam_idx or 0, "quality": 60},
                          timeout=5)
        except Exception:
            pass

    def stop_camera(self):
        self._running = False
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.status_lbl.setText("[ OFF ]")
        self.video_label.setText("CAMÉRA ARRÊTÉE")
        # Arreter le flux serveur (FFmpeg) pour ne pas laisser de capture ouverte
        def _stop():
            self._stop_cam_stream()
        threading.Thread(target=_stop, daemon=True).start()

    def _on_cam_changed(self, idx):
        """Si le flux tournait deja, on le relance sur la nouvelle source (sans redemarrage app)."""
        if self._running:
            self.stop_camera()
            # Laisse le serveur couper proprement avant de redemarrer
            QTimer.singleShot(300, self.start_camera)

    def _mjpeg_loop(self, cam_idx):
        import requests, time
        base = _server_base()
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
        self.status_lbl.setObjectName("live_ok")
        self.status_lbl.setStyleSheet(
            f"color:{get_t()['green']}; font-weight:600; font-size:12px;")

    def snapshot(self):
        if not self._running:
            self.status_lbl.setText("Démarrez la caméra avant de capturer")
            return
        def _do():
            try:
                import requests
                cam_idx = self.cam_sel.currentData()
                base = _server_base()
                r = requests.get(f"{base}/video_feed?cam={cam_idx}&single=1", timeout=5)
                if r.status_code == 200 and r.content:
                    img = QImage.fromData(r.content)
                    if not img.isNull():
                        snap_dir = _snapshots_dir()
                        snap_dir.mkdir(parents=True, exist_ok=True)
                        path = snap_dir / f"cam{cam_idx}_{datetime.now():%Y%m%d_%H%M%S}.jpg"
                        ok = img.save(str(path))
                        QTimer.singleShot(0, lambda o=ok, p=str(path): self._snap_done(o, p))
                        return
                QTimer.singleShot(0, lambda: self.status_lbl.setText("Snapshot : aucune frame"))
            except Exception as e:
                QTimer.singleShot(0, lambda e=e: self.status_lbl.setText(f"Snapshot err: {e}"))
        threading.Thread(target=_do, daemon=True).start()

    def _snap_done(self, ok, path):
        if ok:
            self.status_lbl.setText(f"📸 Snapshot : {path}")
        else:
            self.status_lbl.setText("Snapshot : échec de sauvegarde")

    def describe(self):
        """Appelle /api/describe (vision gemma4) sur la frame courante"""
        self.vision_out.setPlainText("⏳ Analyse de la scène...")
        def _do():
            try:
                import requests
                cam_idx = self.cam_sel.currentData()
                base = _server_base()
                r = requests.post(f"{base}/api/describe", json={"cam": cam_idx}, timeout=15)
                if r.status_code == 200:
                    data = r.json()
                    txt = data.get("description", "pas de réponse")
                else:
                    txt = f"Erreur {r.status_code}: {r.text}"
            except Exception as e:
                txt = f"Erreur: {e}"
            QTimer.singleShot(0, lambda t=txt: self.vision_out.setPlainText(t))
        threading.Thread(target=_do, daemon=True).start()

    def closeEvent(self, ev):
        self.shutdown()
        super().closeEvent(ev)

    def shutdown(self):
        """Arret complet du flux (appele par closeEvent ET par main_window.closeEvent)."""
        self.stop_camera()
