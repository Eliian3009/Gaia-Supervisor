"""modules/camera_manager.py — Gestionnaire de caméras pour Gaia-Opal.

Capture vidéo en temps réel, détection de caméras, enregistrement.
Utilise OpenCV pour la capture et la détection.
"""
from __future__ import annotations

import threading
import time
import logging
from typing import Optional, Callable
from dataclasses import dataclass

logger = logging.getLogger(__name__)

try:
    import cv2
    CV2_AVAILABLE = True
    # Suppress all OpenCV warnings/errors (obsensor, DSHOW, etc.)
    import os as _os
    _os.environ['OPENCV_LOG_LEVEL'] = 'SILENT'
    (cv2.setLogLevel(0) if hasattr(cv2, "setLogLevel") else None)
    # Use DirectShow on Windows (more stable, avoids obsensor errors)
    import platform as _platform
    _IS_WINDOWS = _platform.system() == "Windows"
    _CAP_BACKEND = cv2.CAP_DSHOW if _IS_WINDOWS else cv2.CAP_ANY
except ImportError:
    CV2_AVAILABLE = False


@dataclass
class CameraInfo:
    """Informations sur une caméra."""
    index: int
    name: str
    resolution: tuple
    fps: float
    is_available: bool


class CameraDevice:
    """Représente une caméra physique."""
    
    def __init__(self, index: int):
        self.index = index
        self.cap: Optional[cv2.VideoCapture] = None
        self.is_capturing = False
        self._capture_thread: Optional[threading.Thread] = None
        self._frame_callback: Optional[Callable] = None
        self._latest_frame = None
        self._lock = threading.Lock()
    
    def open(self) -> bool:
        """Ouvre la caméra."""
        if not CV2_AVAILABLE:
            return False
        
        # Use DirectShow on Windows (avoids obsensor errors)
        self.cap = cv2.VideoCapture(self.index, _CAP_BACKEND)
        if self.cap.isOpened():
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            return True
        return False
    
    def close(self):
        """Ferme la caméra."""
        self.is_capturing = False  # Signal thread to stop first
        if self._capture_thread:
            self._capture_thread.join(timeout=2)
            self._capture_thread = None
        if self.cap:
            self.cap.release()
            self.cap = None
    
    def get_frame(self):
        """Récupère une frame."""
        if not self.cap or not self.cap.isOpened():
            return None
        ret, frame = self.cap.read()
        if ret:
            with self._lock:
                self._latest_frame = frame
            return frame
        return None
    
    def start_capture(self, callback: Callable = None):
        """Démarre la capture en continu."""
        if self.is_capturing:
            return
        self.is_capturing = True
        self._frame_callback = callback
        self._capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
        self._capture_thread.start()
    
    def stop_capture(self):
        """Arrête la capture."""
        self.is_capturing = False
        if self._capture_thread:
            self._capture_thread.join(timeout=2)
            self._capture_thread = None
    
    def _capture_loop(self):
        """Boucle de capture."""
        while self.is_capturing and self.cap and self.cap.isOpened():
            frame = self.get_frame()
            if frame is not None and self._frame_callback:
                self._frame_callback(frame)
            time.sleep(0.033)  # ~30 FPS
    
    def get_latest_frame(self):
        """Récupère la dernière frame."""
        with self._lock:
            return self._latest_frame.copy() if self._latest_frame is not None else None
    
    def save_frame(self, path: str) -> bool:
        """Sauvegarde la dernière frame."""
        frame = self.get_latest_frame()
        if frame is not None:
            cv2.imwrite(path, frame)
            return True
        return False
    
    @property
    def info(self) -> CameraInfo:
        """Retourne les infos de la caméra."""
        if not self.cap:
            return CameraInfo(self.index, f"Caméra {self.index}", (0, 0), 0, False)
        
        w = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = self.cap.get(cv2.CAP_PROP_FPS)
        return CameraInfo(self.index, f"Caméra {self.index}", (w, h), fps, self.cap.isOpened())


class CameraManager:
    """Gestionnaire de caméras — détecte et gère les caméras USB."""
    
    def __init__(self):
        self._cameras: dict[int, CameraDevice] = {}
        self._active_camera: Optional[int] = None
    
    def detect_cameras(self) -> list[CameraInfo]:
        """Détecte les caméras disponibles."""
        if not CV2_AVAILABLE:
            return []
        
        cameras = []
        for i in range(10):
            cap = cv2.VideoCapture(i, _CAP_BACKEND)
            if cap.isOpened():
                w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                fps = cap.get(cv2.CAP_PROP_FPS)
                cameras.append(CameraInfo(i, f"Caméra {i}", (w, h), fps, True))
                cap.release()
        return cameras
    
    def open_camera(self, index: int) -> bool:
        """Ouvre une caméra spécifique."""
        if index in self._cameras:
            return self._cameras[index].open()
        
        cam = CameraDevice(index)
        if cam.open():
            self._cameras[index] = cam
            self._active_camera = index
            return True
        return False
    
    def close_camera(self, index: int = None):
        """Ferme une caméra."""
        if index is None:
            index = self._active_camera
        
        if index in self._cameras:
            self._cameras[index].close()
            del self._cameras[index]  # Remove from dict to prevent stale state
            if self._active_camera == index:
                self._active_camera = None
    
    def close_all(self):
        """Ferme toutes les caméras."""
        # Snapshot to avoid RuntimeError from dict modification during iteration
        cameras = list(self._cameras.values())
        self._cameras.clear()
        self._active_camera = None
        for cam in cameras:
            cam.close()
    
    def get_camera(self, index: int = None) -> Optional[CameraDevice]:
        """Récupère une caméra."""
        if index is None:
            index = self._active_camera
        return self._cameras.get(index)
    
    @property
    def active_camera(self) -> Optional[int]:
        """Caméra active."""
        return self._active_camera
    
    @staticmethod
    def is_available() -> bool:
        """Vérifie si OpenCV est disponible."""
        return CV2_AVAILABLE


# Instance globale
camera_manager = CameraManager()
