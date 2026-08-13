"""cam_ext.py — Caméras USB/WiFi : enumeration + reprogrammation (flash).

Responsabilite unique : caméras (SOLID-S).
flash_firmware est VOLONTAIREMENT un garde-fou : la reprogrammation de
firmware camera est une operation sensible (brick risk) -> on ne l'automatise
pas aveuglement, on renvoie une erreur explicite et securisee.
"""
from __future__ import annotations


def list_cameras() -> dict:
    """Liste les caméras (delegate devices.list_cameras)."""
    try:
        from devices import list_cameras as _lc
        cams = _lc()
        return {"ok": True, "cameras": [{"index": c.get("index"), "name": c.get("name")} for c in cams]}
    except Exception as e:
        return {"ok": False, "error": str(e)[:160]}


def flash_firmware(camera_index: int = 0, firmware: str = "") -> dict:
    """Reprogrammation camera : OPERATION SENSIBLE (brick risk).

    Garde-fou intentionnel : on refuse l'ecriture de firmware automatisee.
    Retourne une erreur explicite invitant a l'operation manuelle/securisee.
    """
    if not firmware:
        return {"ok": False, "error": "nom de firmware requis"}
    return {
        "ok": False,
        "error": (
            f"flash_firmware({camera_index}, {firmware}) bloque par garde-fou : "
            "reprogrammation camera non automatisee (risque brick). "
            "Utiliser l'utilitaire constructeur signe."
        ),
        "blocked_by": "safety_guard",
    }
