"""Router pour la reconnaissance faciale - endpoints /api/faces* et /api/register"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
import cv2
import numpy as np

router = APIRouter(prefix="/api", tags=["faces"])

# ---------------------------------------------------------------------------
# Modèles Pydantic pour validation
# ---------------------------------------------------------------------------
class RegisterPayload(BaseModel):
    name: str | None = Field(default=None, max_length=40, description="Nom à associer au visage")

class RegisterResponse(BaseModel):
    registered: str
    score: float

class ErrorResponse(BaseModel):
    error: str

class FacesResponse(BaseModel):
    faces: list
    motion: bool
    face_engine_ok: bool

class ConsolidateResponse(BaseModel):
    consolidated: int
    skipped: int
    errors: list[str]

class ArchiveResponse(BaseModel):
    archive: list[dict]

# ---------------------------------------------------------------------------
# Accès au state et engines via lazy imports (évite cycles bootstrap -> supervisor)
# ---------------------------------------------------------------------------
def _get_state() -> dict:
    import supervisor
    return supervisor.STATE

def _get_face_engine():
    import supervisor
    return supervisor.fe, supervisor.FACE_ENGINE_OK

def _get_face_consolidate():
    import supervisor
    return supervisor.fc, supervisor.FACE_CONS_OK

# ---------------------------------------------------------------------------
# Helper interne : récupère et décode la frame JPEG courante (thread-safe)
# ---------------------------------------------------------------------------
def _get_latest_frame() -> np.ndarray | None:
    STATE = _get_state()
    with STATE["lock"]:
        jpg = STATE["latest_jpg"]
    if jpg is None:
        return None
    return cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR)

# ---------------------------------------------------------------------------
# GET /api/faces - état courant des visages détectés
# ---------------------------------------------------------------------------
@router.get("/faces", response_model=FacesResponse)
def api_faces():
    STATE = _get_state()
    _, ok = _get_face_engine()
    with STATE["lock"]:
        faces = STATE["last_faces"]
        motion = STATE["motion"]
    return {"faces": faces, "motion": motion, "face_engine_ok": ok}

# ---------------------------------------------------------------------------
# POST /api/register - enregistre le visage courant sous un nom
# ---------------------------------------------------------------------------
@router.post("/register", response_model=RegisterResponse, responses={400: {"model": ErrorResponse}, 503: {"model": ErrorResponse}})
def api_register(payload: RegisterPayload | None = None):
    STATE = _get_state()
    fe, ok = _get_face_engine()
    if not ok or fe is None:
        raise HTTPException(status_code=503, detail="face_engine indisponible")

    name = (payload.name if payload else None) or "Eliian"
    name = name.strip()[:40]

    # Vérification caméra + récupération frame unique
    with STATE["lock"]:
        running = STATE["running"]
        jpg = STATE["latest_jpg"]
    if not running or jpg is None:
        raise HTTPException(status_code=400, detail="camera inactive")

    frame = cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        raise HTTPException(status_code=400, detail="frame invalide")

    try:
        eng = fe.get_engine()
        # Détection robuste sur la frame déjà décodée (évite re-décoder n fois)
        faces = eng.detect_faces_robust(lambda: frame.copy(), n=5, min_presence=2)
        if not faces:
            raise HTTPException(status_code=400, detail="aucun visage détecté (sois devant la caméra, luminosité OK)")

        best = max(faces, key=lambda f: f["conf"])
        eng.register(name, best["embedding"])
        eng.save_known(frame, name)
        return {"registered": name, "score": round(best["conf"], 2)}
    except HTTPException:
        raise
    except Exception as e:
        # Log interne si logger dispo, mais ne fuite pas la stack trace
        raise HTTPException(status_code=500, detail="erreur lors de l'enregistrement")

# ---------------------------------------------------------------------------
# POST /api/faces/register_name - alias compatible UI
# ---------------------------------------------------------------------------
@router.post("/faces/register_name", response_model=RegisterResponse, responses={400: {"model": ErrorResponse}, 503: {"model": ErrorResponse}})
def api_faces_register_name(payload: RegisterPayload | None = None):
    return api_register(payload)

# ---------------------------------------------------------------------------
# POST /api/faces/consolidate - consolidation visages (capture -> compare base)
# ---------------------------------------------------------------------------
@router.post("/faces/consolidate", response_model=ConsolidateResponse, responses={503: {"model": ErrorResponse}})
def api_faces_consolidate():
    fc, ok = _get_face_consolidate()
    if not ok or fc is None:
        raise HTTPException(status_code=503, detail="face_consolidate indisponible")
    try:
        res = fc.consolidate_new_faces()
        return res
    except Exception:
        raise HTTPException(status_code=500, detail="erreur lors de la consolidation")

# ---------------------------------------------------------------------------
# GET /api/faces/archive - liste l'archive des visages consolidés
# ---------------------------------------------------------------------------
@router.get("/faces/archive", response_model=ArchiveResponse, responses={503: {"model": ErrorResponse}})
def api_faces_archive():
    fc, ok = _get_face_consolidate()
    if not ok or fc is None:
        raise HTTPException(status_code=503, detail="face_consolidate indisponible")
    try:
        archive = fc.list_archive()
        return {"archive": archive}
    except Exception:
        raise HTTPException(status_code=500, detail="erreur lors de la lecture de l'archive")