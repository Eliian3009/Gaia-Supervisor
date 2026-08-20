"""Barre média novice — aperçu caméra, micro, bascule et masquage."""
from __future__ import annotations

import threading

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)


class MicLevelWidget(QWidget):
    """Indicateur visuel simple quand le micro est actif."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._level = 0
        self._active = False
        self.setMinimumHeight(120)

    def set_active(self, on: bool) -> None:
        self._active = on
        self.update()

    def set_level(self, level: float) -> None:
        self._level = max(0.0, min(1.0, level))
        self.update()

    def paintEvent(self, _ev) -> None:
        from PyQt6.QtGui import QColor, QPainter
        from ui.themes import get_t

        t = get_t()
        bg_col = QColor(t.get("panel2", "#18120e"))
        muted_col = QColor(t.get("muted", "#94a3b8"))
        accent_col = QColor(t.get("accent", "#d88a4c"))

        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        p.fillRect(0, 0, w, h, bg_col)
        if not self._active:
            p.setPen(muted_col)
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Micro désactivé")
            p.end()
            return
        bars = 12
        bw = max(8, (w - 40) // bars)
        for i in range(bars):
            x = 20 + i * (bw + 4)
            bh = int((h - 40) * (0.15 + self._level * (0.5 + (i % 3) * 0.12)))
            p.fillRect(x, h - 20 - bh, bw, bh, accent_col)
        p.setPen(muted_col)
        p.drawText(0, 16, w, 24, Qt.AlignmentFlag.AlignCenter, "Micro actif — parlez")
        p.end()


class CameraPreview(QLabel):
    """Aperçu caméra via OpenCV (thread isolé)."""

    error = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMinimumHeight(120)
        self.setObjectName("studio3d_preview")
        self.setText("Caméra inactive\nCliquez « Activer la caméra »")
        self._running = False
        self._camera_index = 0
        self._cap = None
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._grab_frame)
        self._lock = threading.Lock()

    def start(self, index: int = 0) -> bool:
        self.stop()
        self._camera_index = index
        try:
            import cv2

            cap = cv2.VideoCapture(index, cv2.CAP_DSHOW if hasattr(cv2, "CAP_DSHOW") else 0)
            if not cap.isOpened():
                cap = cv2.VideoCapture(index)
            if not cap.isOpened():
                self.error.emit("Aucune caméra détectée sur cet appareil.")
                return False
            self._cap = cap
            self._running = True
            self._timer.start(80)
            return True
        except Exception as exc:
            self.error.emit(f"Caméra indisponible : {exc}")
            return False

    def stop(self) -> None:
        self._timer.stop()
        self._running = False
        with self._lock:
            if self._cap is not None:
                try:
                    self._cap.release()
                except Exception:
                    pass
                self._cap = None
        self.setPixmap(QPixmap())
        self.setText("Caméra inactive")

    def _grab_frame(self) -> None:
        if not self._running:
            return
        try:
            import cv2

            with self._lock:
                cap = self._cap
                if cap is None:
                    return
                ok, frame = cap.read()
            if not ok or frame is None:
                return
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = frame.shape
            img = QImage(frame.data, w, h, ch * w, QImage.Format.Format_RGB888)
            pix = QPixmap.fromImage(img).scaled(
                self.width(),
                self.height(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            self.setPixmap(pix)
        except Exception:
            pass


class MediaBar(QFrame):
    """Panneau caméra / micro pour le mode novice."""

    camera_toggled = pyqtSignal(bool)
    mic_toggled = pyqtSignal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("media_bar")
        self._camera_on = False
        self._mic_on = False
        self._hidden = False
        self._build_ui()
        self._mic_timer = QTimer(self)
        self._mic_timer.timeout.connect(self._poll_mic)
        self._load_devices()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(6)

        top = QHBoxLayout()
        self.title = QLabel("📷 Caméra & 🎤 Micro")
        self.title.setStyleSheet("font-weight:600; font-size:12px;")
        top.addWidget(self.title)
        top.addStretch()
        self.btn_hide = QPushButton("Masquer")
        self.btn_hide.setToolTip("Masquer le panneau média")
        self.btn_hide.clicked.connect(self._toggle_hide)
        top.addWidget(self.btn_hide)
        root.addLayout(top)

        self.stack = QStackedWidget()
        self.camera_view = CameraPreview()
        self.camera_view.error.connect(self._on_camera_error)
        self.mic_view = MicLevelWidget()
        self.stack.addWidget(self.camera_view)
        self.stack.addWidget(self.mic_view)
        root.addWidget(self.stack, 1)

        dev_row = QHBoxLayout()
        self.cam_combo = QComboBox()
        self.cam_combo.setMinimumWidth(120)
        dev_row.addWidget(self.cam_combo, 1)
        self.mic_combo = QComboBox()
        self.mic_combo.setMinimumWidth(120)
        dev_row.addWidget(self.mic_combo, 1)
        root.addLayout(dev_row)

        btn_row = QHBoxLayout()
        self.btn_cam = QPushButton("📷 Activer la caméra")
        self.btn_cam.setCheckable(True)
        self.btn_cam.setToolTip("Activer ou couper la caméra")
        self.btn_cam.clicked.connect(self._toggle_camera)
        btn_row.addWidget(self.btn_cam)

        self.btn_mic = QPushButton("🎤 Activer le micro")
        self.btn_mic.setCheckable(True)
        self.btn_mic.setToolTip("Activer ou couper le micro")
        self.btn_mic.clicked.connect(self._toggle_mic)
        btn_row.addWidget(self.btn_mic)

        self.btn_switch = QPushButton("↔ Caméra / Micro")
        self.btn_switch.setToolTip("Basculer l'affichage entre la caméra et le micro")
        self.btn_switch.clicked.connect(self._switch_view)
        btn_row.addWidget(self.btn_switch)

        self.btn_mute = QPushButton("🔇 Couper le son")
        self.btn_mute.setCheckable(True)
        self.btn_mute.setToolTip("Couper ou réactiver le son du micro")
        self.btn_mute.clicked.connect(self._toggle_mute)
        btn_row.addWidget(self.btn_mute)
        root.addLayout(btn_row)

        self.status = QLabel("Prêt — choisissez caméra ou micro")
        self.status.setObjectName("muted")
        self.status.setWordWrap(True)
        root.addWidget(self.status)

    def _load_devices(self) -> None:
        self.cam_combo.clear()
        self.mic_combo.clear()
        try:
            from modules import devices

            cams = devices.list_cameras() if hasattr(devices, "list_cameras") else []
            for cam in cams or []:
                if isinstance(cam, dict):
                    self.cam_combo.addItem(cam.get("name", f"Caméra {cam.get('index')}"), cam.get("index", 0))
            if self.cam_combo.count() == 0:
                self.cam_combo.addItem("Caméra par défaut", 0)
        except Exception:
            self.cam_combo.addItem("Caméra par défaut", 0)

        try:
            from modules import devices

            audio = devices.list_audio_devices() if hasattr(devices, "list_audio_devices") else {}
            for mic in (audio or {}).get("mics", []):
                self.mic_combo.addItem(mic.get("name", f"Micro {mic.get('index')}"), mic.get("index", 0))
            if self.mic_combo.count() == 0:
                self.mic_combo.addItem("Micro par défaut", 0)
        except Exception:
            self.mic_combo.addItem("Micro par défaut", 0)

    def _toggle_camera(self, checked: bool) -> None:
        if checked:
            idx = self.cam_combo.currentData()
            if idx is None:
                idx = 0
            if self.camera_view.start(int(idx)):
                self._camera_on = True
                self.btn_cam.setText("📷 Caméra active")
                self.stack.setCurrentIndex(0)
                self.status.setText("Caméra allumée — vous pouvez me demander ce que je vois.")
                self.camera_toggled.emit(True)
            else:
                self.btn_cam.setChecked(False)
        else:
            self.camera_view.stop()
            self._camera_on = False
            self.btn_cam.setText("📷 Activer la caméra")
            self.status.setText("Caméra éteinte.")
            self.camera_toggled.emit(False)

    def _toggle_mic(self, checked: bool) -> None:
        self._mic_on = checked
        self.mic_view.set_active(checked and not self.btn_mute.isChecked())
        if checked:
            self.btn_mic.setText("🎤 Micro actif")
            self.stack.setCurrentIndex(1)
            self._mic_timer.start(120)
            self.status.setText("Micro actif — parlez, je vous écoute.")
        else:
            self.btn_mic.setText("🎤 Activer le micro")
            self._mic_timer.stop()
            self.mic_view.set_level(0)
            self.status.setText("Micro désactivé.")
        self.mic_toggled.emit(checked)

    def _toggle_mute(self, checked: bool) -> None:
        if checked:
            self.btn_mute.setText("🔊 Réactiver le son")
            self.mic_view.set_active(False)
            self.status.setText("Son coupé — le micro reste en veille.")
        else:
            self.btn_mute.setText("🔇 Couper le son")
            if self._mic_on:
                self.mic_view.set_active(True)
                self.status.setText("Son réactivé.")

    def _switch_view(self) -> None:
        idx = self.stack.currentIndex()
        self.stack.setCurrentIndex(1 - idx)
        label = "caméra" if self.stack.currentIndex() == 0 else "micro"
        self.status.setText(f"Affichage : {label}")

    def _toggle_hide(self) -> None:
        self._hidden = not self._hidden
        self.stack.setVisible(not self._hidden)
        self.cam_combo.setVisible(not self._hidden)
        self.mic_combo.setVisible(not self._hidden)
        for w in (self.btn_cam, self.btn_mic, self.btn_switch, self.btn_mute):
            w.setVisible(not self._hidden)
        self.btn_hide.setText("Afficher" if self._hidden else "Masquer")

    def _on_camera_error(self, msg: str) -> None:
        self.btn_cam.setChecked(False)
        self._camera_on = False
        self.status.setText(msg)

    def _poll_mic(self) -> None:
        if not self._mic_on or self.btn_mute.isChecked():
            return
        try:
            import sounddevice as sd
            import numpy as np

            rec = sd.rec(400, samplerate=16000, channels=1, dtype="float32")
            sd.wait()
            level = float(np.abs(rec).mean()) * 8
            self.mic_view.set_level(min(1.0, level))
        except Exception:
            self.mic_view.set_level(0.3)

    def stop_all(self) -> None:
        self._mic_timer.stop()
        if self._camera_on:
            self.btn_cam.setChecked(False)
            self._toggle_camera(False)
        if self._mic_on:
            self.btn_mic.setChecked(False)
            self._toggle_mic(False)
