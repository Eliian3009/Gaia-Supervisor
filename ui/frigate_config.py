"""Configuration partagée Frigate V1450/V1600 — une seule source d'URL."""
from __future__ import annotations

import os


def frigate_base_url() -> str:
    """URL API Frigate (Trust=0, local). GAIA_FRIGATE_URL prioritaire sur legacy FRIDGE."""
    return (
        os.environ.get("GAIA_FRIGATE_URL", "").strip()
        or os.environ.get("GAIA_FRIDGE_URL", "").strip()
        or "http://127.0.0.1:5000"
    ).rstrip("/")


def frigate_camera() -> str:
    return (
        os.environ.get("GAIA_FRIGATE_CAM", "").strip()
        or os.environ.get("GAIA_FRIDGE_CAM", "").strip()
        or os.environ.get("GAIA_CAMERA", "").strip()
        or "usb"
    )


def event_box(ev: dict) -> tuple[float, float, float, float]:
    """Extrait une bbox normalisée (0..1) depuis un event Frigate."""
    box = ev.get("box")
    if isinstance(box, dict):
        return (
            float(box.get("x", 0) or 0),
            float(box.get("y", 0) or 0),
            float(box.get("w", 0.1) or 0.1),
            float(box.get("h", 0.1) or 0.1),
        )
    region = ev.get("region")
    if isinstance(region, (list, tuple)) and len(region) >= 4:
        # region = x1,y1,x2,y2 pixels — fallback sans frame size
        return (0.1, 0.1, 0.2, 0.2)
    return (0.1, 0.1, 0.15, 0.15)
