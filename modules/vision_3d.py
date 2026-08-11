"""
vision_3d.py — V230 : Interface 3D webcam (vision agentique).

Capture la webcam (via OpenCV ou Frigate RTSP), détecte visages/objets,
et génère une représentation 3D (squelette/points) pour l'UI Gaia-Opal.

Trust=0 : capture locale uniquement (USB caméra ou Frigate Mesh).
Fonctionne en mode dégradé si caméra absente (retourne frame vide).
"""
from __future__ import annotations

import os
import json
import datetime as dt
from typing import Any, Dict, List, Optional, Tuple

try:
    import gaia_common as gc
except Exception:
    gc = None


def _camera_source() -> str:
    """Source caméra : Frigate RTSP (Mesh) ou webcam locale USB."""
    try:
        if gc is not None:
            return gc.cfg("camera_source", "frigate") or "frigate"
    except Exception:
        pass
    return "frigate"


def capture_frame() -> Dict[str, Any]:
    """Capture une frame (Frigate RTSP :8554/usb ou webcam 0).

    Trust=0 : source locale. Mode test → frame simulée.
    """
    source = _camera_source()
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {"ok": True, "source": source, "frame_id": 1,
                "width": 640, "height": 480, "sim": True}
    try:
        import cv2  # type: ignore
        cap = cv2.VideoCapture(0 if source == "webcam" else "rtsp://127.0.0.1:8554/usb")
        ret, frame = cap.read()
        cap.release()
        if ret:
            h, w = frame.shape[:2]
            return {"ok": True, "source": source, "frame_id": 1,
                    "width": w, "height": h, "sim": False}
        return {"ok": False, "error": "capture échouée", "source": source}
    except Exception as e:
        return {"ok": False, "error": str(e), "source": source}


def detect_objects(frame_id: int = 1) -> Dict[str, Any]:
    """Détecte objets/visages dans la frame (simulé ou réel via vision_engine)."""
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {"ok": True, "frame_id": frame_id, "objects": [
            {"label": "person", "confidence": 0.95, "bbox": [10, 10, 100, 100]},
            {"label": "chair", "confidence": 0.80, "bbox": [200, 200, 300, 300]},
        ]}
    try:
        from modules import vision_engine
        return vision_engine.detect(frame_id)
    except Exception as e:
        return {"ok": False, "error": str(e)}


def generate_3d_points(objects: List[Dict[str, Any]]) -> List[Dict[str, float]]:
    """Convertit les bbox 2D en points 3D (projection simplifiée)."""
    points = []
    for obj in objects:
        bbox = obj.get("bbox", [0, 0, 0, 0])
        x1, y1, x2, y2 = bbox
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        depth = 1.0 - obj.get("confidence", 0.5)  # confiance ≈ proximité
        points.append({"x": float(cx), "y": float(cy), "z": float(depth),
                       "label": obj.get("label", "unknown")})
    return points


def render_scene() -> Dict[str, Any]:
    """Rend la scène 3D complète (capture + détection + points 3D)."""
    cap = capture_frame()
    if not cap["ok"]:
        return {"ok": False, "error": cap.get("error", "capture failed")}
    det = detect_objects(cap["frame_id"])
    objects = det.get("objects", []) if det["ok"] else []
    points = generate_3d_points(objects)
    scene = {
        "ok": True,
        "frame": cap,
        "objects": objects,
        "points_3d": points,
        "at": dt.datetime.now().isoformat(),
    }
    _audit("vision_3d_render", {"objects": len(objects), "points": len(points)})
    return scene


def status() -> Dict[str, Any]:
    return {"ok": True, "module": "vision_3d.py",
            "camera_source": _camera_source(),
            "net": "Mesh local / USB (Trust=0)"}


def _audit(action: str, result: Any) -> None:
    try:
        if gc and hasattr(gc, "log_event"):
            gc.log_event("vision_3d", f"{action}: {str(result)[:160]}")
    except Exception:
        pass


if __name__ == "__main__":
    print(json.dumps(status(), indent=2, ensure_ascii=False))
    print(json.dumps(render_scene(), indent=2, ensure_ascii=False))
