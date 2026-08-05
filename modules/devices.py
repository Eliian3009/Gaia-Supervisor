"""
devices.py - Gestionnaire de peripheriques pour Gaia-Supervisor.
Enumere les cameras (OpenCV/DirectShow), micros et enceintes (sounddevice).
Tout est LOCAL, sans cloud. Aucune donnee ne sort de la machine.

Le nom "friendly" des cameras (ex: "UVC HD Camera") vient de FFmpeg
(-list_devices) car OpenCV/DirectShow ne le fournit pas fiablement.
On le met en cache pour ne pas relancer FFmpeg a chaque appel.
"""
import bootstrap  # reorg: assure sys.path core/ + modules/
import os
import re
import sounddevice as sd

# BASE = racine du repo (parent de modules/), PAS __file__ (qui serait modules/).
# Le ffmpeg.exe est a la racine du repo, pas dans modules/.
_HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(_HERE)  # remonte de modules/ vers la racine
FFMPEG = os.path.join(BASE, "ffmpeg", "ffmpeg-8.1.2-essentials_build", "bin", "ffmpeg.exe")

_DSHOW_CACHE = None  # {index: "nom dshow"}


def list_dshow_names():
    """Map index -> nom DirectShow reel via ffmpeg -list_devices (mis en cache)."""
    global _DSHOW_CACHE
    if _DSHOW_CACHE is not None:
        return _DSHOW_CACHE
    names = {}
    if not os.path.exists(FFMPEG):
        _DSHOW_CACHE = names
        return names
    try:
        out = subprocess_run_capture([FFMPEG, "-hide_banner", "-list_devices", "true",
                                      "-f", "dshow", "-i", "dummy"])
        # lignes du type : [dshow @ ...]  "UVC HD Camera" (video)
        for m in re.finditer(r'"([^"]+)"\s*\(video\)', out):
            label = m.group(1)
            # ffmpeg liste video puis audio separement ; on compte les video
            names[len(names)] = label
    except Exception:
        pass
    _DSHOW_CACHE = names
    return names


def subprocess_run_capture(cmd):
    import subprocess
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, errors="replace", timeout=15, bufsize=-1)
    return p.stdout


def list_cameras(max_index: int = 8):
    """Retourne la liste des cameras detectees (index + nom dshow reel).

    Chaque ouverture DSHOW est isolee dans un try/except : DSHOW leve une
    exception C++ (cv2.error) quand aucune camera n'est presente, ce qui
    crashait l'UI PyQt au boot du panneau Vision. On continue sans planter.
    """
    try:
        import cv2
    except Exception:
        return []
    dshow = list_dshow_names()
    cams = []
    for i in range(max_index):
        cap = None
        try:
            cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
            opened = cap.isOpened()
            ok = False
            if opened:
                ok, _ = cap.read()
            if ok:
                name = dshow.get(i, f"Camera #{i}")
                cams.append({"index": i, "name": name})
        except Exception:
            # DSHOW sans camera -> exception C++ ; on ignore cet index
            continue
        finally:
            try:
                if cap is not None:
                    cap.release()
            except Exception:
                pass
    return cams


def list_audio_devices():
    """Retourne micros (input) et enceintes (output) via sounddevice."""
    mics, speakers = [], []
    try:
        devs = sd.query_devices()
        for idx, d in enumerate(devs):
            entry = {"index": idx, "name": d.get("name", f"dev{idx}"),
                     "channels": d.get("max_input_channels", 0) or d.get("max_output_channels", 0)}
            if d.get("max_input_channels", 0) > 0:
                mics.append(entry)
            if d.get("max_output_channels", 0) > 0:
                speakers.append(entry)
    except Exception as e:
        return {"error": str(e), "mics": [], "speakers": []}
    return {"mics": mics, "speakers": speakers}


def list_all():
    """Vue d'ensemble pour l'UI / le gestionnaire."""
    return {
        "cameras": list_cameras(),
        "audio": list_audio_devices(),
    }


if __name__ == "__main__":
    import json
    gc.log_event("auto", json.dumps(list_all(), indent=2, ensure_ascii=False))
