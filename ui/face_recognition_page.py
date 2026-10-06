"""Page Reconnaissance Faciale pour Gaia-Opal."""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QTextEdit,
    QTabWidget, QLineEdit, QTableWidget, QTableWidgetItem, QHeaderView,
    QGroupBox, QFormLayout, QComboBox, QMessageBox, QFileDialog
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QImage, QPixmap
try:
    import cv2
except Exception:
    cv2 = None
import numpy as np

from modules.face_recognition import face_recognition
from modules.camera_manager import camera_manager


class FaceRecognitionPage(QWidget):
    """Page de reconnaissance faciale."""
    
    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self._build_ui()
        self._check_availability()
    
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        # Header
        header = QHBoxLayout()
        title = QLabel("👤 Reconnaissance")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        
        self.status_label = QLabel("Vérification...")
        self.status_label.setStyleSheet("color: #fbbf24; font-size: 12px;")
        header.addWidget(self.status_label)
        layout.addLayout(header)
        
        # Onglets
        tabs = QTabWidget()
        
        tabs.addTab(self._create_detect_widget(), "🔍 Détection")
        tabs.addTab(self._create_register_widget(), "📝 Enregistrer")
        tabs.addTab(self._create_identify_widget(), "🔎 Identifier")
        tabs.addTab(self._create_manage_widget(), "👥 Gérer")
        
        layout.addWidget(tabs, 1)
    
    def _check_availability(self):
        """Vérifie si le SDK est disponible."""
        if face_recognition.is_available:
            self.status_label.setText("✅ SDK disponible")
            self.status_label.setStyleSheet("color: #34d399; font-size: 12px;")
        else:
            self.status_label.setText("❌ SDK non disponible")
            self.status_label.setStyleSheet("color: #f87171; font-size: 12px;")
    
    def _create_detect_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Contrôles
        controls = QHBoxLayout()
        
        self.cam_combo = QComboBox()
        self.cam_combo.addItem("Caméra 0")
        controls.addWidget(self.cam_combo)
        
        self.btn_start = QPushButton("▶ Démarrer")
        self.btn_start.clicked.connect(self._start_detection)
        controls.addWidget(self.btn_start)
        
        self.btn_stop = QPushButton("⏹ Arrêter")
        self.btn_stop.clicked.connect(self._stop_detection)
        controls.addWidget(self.btn_stop)
        
        self.btn_capture = QPushButton("📷 Capturer")
        self.btn_capture.clicked.connect(self._capture_frame)
        controls.addWidget(self.btn_capture)
        
        controls.addStretch()
        layout.addLayout(controls)
        
        # Affichage
        self.video_label = QLabel("Flux vidéo")
        self.video_label.setMinimumHeight(300)
        self.video_label.setStyleSheet("background: #000; border: 1px solid #333; color: #666;")
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.video_label)
        
        # Résultats
        self.detect_results = QTextEdit()
        self.detect_results.setReadOnly(True)
        self.detect_results.setMaximumHeight(100)
        layout.addWidget(self.detect_results)
        
        return widget
    
    def _create_register_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Formulaire
        form = QFormLayout()
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Nom de la personne")
        form.addRow("Nom:", self.name_input)
        
        self.photo_path = QLineEdit()
        self.photo_path.setPlaceholderText("Chemin de la photo")
        form.addRow("Photo:", self.photo_path)
        
        browse_btn = QPushButton("📂 Parcourir")
        browse_btn.clicked.connect(self._browse_photo)
        form.addRow("", browse_btn)
        
        layout.addLayout(form)
        
        # Bouton enregistrer
        register_btn = QPushButton("💾 Enregistrer le visage")
        register_btn.setObjectName("accentButton")
        register_btn.clicked.connect(self._register_face)
        layout.addWidget(register_btn)
        
        # Aperçu
        self.preview_label = QLabel("Aperçu")
        self.preview_label.setMinimumHeight(200)
        self.preview_label.setStyleSheet("background: #000; border: 1px solid #333;")
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.preview_label)
        
        layout.addStretch()
        return widget
    
    def _create_identify_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Contrôles
        controls = QHBoxLayout()
        
        self.identify_cam_combo = QComboBox()
        self.identify_cam_combo.addItem("Caméra 0")
        controls.addWidget(self.identify_cam_combo)
        
        self.btn_identify_start = QPushButton("▶ Identifier")
        self.btn_identify_start.clicked.connect(self._start_identification)
        controls.addWidget(self.btn_identify_start)
        
        self.btn_identify_stop = QPushButton("⏹ Arrêter")
        self.btn_identify_stop.clicked.connect(self._stop_identification)
        controls.addWidget(self.btn_identify_stop)
        
        controls.addStretch()
        layout.addLayout(controls)
        
        # Affichage
        self.identify_video_label = QLabel("Flux vidéo")
        self.identify_video_label.setMinimumHeight(300)
        self.identify_video_label.setStyleSheet("background: #000; border: 1px solid #333; color: #666;")
        self.identify_video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.identify_video_label)
        
        # Résultats
        self.identify_results = QTextEdit()
        self.identify_results.setReadOnly(True)
        self.identify_results.setMaximumHeight(100)
        layout.addWidget(self.identify_results)
        
        return widget
    
    def _create_manage_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Boutons
        controls = QHBoxLayout()
        
        refresh_btn = QPushButton("🔄 Rafraîchir")
        refresh_btn.clicked.connect(self._refresh_faces)
        controls.addWidget(refresh_btn)
        
        delete_btn = QPushButton("🗑 Supprimer")
        delete_btn.clicked.connect(self._delete_face)
        controls.addWidget(delete_btn)
        
        controls.addStretch()
        layout.addLayout(controls)
        
        # Tableau
        self.faces_table = QTableWidget()
        self.faces_table.setHorizontalHeaderLabels(["Nom", "Date"])
        self.faces_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.faces_table)
        
        # Statut
        self.faces_status = QLabel("Aucun visage enregistré")
        self.faces_status.setStyleSheet("color: #a1a1aa;")
        layout.addWidget(self.faces_status)
        
        self._refresh_faces()
        return widget
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Actions
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _start_detection(self):
        """Démarre la détection en temps réel."""
        QMessageBox.information(self, "Info", "Détection en temps réel\n(à implémenter avec flux vidéo)")
    
    def _stop_detection(self):
        """Arrête la détection."""
        pass
    
    def _capture_frame(self):
        """Capture une frame de la caméra."""
        cam = camera_manager
        if cam.open_camera(0):
            frame = cam.get_camera(0).get_frame()
            if frame is not None:
                # Détecter les visages
                results = face_recognition.detect(frame)
                
                # Dessiner les bounding boxes
                img = face_recognition.draw_detections(frame, results)
                
                # Afficher
                self._display_image(img, self.video_label)
                
                # Résultats
                text = f"{len(results)} visage(s) détecté(s)\n"
                for r in results:
                    text += f"  - Score: {r['score']:.2f}, Pose: {r['pose']}\n"
                self.detect_results.setText(text)
            
            cam.close_camera(0)
    
    def _browse_photo(self):
        """Ouvre un fichier photo."""
        path, _ = QFileDialog.getOpenFileName(self, "Choisir une photo", "", "Images (*.png *.jpg *.jpeg)")
        if path:
            self.photo_path.setText(path)
            self._preview_photo(path)
    
    def _preview_photo(self, path: str):
        """Affiche un aperçu de la photo."""
        img = cv2.imread(path)
        if img is not None:
            self._display_image(img, self.preview_label)
    
    def _display_image(self, img: np.ndarray, label: QLabel):
        """Affiche une image OpenCV dans un QLabel."""
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        qimg = QImage(rgb.data, w, h, ch * w, QImage.Format.Format_RGB888)
        pixmap = QPixmap.fromImage(qimg).scaled(
            label.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
        )
        label.setPixmap(pixmap)
    
    def _register_face(self):
        """Enregistre un visage."""
        name = self.name_input.text().strip()
        path = self.photo_path.text().strip()
        
        if not name:
            QMessageBox.warning(self, "Erreur", "Entrez un nom")
            return
        if not path:
            QMessageBox.warning(self, "Erreur", "Choisissez une photo")
            return
        
        img = cv2.imread(path)
        if img is None:
            QMessageBox.warning(self, "Erreur", "Impossible de charger l'image")
            return
        
        if face_recognition.register_face(name, img):
            QMessageBox.information(self, "Succès", f"Visage '{name}' enregistré")
            self.name_input.clear()
            self.photo_path.clear()
            self._refresh_faces()
        else:
            QMessageBox.warning(self, "Erreur", "Aucun visage détecté")
    
    def _start_identification(self):
        """Démarre l'identification en temps réel."""
        QMessageBox.information(self, "Info", "Identification en temps réel\n(à implémenter avec flux vidéo)")
    
    def _stop_identification(self):
        """Arrête l'identification."""
        pass
    
    def _refresh_faces(self):
        """Rafraîchit la liste des visages."""
        names = face_recognition.get_known_faces()
        self.faces_table.setRowCount(0)
        
        for name in names:
            row = self.faces_table.rowCount()
            self.faces_table.insertRow(row)
            self.faces_table.setItem(row, 0, QTableWidgetItem(name))
            self.faces_table.setItem(row, 1, QTableWidgetItem("—"))
        
        self.faces_status.setText(f"{len(names)} visage(s) enregistré(s)")
    
    def _delete_face(self):
        """Supprime un visage."""
        row = self.faces_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Erreur", "Sélectionnez un visage")
            return
        
        name = self.faces_table.item(row, 0).text()
        if face_recognition.delete_face(name):
            QMessageBox.information(self, "Succès", f"Visage '{name}' supprimé")
            self._refresh_faces()
