"""
vision_engine.py - Vision Avancée M16/M17 (Gaia-Supervisor)
Pipeline vision lourd EXCLUSIVEMENT sur Puissance (4070 Ti) :
- Scene Understanding: gemma4:12b (vision)
- Détection temps réel: YOLOv8n/YOLO-World (ONNX Runtime CUDA)
- Compréhension vidéo: Video-LLaVA / MoViNet (fenêtre glissante)
- Indexation RAG visuel: nomic-embed-text
"""
import sys
import os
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


_cv2mod = None  # V65 : cache cv2 module (None=unknown, False=broken, module=ok)


def _cv2_vision():
    """Import cv2 paresseux pour vision_engine — tolerant au crash (pas de global name clash)."""
    if _cv2mod is None:
        try:
            import cv2 as _c
            _c.imencode  # teste l'import
            globals()["_cv2mod"] = _c
        except Exception:
            globals()["_cv2mod"] = False
    return None if _cv2mod is False else _cv2mod


def _encode_jpeg_b64(frame) -> str:
    """Encode ndarray BGR→JPEG base64. cv2 si dispo, sinon fallback numpy (raw)."""
    import numpy as np
    cv = _cv2_vision()
    if cv is not None and frame is not None:
        try:
            _, buf = cv.imencode(".jpg", np.asarray(frame), [cv.IMWRITE_JPEG_QUALITY, 70])
            return base64.b64encode(buf).decode()
        except Exception:
            pass
    # fallback : raw base64 (pas de compression, mais trust=0 + ne crash pas)
    return base64.b64encode(np.asarray(frame).tobytes()).decode()


class VisionEngine:
    """Moteur vision principal - tourne UNIQUEMENT sur Puissance (4070 Ti)."""
    
    def __init__(self):
        self.vision_model = gc.cfg("vision_model", "gemma4:12b")
        self.yolo_model_path = str(gc.path("models") / gc.cfg("yolo_model_path", "yolov8n.onnx"))
        # V65 : cv2 est CASSÉ dans venv Gaia → on garde le path absolu (NORME : 0 chemin en dur)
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
        # V65 : cv2 lazy — fallback numpy JPEG brut si cv2 cassé (venv)
        b64 = _encode_jpeg_b64(frame_bgr)
        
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
        
        # V65 : cv2 lazy (cassé venv) — numpy si absent
        cv = _cv2_vision()
        import numpy as np
        
        # Preprocess: letterbox to 640x640
        h, w = frame_bgr.shape[:2]
        scale = min(640/w, 640/h)
        new_w, new_h = int(w*scale), int(h*scale)
        if cv is not None:
            resized = cv.resize(frame_bgr, (new_w, new_h))
        else:
            # fallback numpy nearest (cv2 cassé)
            ys = (np.arange(new_h) * h / max(new_h,1)).astype(int).clip(0, h-1)
            xs = (np.arange(new_w) * w / max(new_w,1)).astype(int).clip(0, w-1)
            resized = np.asarray(frame_bgr)[ys][:, xs]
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


# --- V62 : pipeline visuel image -> analyse (gemma3-4b-vision) ---
# Trust=0 : lecture image uniquement (cv2/PIL), aucune ecriture locale.
# Sim mode : GAIA_VISION_BACKEND=sim -> resultat factice (tests offline).
_MAX_IMAGE_PX = 1024  # dimension max (w ou h) -> resize conservant le ratio


def _v62_load_image(image_path: str):
    """Charge une image et la reencode en JPEG base64, resize <= 1024px.

    cv2 en priorite (coherence avec le reste du module), PIL en fallback
    (cv2 peut etre brise: numpy 2.x). Trust=0 : lecture seule, pas d'écriture
    disque (encodage en memoire uniquement).
    Retour : (b64_jpeg_str, (w, h)) ou lève en cas d'echec total.
    """
    path_str = str(image_path)
    if not Path(path_str).is_file():
        raise FileNotFoundError(f"image introuvable: {path_str}")

    frame_bgr = None
    w = h = 0
    # --- (a) Chargement : cv2 d'abord, PIL sinon ---
    try:
        import cv2
        frame_bgr = cv2.imread(path_str, cv2.IMREAD_COLOR)
        if frame_bgr is not None:
            h, w = frame_bgr.shape[:2]
    except Exception as e:
        gc.log_event("vision", f"cv2.imread indisponible ({e}) -> fallback PIL", "debug")
        frame_bgr = None

    b64 = None
    if frame_bgr is not None and frame_bgr.size > 0:
        # --- (b) Resize <= 1024px (max dimension, ratio conserve) ---
        if max(w, h) > _MAX_IMAGE_PX:
            scale = _MAX_IMAGE_PX / float(max(w, h))
            new_w, new_h = max(1, int(w * scale)), max(1, int(h * scale))
            try:
                frame_bgr = cv2.resize(frame_bgr, (new_w, new_h),
                                       interpolation=cv2.INTER_AREA)
            except Exception as e:
                gc.log_event("vision", f"cv2.resize warning: {e}", "warning")
        # --- Encode JPEG base64 (memoire) ---
        try:
            ok_enc, buf = cv2.imencode(".jpg", frame_bgr, [cv2.IMWRITE_JPEG_QUALITY, 85])
            if ok_enc:
                b64 = base64.b64encode(buf).decode("ascii")
        except Exception as e:
            gc.log_event("vision", f"cv2.imencode warning: {e}", "warning")
            b64 = None

    if not b64:
        # Fallback PIL (souvent disponible meme quand cv2 est casse)
        from PIL import Image
        import io
        resample = getattr(getattr(Image, "Resampling", Image), "LANCZOS", 1)
        with Image.open(path_str) as im:
            im = im.convert("RGB")  # JPEG exige RGB
            w, h = im.size
            if max(w, h) > _MAX_IMAGE_PX:
                scale = _MAX_IMAGE_PX / float(max(w, h))
                im = im.resize((max(1, int(w * scale)), max(1, int(h * scale))),
                               resample=resample)
            buf = io.BytesIO()
            im.save(buf, format="JPEG", quality=85)
            b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        w, h = im.size

    if not b64:
        raise RuntimeError("echec encodage image en base64")
    return b64, (w, h)


def _v62_ollama_native_chat(model: str, prompt: str, image_b64: str,
                            timeout: int = 30) -> str:
    """Fallback requete directe requests vers l'API native Ollama /api/chat.

    Utilise le format images[] (natif Ollama). Retourne '' en cas d'echec
    (ne lève jamais, pour garder le pipeline Tolérant > parfait).
    """
    import requests
    base = str(gc.cfg("ollama_base", gc.OLLAMA_BASE_DEFAULT))
    url = f"{base.rstrip('/')}/api/chat"
    payload = {
        "model": model,
        "stream": False,
        "format": "json",
        "messages": [
            {"role": "system",
             "content": "Tu es un systeme de surveillance. Tu rends toujours du JSON strict."},
            {"role": "user", "content": prompt, "images": [image_b64]},
        ],
    }
    try:
        r = requests.post(url, json=payload, timeout=timeout)
        if r.status_code != 200:
            gc.log_event("vision", f"/api/chat HTTP {r.status_code}", "warning")
            return ""
        # decode tolerant (utf-8, errors=replace) — norme Gaia
        text = r.text
        try:
            data = r.json()
        except Exception:
            return ""
        return (data.get("message") or {}).get("content", "") or ""
    except requests.exceptions.Timeout:
        gc.log_event("vision", f"/api/chat timeout > {timeout}s", "warning")
        return ""
    except Exception as e:
        gc.log_event("vision", f"/api/chat error: {e}", "error")
        return ""


def vision_analyze_image(image_path: str, model: str = "gemma3-4b-vision") -> Dict[str, Any]:
    """Pipeline visuel image -> analyse (Volume 62).

    (a) charge l'image (cv2/PIL), (b) redimensionne a <= 1024px (max dim,
    ratio conserve), (c) appelle le modele vision via Ollama
    (requete OpenAI-compatible image_url via gc.ollama_chat, timeout=30,
    fallback directe /api/chat native), (d) parse la reponse en JSON.

    Trust=0 : lecture image uniquement, aucune ecriture locale.
    Sim mode : GAIA_VISION_BACKEND=sim -> resultat factice ok=True.

    Retour : {"ok": bool, "description": str,
              "objects": [{"label": str, "conf": float}],
              "confidence_avg": float}
    """
    # --- Sim mode (tests offline / CI, pas de backend reel) ---
    backend = os.environ.get("GAIA_VISION_BACKEND", "").strip().lower()
    if backend == "sim":
        return {
            "ok": True,
            "description": "Simulation V62 : scene simulee (personne devant un "
                           "poste de travail, ecran allume, bureau clair).",
            "objects": [
                {"label": "person", "conf": 0.97},
                {"label": "laptop", "conf": 0.88},
                {"label": "desk", "conf": 0.91},
            ],
            "confidence_avg": round((0.97 + 0.88 + 0.91) / 3, 4),
            "_model": model,
        }

    # --- (a)+(b) Chargement + resize + encode base64 jpeg ---
    try:
        b64, _dims = _v62_load_image(image_path)
    except Exception as e:
        gc.log_event("vision", f"V62 load error: {e}", "error")
        return gc.err(f"impossible de charger l'image: {e}", code="E_IMAGE_LOAD")

    data_url = f"data:image/jpeg;base64,{b64}"

    # --- (c) Appel modele vision (format image_url, timeout=30) ---
    prompt = (
        "Tu es un systeme de surveillance. Analyse l'image fournie et rends "
        "UNIQUEMENT un JSON strict de la forme : "
        "{\"description\": \"<texte>\", "
        "\"objects\": [{\"label\": \"<nom>\", \"conf\": 0.0-1.0}], "
        "\"confidence\": 0.0-1.0}. Aucun autre texte autorise."
    )
    messages = [
        {"role": "system",
         "content": "Tu es un systeme de surveillance. Tu rends toujours du JSON strict."},
        {"role": "user", "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": data_url}},
        ]},
    ]

    raw = ""
    # 1) Chemin principal : client Ollama resilient (OpenAI-compatible)
    try:
        raw = gc.ollama_chat(messages, model=model, timeout=30, temperature=0.1,
                             format="json", fallback=False) or ""
    except Exception as e:
        gc.log_event("vision", f"V62 ollama_chat error: {e}", "error")
        raw = ""

    # 2) Fallback natif /api/chat (requests timeout=30) si le client principal
    #    n'a rien renvoye (ex: Ollama down ou modele inconnu)
    if not raw or not raw.strip():
        raw = _v62_ollama_native_chat(model, prompt, b64, timeout=30)

    # --- (d) Parsing reponse -> {ok, description, objects, confidence_avg} ---
    if not raw or not raw.strip():
        return gc.err("aucune reponse du modele vision", code="E_NO_RESPONSE")

    data = gc.parse_json(raw)
    if not isinstance(data, dict) or not data:
        return gc.err("reponse vision JSON illisible", code="E_PARSE")

    objects = []
    for o in (data.get("objects") or []):
        if isinstance(o, dict):
            label = o.get("label") or o.get("name") or ""
            try:
                conf = float(o.get("conf") or o.get("confidence") or 0.0)
            except (TypeError, ValueError):
                conf = 0.0
            if label:
                objects.append({"label": str(label), "conf": conf})
        elif isinstance(o, str) and o:
            objects.append({"label": o, "conf": 0.5})

    raw_conf = data.get("confidence") or data.get("confidence_avg") or 0.0
    try:
        conf_val = float(raw_conf) if raw_conf is not None else 0.0
    except (TypeError, ValueError):
        conf_val = 0.0

    if objects:
        confidence_avg = sum(o["conf"] for o in objects) / len(objects)
    else:
        confidence_avg = conf_val if conf_val > 0 else 0.5

    return {
        "ok": True,
        "description": str(data.get("description", "") or raw.strip()[:500]),
        "objects": objects,
        "confidence_avg": round(float(confidence_avg), 4),
        "_model": model,
    }


# Test ad-hoc
if __name__ == "__main__":
    ve = VisionEngine()
    gc.log_event("auto", "VisionEngine init OK", "info")
    gc.log_event("auto", f"Vision model: {ve.vision_model}", "info")
    gc.log_event("auto", f"YOLO model: {ve.yolo_model_path}", "info")
    gc.log_event("auto", f"Detection classes: {ve.detection_classes}", "info")
    has_v62 = callable(globals().get("vision_analyze_image"))
    gc.log_event("auto", f"V62 vision_analyze_image present: {has_v62}", "info")