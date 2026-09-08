"""ui/camera_preview.py — Aperçu caméra via OpenCV."""
from __future__ import annotations

import threading

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtWidgets import QLabel


class CameraPreview(QLabel):
    """Aperçu caméra via OpenCV (thread isolé)."""

    error = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMinimumHeight(120)
        self.setStyleSheet(
            "background:#0f172a; color:#64748b; border-radius:8px; font-size:11px;"
        )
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
