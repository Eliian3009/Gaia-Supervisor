"""face_uniface.py - Reconnaissance faciale UNIFACE (MIT, ONNX) pour Gaia-Opal.

Catégorie D (Multimodal & Sens). Offline / Trust=0.

Contrat de sortie unifié (tous les chemins sont relatifs à GAIA_BASE via gc.cfg) :
  detect(image_path)        -> {"ok", "boxes":[{"x","y","w","h","score"}], "face_count", "error", "source"}
  get_embedding(image_path) -> {"ok", "embedding":[float]|None, "error", "source"}
  verify(img1, img2, thr)   -> {"ok", "same_person":bool, "similarity":float, "error", "source"}
  quality(image_path)       -> {"ok", "score":float|None, "error", "source"}

Stratégie (réalité, pas de magie) :
  - UniFace est une lib ONNX lourde (pip install uniface[cpu]/[gpu]). Elle N'EST PAS
    présente dans le venv courant -> import lazy + fallback sur le moteur yunet existant
    (modules/face_engine.py) qui tourne déjà en local.
  - Sim mode : GAIA_VISION_BACKEND=sim -> résultat factice ok=True (aucun import lourd).
  - Trust=0 : lecture image en RAM (PIL), aucune écriture non sollicitée.

Cache des modèles UniFace (aligné sur la doc upstream yakhyo/uniface) :
  - UniFace télécharge ses ONNX automatiquement à la 1re utilisation, vérifiés SHA-256.
  - Cache par défaut upstream : ~/.uniface/models
  - Override upstream : env UNIFACE_CACHE_DIR  OU  uniface.model_store.set_cache_dir()
  - On redirige le cache vers l'arbre Gaia (gc.cfg) pour que les modèles soient
    sauvegardés avec le reste (pas de chemin en dur, pas de ~/.uniface éparpillé).

NORME Gaia : aucun chemin/port/IP en dur ; UTF-8 ; cv2 jamais importé au niveau module
(il est cassé par numpy 2.x dans site_ext) -> on charge l'image via PIL (Pillow).
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

# on pas d'import cv2/numpy/uniface au niveau module (cv2 cassé, numpy 2.x conflict)
# -> lazy imports inside functions.

# --- chemins dérivés de GAIA_BASE (NORME : gc.cfg, pas de littéral) ---
import gaia_common as gc  # noqa: E402  (bootstrap already ran)

BASE = str(gc.cfg("base", str(gc.GAIA_BASE)"))
MODELS_DIR = str(gc.cfg("base_models", os.path.join(BASE, "models")))
# Cache UniFace dédié (aligné upstream : set_cache_dir / UNIFACE_CACHE_DIR)
UNIFACE_MODELS_DIR = str(gc.cfg("uniface_models", os.path.join(MODELS_DIR, "uniface")))


def _sim_mode() -> bool:
    """Sim mode lu à CHAQUE appel (comme vision_engine.py), pas au import."""
    return os.environ.get("GAIA_VISION_BACKEND", "").strip().lower() == "sim"


# cache lazy
_uniface_mod = None          # None=unknown, False=absent, module=ok
_uniface_loaded = False
_uniface_cache_configured = False
_yunet_engine = None


def _configure_uniface_cache(uf) -> None:
    """Redirige le cache UniFace vers l'arbre Gaia (ou UNIFACE_CACHE_DIR si défini).

    Aligné sur la doc upstream :
      - env UNIFACE_CACHE_DIR (priorité, compliant upstream)
      - sinon uniface.model_store.set_cache_dir(<arbre Gaia>)
    Idempotent. Graceful : toute erreur est ignorée (on laisse le défaut upstream).
    """
    global _uniface_cache_configured
    if _uniface_cache_configured:
        return
    _uniface_cache_configured = True
    try:
        env_dir = os.environ.get("UNIFACE_CACHE_DIR")
        target = env_dir if env_dir else UNIFACE_MODELS_DIR
        from uniface.model_store import set_cache_dir  # type: ignore
        os.makedirs(target, exist_ok=True)
        set_cache_dir(target)
        gc.log_event("face", f"uniface cache -> {target}", "info")
    except Exception as e:
        gc.log_event("face", f"uniface cache config ignorée: {e}", "debug")


def _load_uniface():
    """Import paresseux d'UniFace. Retourne le module ou None."""
    global _uniface_mod, _uniface_loaded
    if _uniface_loaded:
        return _uniface_mod if _uniface_mod is not False else None
    _uniface_loaded = True
    try:
        import uniface  # type: ignore
        _uniface_mod = uniface
        _configure_uniface_cache(uniface)
    except Exception as e:
        gc.log_event("face", f"uniface indisponible (fallback yunet): {e}", "warning")
        _uniface_mod = False
    return _uniface_mod if _uniface_mod is not False else None


def _yunet():
    """Retourne l'instance FaceEngine yunet (fallback), ou None si import impossible."""
    global _yunet_engine
    if _yunet_engine is None:
        try:
            from modules.face_engine import get_engine
            _yunet_engine = get_engine()
        except Exception as e:
            gc.log_event("face", f"yunet fallback indisponible: {e}", "error")
            _yunet_engine = False
    return _yunet_engine if _yunet_engine is not False else None


def _pil_to_bgr(path: str):
    """Charge une image via PIL (cv2 cassé) -> numpy BGR (pour face_engine/uniface)."""
    from PIL import Image
    import numpy as np
    img = Image.open(path).convert("RGB")
    arr = np.asarray(img)
    # RGB -> BGR (face_engine & uniface attendent BGR)
    return arr[:, :, ::-1].copy()


def _analyze_uniface(uf, image_path: str):
    """Appelle la VRAIE API UniFace : FaceAnalyzer().analyze(img) -> (boxes, embedding).

    Retourne (boxes, embedding) où boxes = liste de dict {x,y,w,h,score} et
    embedding = list[float]|None. Mapping défensif du contrat Face.bbox
    (upstream : (x1,y1,x2,y2) ou (x,y,w,h)) et Face.embedding (np.ndarray).
    """
    from uniface import FaceAnalyzer  # type: ignore
    bgr = _pil_to_bgr(str(image_path))
    analyzer = FaceAnalyzer()  # zero-config : SCRFD(500M)+ArcFace(MobileNet) par défaut
    faces = analyzer.analyze(bgr)
    boxes = []
    embedding = None
    for f in (faces or []):
        bbox = getattr(f, "bbox", None)
        if bbox is None:
            continue
        if len(bbox) == 4:
            x1, y1, x2, y2 = [float(v) for v in bbox[:4]]
            if x2 < x1:  # format (x, y, w, h) détecté
                x, y, w, h = x1, y1, x2, y2
            else:        # format (x1, y1, x2, y2)
                x, y, w, h = x1, y1, x2 - x1, y2 - y1
        else:
            x = y = w = h = 0
        score = float(getattr(f, "confidence", 1.0) or 1.0)
        boxes.append({"x": int(x), "y": int(y), "w": int(w), "h": int(h), "score": score})
        emb = getattr(f, "embedding", None)
        if embedding is None and emb is not None:
            try:
                embedding = [float(v) for v in emb]
            except Exception:
                embedding = None
    return boxes, embedding


# ---------------------------------------------------------------------------
# API publique
# ---------------------------------------------------------------------------
def detect(image_path: str) -> dict:
    """Détecte les visages. UniFace si dispo, sinon fallback yunet."""
    if _sim_mode():
        return {"ok": True, "boxes": [{"x": 10, "y": 10, "w": 120, "h": 140, "score": 0.97}],
                "face_count": 1, "error": None, "source": "sim"}
    if not Path(str(image_path)).is_file():
        return {"ok": False, "boxes": [], "face_count": 0,
                "error": f"image introuvable: {image_path}", "source": None}
    # UniFace
    uf = _load_uniface()
    if uf is not None:
        try:
            boxes, _ = _analyze_uniface(uf, str(image_path))
            return {"ok": True, "boxes": boxes, "face_count": len(boxes),
                    "error": None, "source": "uniface"}
        except Exception as e:
            gc.log_event("face", f"uniface.detect échoué -> yunet: {e}", "warning")
    # Fallback yunet (frame BGR via PIL)
    eng = _yunet()
    if eng is not None:
        try:
            frame = _pil_to_bgr(str(image_path))
            out = eng.detect_faces(frame, with_embedding=False)
            boxes = [{"x": b["x"], "y": b["y"], "w": b["w"], "h": b["h"],
                      "score": float(b.get("conf", 1.0))} for b in out.get("boxes", [])]
            return {"ok": out.get("ok", True), "boxes": boxes,
                    "face_count": out.get("face_count", len(boxes)),
                    "error": out.get("error"), "source": "yunet"}
        except Exception as e:
            return {"ok": False, "boxes": [], "face_count": 0,
                    "error": f"yunet fallback: {e}", "source": "yunet"}
    return {"ok": False, "boxes": [], "face_count": 0,
            "error": "aucun moteur de visage disponible (uniface absent, yunet indisponible)",
            "source": None}


def get_embedding(image_path: str) -> dict:
    if _sim_mode():
        return {"ok": True, "embedding": [0.01] * 128, "error": None, "source": "sim"}
    if not Path(str(image_path)).is_file():
        return {"ok": False, "embedding": None,
                "error": f"image introuvable: {image_path}", "source": None}
    uf = _load_uniface()
    if uf is not None:
        try:
            _, emb = _analyze_uniface(uf, str(image_path))
            return {"ok": True, "embedding": emb,
                    "error": None, "source": "uniface"}
        except Exception as e:
            gc.log_event("face", f"uniface.embedding échoué -> yunet: {e}", "warning")
    eng = _yunet()
    if eng is not None:
        try:
            frame = _pil_to_bgr(str(image_path))
            out = eng.detect_faces(frame, with_embedding=True)
            # premier visage avec embedding
            for b in out.get("boxes", []):
                if "embedding" in b and b["embedding"] is not None:
                    return {"ok": True, "embedding": [float(x) for x in b["embedding"]],
                            "error": None, "source": "yunet"}
            return {"ok": out.get("embedding_ok", False),
                    "embedding": None,
                    "error": None if out.get("embedding_ok") else "embedding indisponible (modèle faceNet absent)",
                    "source": "yunet"}
        except Exception as e:
            return {"ok": False, "embedding": None, "error": f"yunet fallback: {e}",
                    "source": "yunet"}
    return {"ok": False, "embedding": None,
            "error": "aucun moteur de visage disponible", "source": None}


def verify(image_path1: str, image_path2: str, threshold: float = 0.5) -> dict:
    """Similarité 0..1 ; same_person si >= threshold."""
    e1 = get_embedding(image_path1)
    e2 = get_embedding(image_path2)
    if not (e1.get("ok") and e2.get("ok")) or not e1.get("embedding") or not e2.get("embedding"):
        return {"ok": False, "same_person": False, "similarity": 0.0,
                "error": f"embedding indisponible: {e1.get('error')} / {e2.get('error')}",
                "source": e1.get("source") or e2.get("source")}
    import math
    a = e1["embedding"]
    b = e2["embedding"]
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    sim = float(dot / (na * nb + 1e-8))
    return {"ok": True, "same_person": bool(sim >= threshold), "similarity": sim,
            "error": None, "source": f"{e1.get('source')}+{e2.get('source')}"}


def quality(image_path: str) -> dict:
    """Score de qualité (eDifFIQA si UniFace dispo, sinon None).

    Note : l'API UniFace n'expose pas un appel qualité autonome hors analyze()
    (eDifFIQA fait partie de l'analyze complet). On laisse donc ce champ au
    fallback sim/None pour rester honnête (pas d'appel inventé).
    """
    if _sim_mode():
        return {"ok": True, "score": 0.85, "error": None, "source": "sim"}
    if not Path(str(image_path)).is_file():
        return {"ok": False, "score": None, "error": f"image introuvable: {image_path}",
                "source": None}
    return {"ok": False, "score": None,
            "error": "qualité non disponible (analyse complète requise via detect/get_embedding)",
            "source": None}


# ---------------------------------------------------------------------------
# Test ad-hoc (jetable) : python -c "import modules.face_uniface as m; ..."
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    gc.log_event("auto", "[face_uniface] import OK ; uniface chargé=%s" %
                 (_load_uniface() is not None), "info")
