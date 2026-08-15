"""
face_engine.py - Moteur de reconnaissance faciale LOCAL (OpenCV DNN / faceNet)
Milestone 2 - Option A2 (embeddings 128-d, clustering par individu)

100% offline. Aucun appel externe. Les poids sont dans gc.cfg("base", str(gc.GAIA_BASE)")\\
Les visages connus/inconnus sont stockes dans gc.cfg("base", str(gc.GAIA_BASE)")\\

Logique :
  - detection   : Haar Cascade (frontalface, inclus dans opencv-contrib, 0 telechargement)
  - embedding   : openface_nn4.small2.v1.t7 (faceNet, DNN) -> vecteur 128-d
  - identification : similarite cosinus vs known -> match ou inconnu_N
  - clustering   : chaque inconnu devient un nouvel individu (inconnu_1, 2, ...)

On ne casse rien d'autre (supervisor.py continue de tourner cote MJPEG).
"""
import os
import json
import time
import numpy as np
import gaia_common as gc  # NORME: chemins via cfg (base_faces/base_models)

# --- chemins (dérivés de GAIA_BASE via gaia_common — irréprochable) ---
BASE_MODELS = gc.cfg("base_models", str(gc.GAIA_BASE) + "/models")
BASE_FACES = gc.cfg("base_faces", str(gc.GAIA_BASE) + "/faces")
KNOWN_DIR = os.path.join(BASE_FACES, "known")
UNKNOWN_DIR = os.path.join(BASE_FACES, "unknown")
REGISTRY = os.path.join(BASE_FACES, "registry.json")

# cv2 import LAZY (sinon crash si opencv-contrib cassé par numpy 2.x / antivirus)
_cv2_module = None  # None=unknown, False=broken, module=ok


def _cv2():
    """Import cv2 paresseux — tolerate un échec (sinon l'import face_engine casse)."""
    if _cv2_module is None:
        try:
            import cv2 as _c
            _c.CascadeClassifier  # teste que l'import est fonctionnel
            globals()["_cv2_module"] = _c
        except Exception:
            globals()["_cv2_module"] = False
    return _cv2_module if _cv2_module is not False else None

# poids (résolu au boot si cv2 dispo)
EMB_T7 = os.path.join(BASE_MODELS, "openface_nn4.small2.v1.t7")
HAAR = None
_haarcascade = None
if _cv2() is not None:
    try:
        _haarcascade = _cv2().data.haarcascades  # type: ignore
    except Exception:
        _haarcascade = None
if _haarcascade and os.path.exists(os.path.join(_haarcascade, "haarcascade_frontalface_default.xml")):
    HAAR = os.path.join(_haarcascade, "haarcascade_frontalface_default.xml")

# seuils (robustes : on est tolerant, pas de faux positifs hatives)
COS_MATCH = 0.55   # > 0.55 = meme personne (faceNet cosinus: 1=identique)
MIN_FACE = 80      # taille minimale du visage en pixels (filtre le bruit)


def _to_gray(frame) -> "np.ndarray":
    """Convertit BGR→gray via numpy (fallback si cv2 cassé). Luminance standard."""
    f = np.asarray(frame)
    if f.ndim == 2:
        return f.astype(np.float32) / 255.0
    if f.shape[2] >= 3:
        b, g, r = f[:, :, 0], f[:, :, 1], f[:, :, 2]
        gray = 0.114 * b + 0.587 * g + 0.299 * r
    else:
        gray = f[:, :, 0]
    return (gray / 255.0).astype(np.float32)


def _numpy_resize(frame, nw: int, nh: int) -> "np.ndarray":
    """Redimensionne une image (HWC) via numpy nearest — fallback cv2.Resize."""
    f = np.asarray(frame)
    h, w = f.shape[:2]
    ys = (np.arange(nh) * h / max(nh, 1)).astype(int).clip(0, h - 1)
    xs = (np.arange(nw) * w / max(nw, 1)).astype(int).clip(0, w - 1)
    return f[ys][:, xs]


class FaceEngine:
    def __init__(self):
        self._cv2 = _cv2()
        # V61 : tolerant au cv2 cassé — detection Haar désactivée mais l'import tient
        self.det_cascade = None
        if self._cv2 is not None and HAAR and os.path.exists(HAAR):
            self.det_cascade = self._cv2.CascadeClassifier(HAAR)
        # V61: lazy load du modèle d'embedding (sinon crash si absent)
        self.emb_net = None
        self._emb_loaded = False
        self.known = {}          # nom -> embedding (np.array 128)
        self._next_unknown = 1
        self._load_registry()

    def _ensure_emb_net(self):
        """Charge le modèle faceNet uniquement si detecté — tolérant au manquant."""
        if self._emb_loaded:
            return self.emb_net is not None
        self._emb_loaded = True
        if not os.path.exists(EMB_T7):
            gc.log_event("face", "openface t7 manquant — embedding désactivé (detection OK)", "warning")
            return False
        try:
            cv = _cv2()
            if cv is None:
                return False
            self.emb_net = cv.dnn.readNetFromTorch(EMB_T7)
            self.emb_net.setPreferableBackend(cv.dnn.DNN_BACKEND_DEFAULT)
            return True
        except Exception as e:
            gc.log_event("face", f"erreur chargement embeddings: {e}", "error")
            return False

    # ---- registre persistant ----
    def _load_registry(self):
        if os.path.exists(REGISTRY):
            try:
                with open(REGISTRY, "r", encoding="utf-8") as f:
                    data = json.load(f)
                for name, info in data.get("individuals", {}).items():
                    emb = info.get("embedding")
                    if emb:
                        self.known[name] = np.array(emb, dtype=np.float32)
                self._next_unknown = data.get("next_unknown", len(self.known) + 1)
            except Exception:
                pass
        # scan du dossier known/ pour les references image (si pas dans registry)
        self._scan_known_dir()

    def _save_registry(self):
        data = {
            "next_unknown": self._next_unknown,
            "individuals": {
                name: {"embedding": emb.tolist(), "source": "face_engine"}
                for name, emb in self.known.items()
            },
        }
        os.makedirs(BASE_FACES, exist_ok=True)
        with open(REGISTRY, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def _scan_known_dir(self):
        """Ajoute les visages de known/<nom>/ref*.jpg comme references."""
        if not os.path.isdir(KNOWN_DIR):
            return
        for nom in os.listdir(KNOWN_DIR):
            d = os.path.join(KNOWN_DIR, nom)
            if not os.path.isdir(d):
                continue
            if nom in self.known:
                continue
            embs = []
            for fn in os.listdir(d):
                if fn.lower().endswith((".jpg", ".jpeg", ".png")):
                    img = cv2.imread(os.path.join(d, fn))
                    if img is not None:
                        e = self._embedding(img)
                        if e is not None:
                            embs.append(e)
            if embs:
                self.known[nom] = np.mean(embs, axis=0)

    # ---- detection + embedding ----
    def _embedding(self, face_img):
        """Extrait l'embedding 128-d d'un crop visage (BGR). Lazy : charge le modèle si absent."""
        if not self._ensure_emb_net() or self.emb_net is None:
            return None
        try:
            blob = cv2.dnn.blobFromImage(face_img, 1.0 / 255, (96, 96),
                                         (0, 0, 0), swapRB=True, crop=False)
            self.emb_net.setInput(blob)
            vec = self.emb_net.forward()
            return vec.flatten().astype(np.float32)
        except Exception:
            return None

    def detect_faces(self, frame, *, with_embedding: bool = False) -> dict:
        """Détecte les visages — sortie structurée (V61).

        Retourne ``{ok, boxes:[{x,y,w,h,conf}], face_count, embedding_ok}``.
        - ``boxes`` : toujours présent (Haar Cascade, 0 téléchargement).
        - embedding : calculé seulement si ``with_embedding=True`` ET modèle chargé.
        - ``embedding_ok`` : bool indique si le modèle faceNet est disponible.
        """
        try:
            h, w = frame.shape[:2]
        except Exception:
            return {"ok": False, "error": "frame invalide", "boxes": [], "face_count": 0,
                    "embedding_ok": False}
        emb_ok = self._ensure_emb_net()
        scale = 640.0 / w if w > 640 else 1.0
        cv = _cv2()
        # redimensionne + grise : cv2 si dispo, sinon numpy pur (grayscale via luminance)
        if cv is not None and scale != 1.0:
            small = cv.resize(frame, (int(w * scale), int(h * scale)))
        elif scale != 1.0:
            small = _numpy_resize(frame, int(w * scale), int(h * scale))
        else:
            small = frame
        if cv is not None:
            gray = cv.cvtColor(small, cv.COLOR_BGR2GRAY)
        else:
            gray = _to_gray(small)
        # détection Haar (0 visage si cascade indisponible — API tient)
        if getattr(self, "det_cascade", None) is not None:
            rects = self.det_cascade.detectMultiScale(
                gray, scaleFactor=1.05, minNeighbors=3, minSize=(60, 60))
        else:
            rects = []
        boxes = []
        for (x, y, bw, bh) in rects:
            X, Y, BW, BH = int(x / scale), int(y / scale), int(bw / scale), int(bh / scale)
            emb = None
            conf = 1.0
            if with_embedding and emb_ok:
                crop = frame[Y:Y + BH, X:X + BW]
                if crop.size:
                    emb = self._embedding(crop)
            b = {"x": X, "y": Y, "w": BW, "h": BH, "conf": conf}
            if emb is not None:
                b["embedding"] = emb
            boxes.append(b)
        return {"ok": True, "boxes": boxes, "face_count": len(boxes),
                "embedding_ok": emb_ok}

    # ---- detection robuste (multi-frames) ----
    def detect_faces_robust(self, frame_provider, n=6, min_presence=2, max_tries=30):
        """Lit des frames via frame_provider() (callable -> BGR ou None),
        accumule les visages et ne garde que ceux presents sur >= min_presence
        frames (elimine les faux positifs d'une frame isolee et les frames ratees).
        max_tries : nb max d'appels au provider (pour depasser les frames noires
        intermittentes de la webcam). Retourne liste de {bbox, embedding, conf}."""
        from collections import defaultdict
        hist = defaultdict(list)  # key=(x//30,y//30) -> list de (bbox,emb,conf)
        tries = 0
        valid = 0
        while valid < n and tries < max_tries:
            tries += 1
            frame = frame_provider()
            if frame is None:
                continue
            valid += 1
            faces = self.detect_faces(frame, with_embedding=True)
            for f in faces.get("boxes", []):
                (x, y, w, h) = (f["x"], f["y"], f["w"], f["h"])
                key = (x // 30, y // 30)
                hist[key].append(f)
        result = []
        for key, occ in hist.items():
            if len(occ) >= min_presence:
                # meilleur embedding = celui de la frame la plus confiante
                best = max(occ, key=lambda f: f["conf"])
                result.append(best)
        return result

    # ---- identification / clustering ----
    def identify(self, embedding):
        """Retourne (nom, score). nom='inconnu_N' si nouveau."""
        best_name, best_score = "inconnu", -1.0
        for name, emb in self.known.items():
            score = float(np.dot(embedding, emb) / (np.linalg.norm(embedding) * np.linalg.norm(emb) + 1e-8))
            if score > best_score:
                best_score, best_name = score, name
        if best_score >= COS_MATCH:
            return best_name, best_score
        # nouvel individu
        new_id = f"inconnu_{self._next_unknown}"
        self._next_unknown += 1
        self.known[new_id] = embedding
        self._save_registry()
        return new_id, best_score

    def register(self, name, embedding):
        """Enregistre un nom pour un embedding (utilise par le dialogue d'identification)."""
        self.known[name] = embedding
        self._save_registry()

    # ---- sauvegarde capture ----
        def save_unknown(self, frame, unknown_id):
            """Sauvegarde une capture d'un visage inconnu dans {BASE_FACES}/unknown/"""
            d = os.path.join(UNKNOWN_DIR, unknown_id)
            os.makedirs(d, exist_ok=True)
            ts = time.strftime("%Y%m%d_%H%M%S")
            path = os.path.join(d, f"{ts}.jpg")
            cv2.imwrite(path, frame)
            return path

        def save_known(self, frame, name):
            """Sauvegarde une capture de reference d'un visage CONNU dans
            {BASE_FACES}/known/<name>/ (utile pour archive/re-entrainement)."""
            d = os.path.join(KNOWN_DIR, name)
            os.makedirs(d, exist_ok=True)
            ts = time.strftime("%Y%m%d_%H%M%S")
            path = os.path.join(d, f"{ts}.jpg")
            cv2.imwrite(path, frame)
            return path


# instance globale (chargee une fois)
_ENGINE = None


def get_engine():
    global _ENGINE
    if _ENGINE is None:
        _ENGINE = FaceEngine()
    return _ENGINE


if __name__ == "__main__":
    eng = FaceEngine()
    gc.log_event("auto", f"[face_engine] charge: {len(eng.known)} individu(s) connu(s)", "info")
    gc.log_event("auto", f"[face_engine] prochain inconnu = inconnu_{eng._next_unknown}", "info")
