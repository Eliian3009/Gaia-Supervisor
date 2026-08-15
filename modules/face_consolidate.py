"""face_consolidate.py - Consolidation des nouveaux visages (Gaia).

Flow demande par l'utilisateur :
  "prendre une photo d'un nouveau visage, la comparer a la base, et si deja
   stocke mais non identifie -> archiver".

Reutilise FaceEngine (embeddings faceNet, COS_MATCH). Pour un visage capture :
  - score >= COS_MATCH          -> MATCH (deja identifie, nom connu)
  - SEUIL_ARCHIVE <= score < COS_MATCH -> PROCHE : visage deja represente dans
        la base mais sous le seuil d'identification -> on ARCHIVE la capture
        (cropped + metadonnees: candidat probable, score) dans
        gc.cfg("base", str(gc.GAIA_BASE)")\\ au lieu de polluer le registry d'inconnu_N
  - score < SEUIL_ARCHIVE        -> NOUVEAU : cree inconnu_N (comportement standard)

100% offline. Aucun appel externe.
"""
import os
import time
import json

from face_engine import get_engine, COS_MATCH
import gaia_common as gc  # NORME: tout chemin passe par gc.cfg (aucun en dur)

BASE_FACES = gc.cfg("base_faces", str(gc.GAIA_BASE) + "/faces")
ARCHIVE_DIR = os.path.join(BASE_FACES, "archive")
SEUIL_ARCHIVE = 0.40   # sous COS_MATCH: "deja stocke mais non identifie"


def _crop(frame, bbox):
    x, y, w, h = bbox
    return frame[y:y + h, x:x + w]


def consolidate_from_frame(frame):
    """Analyse une frame BGR. Retourne le dict resultat de consolidation.
    Cote effet de bord : archive les captures 'proches' (deja stocke/non id)."""
    eng = get_engine()
    faces = eng.detect_faces(frame)
    if not faces:
        return {"faces": 0, "results": []}
    results = []
    for f in faces:
        emb = f["embedding"]
        bbox = f["bbox"]
        # cherche le meilleur candidat dans la base
        best_name, best_score = "inconnu", -1.0
        for name, e in eng.known.items():
            import numpy as np
            score = float(np.dot(emb, e) / (np.linalg.norm(emb) * np.linalg.norm(e) + 1e-8))
            if score > best_score:
                best_score, best_name = score, name
        if best_score >= COS_MATCH:
            state = "match"
            action = "identifie"
        elif best_score >= SEUIL_ARCHIVE:
            state = "proche"
            action = "archive"
        else:
            state = "nouveau"
            action = "inconnu_n"
        entry = {"bbox": list(bbox), "score": round(best_score, 4),
                 "candidat": best_name if best_score > -1 else None,
                 "etat": state, "action": action}
        # effet de bord : archiver si deja stocke mais non identifie
        if state == "proche":
            entry["archive"] = _archive_proche(frame, bbox, best_name, best_score)
        results.append(entry)
    return {"faces": len(results), "results": results}


def _archive_proche(frame, bbox, candidat, score):
    """Sauvegarde la capture crop + metadonnees dans faces/archive/.
    Retourne le chemin cree."""
    os.makedirs(ARCHIVE_DIR, exist_ok=True)
    crop = _crop(frame, bbox)
    ts = time.strftime("%Y%m%d_%H%M%S")
    base = f"proche_{ts}"
    img_path = os.path.join(ARCHIVE_DIR, base + ".jpg")
    try:
        import cv2
        cv2.imwrite(img_path, crop)
    except Exception:
        img_path = None
    meta = {
        "ts": ts,
        "candidat_probable": candidat,
        "score": round(score, 4),
        "raison": "visage deja represente dans la base mais sous le seuil d'identification",
        "image": img_path,
    }
    meta_path = os.path.join(ARCHIVE_DIR, base + ".json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    return img_path


def list_archive():
    """Liste les captures archivees (proches)."""
    if not os.path.isdir(ARCHIVE_DIR):
        return []
    out = []
    for fn in sorted(os.listdir(ARCHIVE_DIR)):
        if fn.endswith(".json"):
            try:
                with open(os.path.join(ARCHIVE_DIR, fn), encoding="utf-8") as f:
                    out.append(json.load(f))
            except Exception:
                pass
    return out
