"""Synthese sante GLOBALE LOCAL (Gaia-Supervisor).

Agrege l'etat de tous les sous-systemes deja presents (face_engine, voice,
memoire, domotic, reseau, presence, agenda, materiel) en UN objectif de sante.
Permet a l'UI d'afficher un tableau de bord unique et a alertes.py de
declencher si quelque chose cloche.

100% offline. Reutilise les modules existants (pas de reimplementation).
Trust=0 : aucune donnees externe, aucun eval/exec/shell.
"""
import os, time, threading

import gaia_common as gc  # NORME: tout chemin passe par gc.cfg (aucun en dur)

BASE_GAIA = gc.cfg("base", r"D:\Gaia")

# imports explicites et optionnels (comme supervisor.py)
try:
    import face_engine as _fe
    FE_OK = True
except Exception:
    _fe = None; FE_OK = False
try:
    import voice_engine as _ve
    VE_OK = True
except Exception:
    _ve = None; VE_OK = False
try:
    import memory_store as _ms
    MS_OK = True
except Exception:
    _ms = None; MS_OK = False
try:
    import domotic as _dom
    DOM_OK = True
except Exception:
    _dom = None; DOM_OK = False
try:
    import daily_agent as _da
    DA_OK = True
except Exception:
    _da = None; DA_OK = False
try:
    import hardware_diag as _hd
    HDG_OK = True
except Exception:
    _hd = None; HDG_OK = False

def _safe(fn, default):
    try:
        return fn()
    except Exception:
        return default

def snapshot():
    systems = {}

    systems["vision_faciale"] = _safe(
        lambda: {"ok": bool(getattr(_fe, "ENGINE_OK", False) or getattr(_fe, "face_engine_ok", False))},
        {"ok": False, "note": "indisponible"}) if FE_OK else {"ok": False, "note": "indisponible"}

    systems["voix"] = _safe(
        lambda: {"ok": True, "tts": bool(_ve.get_prefs().get("tts")), "stt": bool(_ve.get_prefs().get("stt"))},
        {"ok": False, "note": "indisponible"}) if VE_OK else {"ok": False, "note": "indisponible"}

    systems["memoire"] = _safe(
        lambda: {"ok": True, "entries": len(_ms.list_all() if hasattr(_ms, "list_all") else [])},
        {"ok": False, "note": "indisponible"}) if MS_OK else {"ok": False, "note": "indisponible"}

    systems["domotique"] = _safe(
        lambda: {"configured": _dom.configured(), "devices": len(_dom.list_devices().get("devices", []))},
        {"configured": False, "note": "indisponible"}) if DOM_OK else {"configured": False, "note": "indisponible"}

    systems["agenda"] = _safe(
        lambda: {"entries": len(_da.agenda_list() or [])},
        {"entries": 0, "note": "indisponible"}) if DA_OK else {"entries": 0, "note": "indisponible"}

    systems["materiel"] = _safe(
        lambda: {"ok": True, "cpu_cores": (_hd.diagnose().get("cpu") or {}).get("logical_cores"),
                 "disk_free_gb": round((_hd.diagnose().get("disk") or {}).get("free", 0) / 1e9, 1)},
        {"ok": False, "note": "indisponible"}) if HDG_OK else {"ok": False, "note": "indisponible"}

    n_ok = sum(1 for s in systems.values() if s.get("ok") or s.get("configured"))
    n_total = len(systems)
    score = round(100 * n_ok / n_total) if n_total else 0
    etat = "nominal" if score >= 70 else ("degrade" if score >= 40 else "critique")
    return {"ts": time.time(), "offline": True, "score": score, "etat": etat, "systems": systems}

def info():
    return {"module": "health_dash", "offline": True,
            "aggrege": "face_engine, voice_engine, memory_store, domotic, daily_agent, hardware_diag"}
