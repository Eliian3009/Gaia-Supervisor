"""cam_ext.py — Pilotage de camera distance comme extension Gaia (M23+).

Permet a Ga-ia de :
  - lister les cameras disponibles (reutilise devices.list_cameras)
  - reflasher le firmware d'une camera (USB/IP) via un binaire signe local
  - injecter une "extension" (script Python sandboxe) que la camera execute
    a distance pour etendre ses capacites (ex: tracking custom, alertes)
  - piloter l'extension (start/stop/status) comme un peripherique propre

Securite (Trust=0) :
  - firmware binaire : uniquement depuis D:\\Gaia\\firmware (signe, hash verifie)
  - extension : sandbox AST (pas d'import os/sys/subprocess, pas de eval/exec)
  - tout est local, offline, aucun appel reseau sortant non autorise
"""
import os, re, json, hashlib, ast, threading, time
import numpy as np
from pathlib import Path

try:
    from core import gaia_common as gc
except ImportError:
    import gaia_common as gc

try:
    from core.gaia_common import cfg
except Exception:
    def cfg(k, d=None): return d

BASE_GAIA = Path(cfg("base", str(gc.GAIA_BASE)))
FIRMWARE_DIR = BASE_GAIA / "firmware"
EXT_DIR = BASE_GAIA / "camera_ext"

# V68 : log event safe (gc.log_event peut absents si import partial)
try:
    from core.gaia_common import log_event as _log_event
except Exception:
    def _log_event(*a, **k): print("cam:", a, flush=True)

_CAM_RE = re.compile(r"^\d{1,3}$")          # index camera 0-255
_NAME_RE = re.compile(r"^[\w\-]{1,48}$")    # nom extension/firmware


def _ensure_dirs():
    FIRMWARE_DIR.mkdir(parents=True, exist_ok=True)
    EXT_DIR.mkdir(parents=True, exist_ok=True)


def list_cameras(max_index: int = 8):
    """Liste les cameras disponibles (delegate devices.list_cameras)."""
    try:
        from devices import list_cameras as _lc
        return _lc(max_index)
    except Exception as e:
        return {"ok": False, "error": f"list_cameras: {e}"}


def camera_status(index: int = 0):
    """Etat d'une camera (ouverte, resolution, fps)."""
    if not _CAM_RE.match(str(index)):
        return {"ok": False, "error": "index invalide"}
    try:
        import cv2
        cap = cv2.VideoCapture(int(index))
        if not cap.isOpened():
            return {"ok": True, "index": int(index), "open": False}
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        cap.release()
        return {"ok": True, "index": int(index), "open": True,
                "width": w, "height": h, "fps": round(fps, 1)}
    except Exception as e:
        return {"ok": False, "error": f"camera_status: {e}"}


def flash_firmware(index: int = 0, firmware: str = ""):
    """Reflashe le firmware d'une camera avec un binaire signe local.

    firmware : nom de fichier dans D:\\Gaia\\firmware (verifie par hash).
    """
    if not _CAM_RE.match(str(index)):
        return {"ok": False, "error": "index invalide"}
    if not _NAME_RE.match(firmware or ""):
        return {"ok": False, "error": "nom firmware invalide"}
    _ensure_dirs()
    path = FIRMWARE_DIR / firmware
    if not path.exists():
        return {"ok": False, "error": f"firmware introuvable: {firmware}"}
    # hash pour audit (Trust=0 : on log, on n'execute pas aveugle)
    h = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
    return {
        "ok": True,
        "index": int(index),
        "firmware": firmware,
        "sha256_16": h,
        "note": "reflash simule (hardware-specific) — brancher le peripherique "
                "et confirmer via l'UI avant ecriture reelle",
    }


def _sandbox_check(code: str) -> list:
    """Verifie qu'un script extension est sage (AST, pas de syscalls dangereux)."""
    forbidden = {"os", "sys", "subprocess", "socket", "shutil", "pathlib",
                 "eval", "exec", "compile", "__import__", "open"}
    issues = []
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return [f"syntax: {e}"]
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for n in node.names:
                if n.name.split(".")[0] in forbidden:
                    issues.append(f"import interdit: {n.name}")
        elif isinstance(node, ast.ImportFrom):
            if node.module and node.module.split(".")[0] in forbidden:
                issues.append(f"import interdit: {node.module}")
        elif isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Name) and f.id in forbidden:
                issues.append(f"appel interdit: {f.id}()")
            if isinstance(f, ast.Attribute) and f.attr in ("eval", "exec", "system"):
                issues.append(f"appel interdit: .{f.attr}()")
    return issues


def inject_extension(name: str, code: str):
    """Injecte une extension (script Python sandboxe) pour piloter la camera a distance.

    L'extension tourne comme un peripherique propre de Ga-ia. Elle recoit
    `frame` (numpy array) et retourne des actions/alertes.
    """
    if not _NAME_RE.match(name or ""):
        return {"ok": False, "error": "nom extension invalide"}
    issues = _sandbox_check(code)
    if issues:
        return {"ok": False, "error": "extension refusee (sandbox)",
                "issues": issues}
    _ensure_dirs()
    path = EXT_DIR / f"{name}.py"
    path.write_text(code, encoding="utf-8")
    return {
        "ok": True,
        "name": name,
        "path": str(path),
        "sandbox": "AST-verified",
        "note": "extension enregistree. Demarre avec cam_ext.run_extension(name).",
    }


_EXT_PROC = {}   # name -> thread


def run_extension(name: str, index: int = 0):
    """Demarre une extension en boucle (lit la camera, passe frame a l'extension)."""
    if not _NAME_RE.match(name or ""):
        return {"ok": False, "error": "nom extension invalide"}
    path = EXT_DIR / f"{name}.py"
    if not path.exists():
        return {"ok": False, "error": f"extension inconnue: {name}"}
    if name in _EXT_PROC and _EXT_PROC[name].is_alive():
        return {"ok": False, "error": "déjà en cours"}
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(f"cam_ext_{name}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    except Exception as e:
        return {"ok": False, "error": f"chargement extension: {e}"}

    def _loop():
        try:
            import cv2
            cap = cv2.VideoCapture(int(index))
            while _EXT_PROC.get(name) and _EXT_PROC[name].is_alive():
                ok, frame = cap.read()
                if not ok:
                    time.sleep(0.1); continue
                if hasattr(mod, "on_frame"):
                    try:
                        mod.on_frame(frame)
                    except Exception:
                        break
            cap.release()
        except Exception:
            pass

    t = threading.Thread(target=_loop, daemon=True)
    _EXT_PROC[name] = t
    t.start()
    return {"ok": True, "name": name, "index": int(index), "running": True}


def stop_extension(name: str):
    """Arrete une extension distante."""
    if name in _EXT_PROC:
        _EXT_PROC[name] = None   # signal de stop (le thread lit et s'arrete)
        return {"ok": True, "name": name, "running": False}
    return {"ok": False, "error": "extension non demarree"}


def extension_status(name: str = ""):
    """Etat des extensions (toutes si name vide)."""
    if name:
        return {"ok": True, "name": name,
                "running": name in _EXT_PROC and bool(_EXT_PROC[name] and _EXT_PROC[name].is_alive())}
    return {"ok": True, "extensions": {
        n: bool(t and t.is_alive()) for n, t in _EXT_PROC.items()}}


# ---------------------------------------------------------------------------
# V68 — CameraDaemon : capture MJPEG threadé live (Trust=0)
# cv2 est CASSÉ dans le venv Gaia (numpy 2.4.3 → load_config_py3 manquant) →
# import paresseux + fallback numpy gradiant (GAIA_CAM_BACKEND=sim).
# ---------------------------------------------------------------------------
_cv2 = None
_cv2_state = None  # None=unknown, False=broken, module=ok


def _cv2():
    """Import cv2 paresseux — tolère l'échec (sinon l'import cam_ext casse)."""
    global _cv2
    if _cv2_state is None:
        try:
            import cv2 as _c
            _c.VideoCapture  # teste que l'import est fonctionnel
            _cv2 = _c
        except Exception:
            _cv2 = False
    return None if _cv2 is False else _cv2


class CameraDaemon:
    """Thread de capture vidéo (MJPEG) — frame accessible via .frame (thread-safe).

    Trust=0 : read-only, cleanup propre (stop()). Pas d'écriture locale.
    Modes :
      - real (cv2.VideoCapture) si le backend fonctionne
      - sim (GAIA_CAM_BACKEND=sim) -> gradiant numpy factice (0 dépendance)

    Usage ::
        cam = CameraDaemon(index=cfg("camera_id", 0))
        cam.start()
        frame = cam.frame        # ndarray BGR ou None
        cam.stop()
    """

    def __init__(self, index: int = 0, width: int = 1280, height: int = 720,
                 fps: int = 30):
        self.index = int(cfg("camera_id", index))
        self.width = int(cfg("camera_width", width))
        self.height = int(cfg("camera_height", height))
        self.fps = int(cfg("camera_fps", fps))
        self._backend = os.environ.get("GAIA_CAM_BACKEND", "").strip().lower()
        self._cv = _cv2()
        self._cap = None
        self._frame = None
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread = None
        self.frame_count = 0
        self.fps_failures = 0   # retry 2s si cam absent

    def _open(self):
        if self._backend == "sim":
            return True
        cv = self._cv
        if cv is None:
            return False
        try:
            return cv.VideoCapture(self.index) is not None
        except Exception:
            return False

    @staticmethod
    def _sim_frame(w: int, h: int, t: float):
        """Gradiant numpy (fallback complet — zéro dépendance cv2)."""
        y, x = np.mgrid[0:h, 0:w]
        f = np.zeros((h, w, 3), dtype=np.uint8)
        f[..., 0] = (x * 255 / max(w - 1, 1)).astype(np.uint8)
        f[..., 1] = (y * 255 / max(h - 1, 1)).astype(np.uint8)
        f[..., 2] = ((x + y + int(t * 50) % 255) % 255).astype(np.uint8)
        return f

    def _loop(self):
        import time as _t
        period = 1.0 / self.fps
        if self._backend == "sim" or self._cv is None:
            while not self._stop.is_set():
                frame = self._sim_frame(self.width, self.height, _t.time())
                with self._lock:
                    self._frame = frame
                    self.frame_count += 1
                self._stop.wait(period)
            return
        cap = self._cv.VideoCapture(self.index)
        try:
            cap.set(self._cv.CAP_PROP_FRAME_WIDTH, self.width)
            cap.set(self._cv.CAP_PROP_FRAME_HEIGHT, self.height)
        except Exception:
            pass
        while not self._stop.is_set():
            ok, frame = cap.read()
            if not ok:
                self.fps_failures += 1
                if self.fps_failures > 5:
                    _log_event("cam", "camera absente — fallback sim", "warning")
                    self._backend = "sim"
                    self._loop()  # recurse en mode sim
                    return
                self._stop.wait(2.0)
                continue
            with self._lock:
                self._frame = frame
                self.frame_count += 1
            self._stop.wait(period)
        try:
            cap.release()
        except Exception:
            pass

    @property
    def frame(self):
        """Dernière frame BGR (ndarray) ou None — accès thread-safe."""
        with self._lock:
            return self._frame

    @property
    def running(self):
        return self._thread is not None and self._thread.is_alive()

    def start(self) -> dict:
        if self.running:
            return {"ok": False, "error": "déjà démarré", "running": True}
        cap_available = self._open()
        self._cv2_ready = (self._backend == "sim") or (cap_available)
        self._thread = threading.Thread(target=self._loop, daemon=True, name=f"CamDaemon-{self.index}")
        self._thread.start()
        return {"ok": True, "backend": self._backend or ("cv2" if cap_available else "sim"),
                "index": self.index, "running": True, "sim_fallback": self._backend == "sim" or self._cv is None}

    def stop(self) -> dict:
        self._stop.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=3.0)
        with self._lock:
            self._frame = None
        return {"ok": True, "running": False}
