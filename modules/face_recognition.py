"""modules/face_recognition.py — Reconnaissance faciale via Faceplugin SDK.

SDK: https://github.com/Faceplugin-ltd/Open-Source-Face-Recognition-SDK
Fonctionnalités: détection, landmarks, embedding, comparaison, pose.
"""
from __future__ import annotations

import json
import logging
import os
import sys
from pathlib import Path
from typing import Optional

import cv2
import numpy as np

logger = logging.getLogger(__name__)

# Chemin vers le repo Faceplugin SDK
FACEPLUGIN_PATH = Path("C:/Users/sangoku/FaceRecognition-repo")


class FaceRecognition:
    """Module de reconnaissance faciale (100% local, Trust=0)."""
    
    def __init__(self):
        self.is_available = self._check_availability()
        self._detector = None
        self._landmarker = None
        self._feature_extractor = None
        self._pose_estimator = None
        self._known_faces: dict[str, np.ndarray] = {}  # nom → embedding
        self._load_known_faces()
    
    def _check_availability(self) -> bool:
        """Vérifie si le SDK est installé."""
        return FACEPLUGIN_PATH.exists() and (FACEPLUGIN_PATH / "run.py").exists()
    
    def _lazy_load(self):
        """Charge les modules du SDK à la demande."""
        if not self.is_available:
            return False
        
        if self._detector is None:
            try:
                sys.path.insert(0, str(FACEPLUGIN_PATH))
                from face_detect.detect_imgs import get_face_boundingbox
                from face_landmark.GetLandmark import get_face_landmark
                from face_feature.GetFeature import get_face_feature
                from face_pose.GetPose import get_face_pose
                
                self._detector = get_face_boundingbox
                self._landmarker = get_face_landmark
                self._feature_extractor = get_face_feature
                self._pose_estimator = get_face_pose
                logger.info("Faceplugin SDK chargé")
                return True
            except Exception as e:
                logger.error(f"Erreur chargement SDK: {e}")
                return False
        return True
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Détection
    # ═══════════════════════════════════════════════════════════════════════════
    
    def detect(self, image: np.ndarray, max_faces: int = 5) -> list[dict]:
        """Détecte les visages dans une image.
        
        Returns:
            Liste de dicts avec: bbox (x1,y1,x2,y2), score, landmarks, pose, embedding
        """
        if not self._lazy_load():
            return []
        
        try:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Détection
            boxes, scores = self._detector(image)
            boxes = boxes[:max_faces]
            scores = scores[:max_faces]
            
            results = []
            for i, (box, score) in enumerate(zip(boxes, scores)):
                bbox = box.data.numpy().astype(int)
                landmark = self._landmarker(gray, box).data.numpy()
                pose = self._pose_estimator(box, landmark)
                align_img, feature = self._feature_extractor(image, landmark)
                
                results.append({
                    "bbox": bbox.tolist(),  # [x1, y1, x2, y2]
                    "score": float(score),
                    "landmark": landmark.tolist(),
                    "pose": pose,
                    "embedding": feature,
                })
            
            return results
        except Exception as e:
            logger.error(f"Erreur détection: {e}")
            return []
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Reconnaissance
    # ═══════════════════════════════════════════════════════════════════════════
    
    def register_face(self, name: str, image: np.ndarray) -> bool:
        """Enregistre un visage."""
        results = self.detect(image, max_faces=1)
        if not results:
            return False
        
        self._known_faces[name] = results[0]["embedding"]
        self._save_known_faces()
        return True
    
    def identify(self, image: np.ndarray, threshold: float = 75.0) -> list[dict]:
        """Identifie les visages connus.
        
        Returns:
            Liste de dicts avec: name, score, bbox
        """
        results = self.detect(image)
        identified = []
        
        for r in results:
            best_name = "Inconnu"
            best_score = 0.0
            
            for name, known_embedding in self._known_faces.items():
                score = self._cosine_similarity(r["embedding"], known_embedding)
                if score > best_score:
                    best_score = score
                    best_name = name
            
            identified.append({
                "name": best_name if best_score > threshold else "Inconnu",
                "score": best_score,
                "bbox": r["bbox"],
            })
        
        return identified
    
    def compare(self, image1: np.ndarray, image2: np.ndarray) -> float:
        """Compare deux visages. Retourne un score de similarité (0-100)."""
        results1 = self.detect(image1, max_faces=1)
        results2 = self.detect(image2, max_faces=1)
        
        if not results1 or not results2:
            return 0.0
        
        return self._cosine_similarity(results1[0]["embedding"], results2[0]["embedding"])
    
    def _cosine_similarity(self, feat1, feat2) -> float:
        """Calcule la similarité cosinus entre deux embeddings."""
        feat1 = np.array(feat1).flatten()
        feat2 = np.array(feat2).flatten()
        return float(np.dot(feat1, feat2) / (np.linalg.norm(feat1) * np.linalg.norm(feat2)) * 50 + 50)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Persistance
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _save_known_faces(self):
        """Sauvegarde les visages connus."""
        data = {name: emb.tolist() if isinstance(emb, np.ndarray) else emb 
                for name, emb in self._known_faces.items()}
        filepath = Path("C:/Users/sangoku/Gaia-Supervisor/output/known_faces.json")
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w") as f:
            json.dump(data, f)
    
    def _load_known_faces(self):
        """Charge les visages connus."""
        filepath = Path("C:/Users/sangoku/Gaia-Supervisor/output/known_faces.json")
        if filepath.exists():
            with open(filepath) as f:
                data = json.load(f)
            self._known_faces = {name: np.array(emb) for name, emb in data.items()}
    
    def delete_face(self, name: str) -> bool:
        """Supprime un visage enregistré."""
        if name in self._known_faces:
            del self._known_faces[name]
            self._save_known_faces()
            return True
        return False
    
    def get_known_faces(self) -> list[str]:
        """Liste les noms des visages enregistrés."""
        return list(self._known_faces.keys())
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Utilitaires
    # ═══════════════════════════════════════════════════════════════════════════
    
    def draw_detections(self, image: np.ndarray, detections: list[dict]) -> np.ndarray:
        """Dessine les bounding boxes et noms sur l'image."""
        img = image.copy()
        for det in detections:
            x1, y1, x2, y2 = det["bbox"]
            name = det.get("name", "Inconnu")
            score = det.get("score", 0)
            
            # Bounding box
            color = (0, 255, 0) if name != "Inconnu" else (0, 0, 255)
            cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
            
            # Label
            label = f"{name} ({score:.1f}%)"
            cv2.putText(img, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        return img
    
    def get_status(self) -> dict:
        """Statut du module."""
        return {
            "available": self.is_available,
            "path": str(FACEPLUGIN_PATH),
            "known_faces": len(self._known_faces),
            "names": list(self._known_faces.keys()),
        }


# Instance globale
face_recognition = FaceRecognition()
