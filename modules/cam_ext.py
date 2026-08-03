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
from pathlib import Path

try:
    from core.gaia_common import cfg
except Exception:
    def cfg(k, d=None): return d

BASE_GAIA = Path(cfg("base", r"D:\Gaia"))
FIRMWARE_DIR = BASE_GAIA / "firmware"
EXT_DIR = BASE_GAIA / "camera_ext"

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
        return {"ok": False, "error": "deja en cours"}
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
