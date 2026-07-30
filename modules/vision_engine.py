"""
vision_engine.py - Vision Avancée M16/M17 (Gaia-Supervisor)
Pipeline vision lourd EXCLUSIVEMENT sur Puissance (4070 Ti) :
- Scene Understanding: gemma4:12b (vision)
- Détection temps réel: YOLOv8n/YOLO-World (ONNX Runtime CUDA)
- Compréhension vidéo: Video-LLaVA / MoViNet (fenêtre glissante)
- Indexation RAG visuel: nomic-embed-text
"""
import sys
import time
import base64
import threading
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from collections import deque
import gaia_common as gc

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))



@dataclass
class VisionDetection:
    """Détection unique (YOLO)."""
    class_name: str
    bbox: List[int]           # [x, y, w, h]
    confidence: float
    track_id: Optional[int] = None


@dataclass
class SceneAnalysis:
    """Analyse scène complète (gemma4:12b vision)."""
    description: str
    objects: List[Dict]
    actions: List[str]
    scene_type: str
    confidence: float
    timestamp: float = field(default_factory=time.time)


@dataclass
class VideoSummary:
    """Résumé vidéo fenêtre glissante."""
    summary: str
    timeline: List[Dict]
    key_frames: List[int]
    duration_sec: float
    timestamp: float = field(default_factory=time.time)


class VisionEngine:
    """Moteur vision principal - tourne UNIQUEMENT sur Puissance (4070 Ti)."""
    
    def __init__(self):
        self.vision_model = gc.cfg("vision_model", "gemma4:12b")
        self.yolo_model_path = gc.cfg("yolo_model_path", "yolov8n.onnx")
        self.detection_classes = gc.cfg("vision_detection_classes", 
            ["person", "cell phone", "cup", "bottle", "book", "laptop", "chair", "tv", "remote"])
        self.alert_classes = gc.cfg("vision_alert_classes", ["person"])
        self.buffer_seconds = gc.cfg("vision_buffer_seconds", 30)
        self.analysis_fps = gc.cfg("vision_fps_analysis", 1)
        self.detection_fps = gc.cfg("vision_fps_detection", 10)
        
        # Buffer circulaire frames (derniers N secondes @ 1fps pour analyse)
        self._frame_buffer = deque(maxlen=self.buffer_seconds)
        self._detection_buffer = deque(maxlen=self.buffer_seconds * self.detection_fps)
        
        # YOLO session (lazy init)
        self._yolo_session = None
        self._yolo_lock = threading.Lock()
        
        # Alertes
        self._last_alert = {}
        self._alert_lock = threading.Lock()
        
        # RAG visuel
        self._rag_enabled = False
    
    def initialize_yolo(self):
        """Initialise YOLO ONNX Runtime CUDA (une seule fois)."""
        with self._yolo_lock:
            if self._yolo_session is not None:
                return
            try:
                import onnxruntime as ort
                providers = ['CUDAExecutionProvider', 'CPUExecutionProvider']
                self._yolo_session = ort.InferenceSession(self.yolo_model_path, providers=providers)
                gc.log_event("vision", f"YOLO initialisé: {self.yolo_model_path} sur CUDA", "info")
            except Exception as e:
                gc.log_event("vision", f"YOLO init error: {e}", "error")
                self._yolo_session = None
    
    def add_frame(self, frame_bgr, timestamp: float = None):
        """Ajoute une frame au buffer (appelé par Mini-PC via HTTP)."""
        ts = timestamp or time.time()
        # Encode en base64 pour stockage compact + gemma4
        import cv2
        _, buf = cv2.imencode('.jpg', frame_bgr, [cv2.IMWRITE_JPEG_QUALITY, 70])
        b64 = base64.b64encode(buf).decode()
        
        self._frame_buffer.append({"b64": b64, "ts": ts, "frame": frame_bgr})
        self._detection_buffer.append({"b64": b64, "ts": ts, "frame": frame_bgr})
    
    # --- 1. SCENE UNDERSTANDING (gemma4:12b vision) ---
    def analyze_scene(self, frame_bgr=None, prompt: str = "Décris la scène en 2-3 phrases.", 
                      use_buffer: bool = True) -> SceneAnalysis:
        """Analyse scène unique via gemma4:12b vision."""
        if frame_bgr is None:
            if not self._frame_buffer:
                return SceneAnalysis("", [], [], "unknown", 0.0)
            frame_bgr = self._frame_buffer[-1]["frame"]
        
        # Encode frame
        import cv2
        _, buf = cv2.imencode('.jpg', frame_bgr, [cv2.IMWRITE_JPEG_QUALITY, 80])
        b64 = base64.b64encode(buf).decode()
        
        messages = [
            {"role": "system", "content": "Tu es un système de supervision vidéo. Analyse l'image et réponds UNIQUEMENT en JSON."},
            {"role": "user", "content": [
                {"type": "text", "text": f"{prompt}\n\nSortie JSON STRICTE:\n{{\"description\": \"...\", \"objects\": [{{\"name\": \"...\", \"confidence\": 0.9}}], \"actions\": [\"...\"], \"scene_type\": \"indoor|outdoor|...\", \"confidence\": 0.0-1.0}}"},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}
            ]}
        ]
        
        try:
            response = gc.ollama_chat(messages, model=self.vision_model, format="json", temperature=0.1)
            data = gc.parse_json(response)
            return SceneAnalysis(
                description=data.get("description", ""),
                objects=data.get("objects", []),
                actions=data.get("actions", []),
                scene_type=data.get("scene_type", "unknown"),
                confidence=float(data.get("confidence", 0.5))
            )
        except Exception as e:
            gc.log_event("vision", f"Scene analysis error: {e}", "error")
            return SceneAnalysis("", [], [], "error", 0.0)
    
    # --- 2. DETECTION TEMPS REEL (YOLOv8 ONNX CUDA) ---
    def detect_objects(self, frame_bgr=None) -> List[VisionDetection]:
        """Détection objets YOLO temps réel (~5ms/frame sur 4070 Ti)."""
        if frame_bgr is None:
            if not self._detection_buffer:
                return []
            frame_bgr = self._detection_buffer[-1]["frame"]
        
        self.initialize_yolo()
        if self._yolo_session is None:
            return []
        
        import cv2
        import numpy as np
        
        # Preprocess: letterbox to 640x640
        h, w = frame_bgr.shape[:2]
        scale = min(640/w, 640/h)
        new_w, new_h = int(w*scale), int(h*scale)
        resized = cv2.resize(frame_bgr, (new_w, new_h))
        padded = np.full((640, 640, 3), 114, dtype=np.uint8)
        padded[:new_h, :new_w] = resized
        
        # Normalize
        inp = padded[:, :, ::-1].transpose(2, 0, 1).astype(np.float32) / 255.0
        inp = np.expand_dims(inp, 0)
        
        # Inference
        try:
            outputs = self._yolo_session.run(None, {"images": inp})[0]
            # Post-process YOLOv8
            detections = self._postprocess_yolo(outputs[0], w, h, scale)
            return detections
        except Exception as e:
            gc.log_event("vision", f"YOLO detect error: {e}", "error")
            return []
    
    def _postprocess_yolo(self, output, orig_w, orig_h, scale):
        """Post-process YOLOv8 output -> VisionDetection list."""
        import numpy as np
        detections = []
        # output shape: (84, 8400) for YOLOv8n
        output = output.T  # (8400, 84)
        boxes = output[:, :4]
        scores = output[:, 4:]
        
        # Filter by confidence
        max_scores = scores.max(axis=1)
        mask = max_scores > 0.25
        if not mask.any():
            return []
        
        boxes = boxes[mask]
        scores = scores[mask]
        class_ids = scores.argmax(axis=1)
        confs = max_scores[mask]
        
        # NMS per class
        for cls_id in np.unique(class_ids):
            cls_mask = class_ids == cls_id
            if not cls_mask.any():
                continue
            cls_boxes = boxes[cls_mask]
            cls_confs = confs[cls_mask]
            
            # xywh -> xyxy (normalized)
            x, y, w, h = cls_boxes.T
            x1 = (x - w/2) / 640 * orig_w
            y1 = (y - h/2) / 640 * orig_h
            x2 = (x + w/2) / 640 * orig_w
            y2 = (y + h/2) / 640 * orig_h
            
            # Simple NMS
            indices = cv2.dnn.NMSBoxes(
                np.column_stack([x1, y1, x2-x1, y2-y1]).astype(int).tolist(),
                cls_confs.tolist(), 0.25, 0.45
            )
            if len(indices) == 0:
                continue
            indices = indices.flatten() if hasattr(indices, 'flatten') else [indices]
            
            class_name = self._get_class_name(cls_id)
            for i in indices:
                detections.append(VisionDetection(
                    class_name=class_name,
                    bbox=[int(x1[i]), int(y1[i]), int(x2[i]-x1[i]), int(y2[i]-y1[i])],
                    confidence=float(cls_confs[i])
                ))
        return detections
    
    def _get_class_name(self, class_id: int) -> str:
        """COCO class names for YOLOv8."""
        coco = ["person", "bicycle", "car", "motorcycle", "airplane", "bus", "train", "truck", "boat",
                "traffic light", "fire hydrant", "stop sign", "parking meter", "bench", "bird", "cat",
                "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra", "giraffe", "backpack",
                "umbrella", "handbag", "tie", "suitcase", "frisbee", "skis", "snowboard", "sports ball",
                "kite", "baseball bat", "baseball glove", "skateboard", "surfboard", "tennis racket",
                "bottle", "wine glass", "cup", "fork", "knife", "spoon", "bowl", "banana", "apple",
                "sandwich", "orange", "broccoli", "carrot", "hot dog", "pizza", "donut", "cake",
                "chair", "couch", "potted plant", "bed", "dining table", "toilet", "tv", "laptop",
                "mouse", "remote", "keyboard", "cell phone", "microwave", "oven", "toaster", "sink",
                "refrigerator", "book", "clock", "vase", "scissors", "teddy bear", "hair drier", "toothbrush"]
        return coco[class_id] if class_id < len(coco) else f"class_{class_id}"
    
    # --- 3. VIDEO UNDERSTANDING (fenêtre glissante) ---
    def summarize_video(self, duration_sec: int = 30) -> VideoSummary:
        """Résume vidéo últimos N secondes via échantillonnage + gemma4:12b."""
        if len(self._frame_buffer) < 2:
            return VideoSummary("", [], [], 0)
        
        # Échantillonne 2fps sur la fenêtre
        frames_to_analyze = min(len(self._frame_buffer), duration_sec * 2)
        step = max(1, len(self._frame_buffer) // frames_to_analyze)
        sampled = list(self._frame_buffer)[-frames_to_analyze::step][:frames_to_analyze]
        
        # Prépare frames base64
        frames_b64 = [f["b64"] for f in sampled]
        
        # Prompt vidéo
        messages = [
            {"role": "system", "content": "Tu analyses une séquence vidéo (frames échantillonnées). Résume les actions."},
            {"role": "user", "content": [
                {"type": "text", "text": f"Voici {len(frames_b64)} frames sur ~{duration_sec}s. Résume les actions principales, qui fait quoi, objets manipulés. Sortie JSON: {{\"summary\": \"...\", \"timeline\": [{{\"t\": 0, \"action\": \"...\"}}], \"key_frames\": [0, 5, 12]}}"},
            ] + [{"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}} for b64 in frames_b64]
            }
        ]
        
        try:
            response = gc.ollama_chat(messages, model=self.vision_model, format="json", temperature=0.2)
            data = gc.parse_json(response)
            return VideoSummary(
                summary=data.get("summary", ""),
                timeline=data.get("timeline", []),
                key_frames=data.get("key_frames", []),
                duration_sec=duration_sec
            )
        except Exception as e:
            gc.log_event("vision", f"Video summary error: {e}", "error")
            return VideoSummary("", [], [], duration_sec)
    
    # --- 4. INDEXATION RAG VISUEL ---
    def index_frame(self, frame_bgr=None, metadata: Dict = None) -> bool:
        """Indexe une frame dans memory_store (RAG visuel via nomic-embed-text)."""
        try:
            from core.memory_store import add
            if frame_bgr is None:
                frame_bgr = self._frame_buffer[-1]["frame"]
            # Analyse scène pour texte indexable
            analysis = self.analyze_scene(frame_bgr)
            text = f"Scène: {analysis.description}. Objets: {', '.join(o.get('name','') for o in analysis.objects)}. Actions: {', '.join(analysis.actions)}"
            meta = metadata or {}
            meta.update({"vision_ts": time.time(), "scene_type": analysis.scene_type, "confidence": analysis.confidence})
            add(text, category="vision", weight=1.0, sujet=meta.get("sujet", "vision"), meta=meta)
            return True
        except Exception as e:
            gc.log_event("vision", f"RAG index error: {e}", "error")
            return False
    
    # --- ALERTES ---
    def check_alerts(self, detections: List[VisionDetection]):
        """Vérifie classes d'alerte et envoie ntfy."""
        for det in detections:
            if det.class_name in self.alert_classes:
                with self._alert_lock:
                    now = time.time()
                    if now - self._last_alert.get(det.class_name, 0) > 60:  # 1 min cooldown
                        self._last_alert[det.class_name] = now
                        try:
                            import gaia_notify as gn
                            gn.notify(f"⚠ {det.class_name} détecté", 
                                    f"Confiance: {det.confidence:.0%}, Position: {det.bbox}", 
                                    priority="high")
                        except Exception:
                            pass


# Singleton global
_vision_engine = None
_vision_lock = threading.Lock()


def get_vision_engine() -> VisionEngine:
    global _vision_engine
    with _vision_lock:
        if _vision_engine is None:
            _vision_engine = VisionEngine()
        return _vision_engine


# Helpers pour endpoints
def vision_analyze(frame_b64: str, prompt: str = None) -> SceneAnalysis:
    import cv2, numpy as np
    img_data = base64.b64decode(frame_b64)
    frame = cv2.imdecode(np.frombuffer(img_data, np.uint8), cv2.IMREAD_COLOR)
    return get_vision_engine().analyze_scene(frame, prompt or "Décris la scène.")

def vision_detect(frame_b64: str) -> List[VisionDetection]:
    import cv2, numpy as np
    img_data = base64.b64decode(frame_b64)
    frame = cv2.imdecode(np.frombuffer(img_data, np.uint8), cv2.IMREAD_COLOR)
    return get_vision_engine().detect_objects(frame)

def vision_summarize(duration: int = 30) -> VideoSummary:
    return get_vision_engine().summarize_video(duration)

def vision_index_frame(frame_b64: str = None, metadata: Dict = None) -> bool:
    if frame_b64:
        import cv2, numpy as np
        img_data = base64.b64decode(frame_b64)
        frame = cv2.imdecode(np.frombuffer(img_data, np.uint8), cv2.IMREAD_COLOR)
        return get_vision_engine().index_frame(frame, metadata)
    return get_vision_engine().index_frame(None, metadata)


# Test ad-hoc
if __name__ == "__main__":
    ve = VisionEngine()
    gc.log_event("auto", "VisionEngine init OK", "info")
    gc.log_event("auto", f"Vision model: {ve.vision_model}", "info")
    gc.log_event("auto", f"YOLO model: {ve.yolo_model_path}", "info")
    gc.log_event("auto", f"Detection classes: {ve.detection_classes}", "info")