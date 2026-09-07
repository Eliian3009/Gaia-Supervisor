"""vision_engine.py — Module de vision locale pour Gaia-Opal V2.

Utilise Qwen2.5-VL-7B via l'API Ollama pour analyser des images.
Supporte : fichiers image, capture caméra USB, OCR.

TRUST=0 : tout est local, aucun appel cloud.
"""
from __future__ import annotations

import base64
import logging
from pathlib import Path
from typing import Optional

import requests

logger = logging.getLogger("vision_engine")

# Configuration
OLLAMA_HOST = "http://localhost:11434"
DEFAULT_MODEL = "hf.co/unsloth/Qwen2.5-VL-7B-Instruct-GGUF:Q4_K_M"
DEFAULT_TIMEOUT = 60  # secondes


def encode_image(image_path: str | Path) -> str:
    """Encoder une image en base64."""
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def describe_image(
    image_path: str | Path,
    prompt: str = "Décris cette image en français de façon détaillée.",
    model: str = DEFAULT_MODEL,
    timeout: int = DEFAULT_TIMEOUT,
) -> dict:
    """Décrire une image via Qwen2.5-VL-7B.
    
    Args:
        image_path: Chemin vers le fichier image
        prompt: Question/description demandée
        model: Modèle Ollama à utiliser
        timeout: Timeout en secondes
    
    Returns:
        {"ok": bool, "description": str, "error": str}
    """
    try:
        img_b64 = encode_image(image_path)
        
        resp = requests.post(
            f"{OLLAMA_HOST}/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "images": [img_b64],
                "stream": False,
            },
            timeout=timeout,
        )
        resp.raise_for_status()
        
        data = resp.json()
        return {
            "ok": True,
            "description": data.get("response", ""),
            "model": model,
        }
    except Exception as e:
        logger.error("Erreur vision: %s", e)
        return {"ok": False, "error": str(e)}


def capture_and_describe(
    camera_id: int = 0,
    prompt: str = "Décris ce que tu vois en français.",
    output_path: str = "/tmp/gaia_capture.jpg",
) -> dict:
    """Capturer une image via caméra USB et la décrire.
    
    Args:
        camera_id: ID de la caméra (0 = par défaut)
        prompt: Question/description demandée
        output_path: Chemin de sauvegarde temporaire
    
    Returns:
        {"ok": bool, "description": str, "error": str}
    """
    try:
        import cv2
        
        cap = cv2.VideoCapture(camera_id)
        if not cap.isOpened():
            return {"ok": False, "error": f"Caméra {camera_id} inaccessible"}
        
        ret, frame = cap.read()
        cap.release()
        
        if not ret:
            return {"ok": False, "error": "Échec capture image"}
        
        cv2.imwrite(output_path, frame)
        return describe_image(output_path, prompt)
    except ImportError:
        return {"ok": False, "error": "OpenCV non installé"}
    except Exception as e:
        logger.error("Erreur capture: %s", e)
        return {"ok": False, "error": str(e)}


def ocr_image(
    image_path: str | Path,
    model: str = DEFAULT_MODEL,
) -> dict:
    """Extraire le texte d'une image (OCR).
    
    Args:
        image_path: Chemin vers le fichier image
        model: Modèle Ollama à utiliser
    
    Returns:
        {"ok": bool, "text": str, "error": str}
    """
    return describe_image(
        image_path,
        prompt="Extrait tout le texte de cette image. Réponds uniquement avec le texte trouvé.",
        model=model,
    )


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python vision_engine.py <image_path> [prompt]")
        sys.exit(1)
    
    image = sys.argv[1]
    prompt = sys.argv[2] if len(sys.argv) > 2 else "Décris cette image en français."
    
    print(f"Analyse de {image}...")
    result = describe_image(image, prompt)
    
    if result["ok"]:
        print(f"\nDescription:\n{result['description']}")
    else:
        print(f"Erreur: {result['error']}")
