"""Router pour la reconnaissance faciale - endpoints /api/faces* et /api/register"""
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
import bootstrap
import gaia_common as gc

router = APIRouter(prefix="/api", tags=["faces"])


def _get_supervisor():
    """Import lazy du module supervisor (évite cycle + NoneType)."""
    import supervisor as sup
    return sup


def _get_state():
    return _get_supervisor().STATE


def _get_face_engine():
    sup = _get_supervisor()
    return getattr(sup, "fe", None), bool(getattr(sup, "FACE_ENGINE_OK", False))


def _get_devices():
    import devices
    return devices


# ---------------------------------------------------------------------------
# GET /api/faces - etat courant des visages detectes
# ---------------------------------------------------------------------------
@router.get("/faces")
def api_faces():
    try:
        STATE = _get_state()
        _, ok = _get_face_engine()
        with STATE["lock"]:
            faces = STATE.get("last_faces") or []
            motion = STATE.get("motion")
        return JSONResponse({"faces": faces, "motion": motion, "face_engine_ok": ok})
    except Exception as e:
        return JSONResponse({
            "faces": [],
            "motion": False,
            "face_engine_ok": False,
            "error": str(e)[:160],
        })


# ---------------------------------------------------------------------------
# POST /api/register - enregistre le visage courant sous un nom (defaut Eliian)
# ---------------------------------------------------------------------------
@router.post("/register")
def api_register(payload: dict = None):
    STATE = _get_state()
    fe, ok = _get_face_engine()
    if not ok or fe is None:
        return JSONResponse({"error": "face_engine indisponible"})
    name = (payload or {}).get("name") or "Eliian"
    name = str(name).strip()[:40]
    with STATE["lock"]:
        jpg = STATE["latest_jpg"]
        running = STATE["running"]
    if not running or jpg is None:
        return JSONResponse({"error": "camera inactive"})
    try:
        import cv2
        import numpy as np
        eng = fe.get_engine()
        faces = eng.detect_faces_robust(lambda: _frame_for_reco(), n=5, min_presence=2)
        if not faces:
            return JSONResponse({"error": "aucun visage detecte (sois devant la camera, luminosite OK)"})
        best = max(faces, key=lambda f: f["conf"])
        eng.register(name, best["embedding"])
        frame = cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR)
        eng.save_known(frame, name)
        return JSONResponse({"registered": name, "score": round(best["conf"], 2)})
    except Exception as e:
        return JSONResponse({"error": str(e)})


# ---------------------------------------------------------------------------
# POST /api/faces/register_name - alias compatible UI
# ---------------------------------------------------------------------------
@router.post("/faces/register_name")
def api_faces_register_name(payload: dict):
    return api_register(payload)


# ---------------------------------------------------------------------------
# POST /api/faces/consolidate - consolidation visages (capture -> compare base)
# ---------------------------------------------------------------------------
@router.post("/faces/consolidate")
def api_faces_consolidate():
    sup = _get_supervisor()
    if not getattr(sup, "FACE_CONS_OK", False) or getattr(sup, "fc", None) is None:
        return JSONResponse({"error": "face_consolidate indisponible"})
    try:
        res = sup.fc.consolidate_new_faces()
        return JSONResponse(res)
    except Exception as e:
        return JSONResponse({"error": str(e)})


# ---------------------------------------------------------------------------
# GET /api/faces/archive - liste l'archive des visages consolidés
# ---------------------------------------------------------------------------
@router.get("/faces/archive")
def api_faces_archive():
    sup = _get_supervisor()
    if not getattr(sup, "FACE_CONS_OK", False) or getattr(sup, "fc", None) is None:
        return JSONResponse({"error": "face_consolidate indisponible"})
    try:
        archive = sup.fc.list_archive()
        return JSONResponse({"archive": archive})
    except Exception as e:
        return JSONResponse({"error": str(e)})


# Helper interne : recupere frame pour reco (copie du code supervisor)
def _frame_for_reco():
    import cv2
    import numpy as np
    STATE = _get_state()
    with STATE["lock"]:
        jpg = STATE["latest_jpg"]
    if jpg is None:
        return None
    return cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR)
