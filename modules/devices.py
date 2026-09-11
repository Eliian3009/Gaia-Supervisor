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


def _skip_hw_probe() -> bool:
    """Tests / SIM : pas de scan OpenCV (DSHOW Windows bloque le fil UI)."""
    return os.environ.get("GAIA_TEST_MODE") == "1" or os.environ.get("GAIA_SIM") == "1"


def _cameras_via_subprocess(max_index: int = 8) -> list:
    """Ouvre cv2.VideoCapture dans un SOUS-PROCESS isole.

    OpenCV/DShow peut lever une exception C++ native (pas rattrapable par
    Python) qui tue le process -> crash de l'UI au boot du panneau Vision.
    En isolant dans un subprocess, seul lui meurt ; l'UI principale survit.
    Retourne [] si le subprocess crash/timeout (aucune camera utilisable).
    DirectShow = Windows ; V4L2 = Linux / Omarchy.
    """
    import subprocess, json, tempfile, sys
    if _skip_hw_probe():
        return []
    backend = "cv2.CAP_DSHOW" if sys.platform == "win32" else "cv2.CAP_V4L2"
    timeout_s = 4 if sys.platform == "win32" else 3
    script = (
        "import sys, json\n"
        "try:\n"
        "    import cv2\n"
        "except Exception:\n"
        "    print('[]'); sys.exit(0)\n"
        "cams = []\n"
        f"for i in range({max_index}):\n"
        "    cap = None\n"
        "    try:\n"
        f"        cap = cv2.VideoCapture(i, {backend})\n"
        "        ok = False\n"
        "        if cap.isOpened():\n"
        "            ok, _ = cap.read()\n"
        "        if ok:\n"
        "            cams.append({'index': i, 'name': 'Camera #%d' % i})\n"
        "    except Exception:\n"
        "        pass\n"
        "    finally:\n"
        "        try:\n"
        "            if cap is not None:\n"
        "                cap.release()\n"
        "        except Exception:\n"
        "            pass\n"
        "print(json.dumps(cams))\n"
    )
    tmp = None
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
            f.write(script)
            tmp = f.name
        p = subprocess.run([sys.executable, tmp],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           timeout=timeout_s, text=True, errors="replace")
        try:
            return json.loads(p.stdout.strip() or "[]")
        except Exception:
            return []
    except Exception:
        return []
    finally:
        if tmp:
            try:
                os.remove(tmp)
            except Exception:
                pass


def list_cameras(max_index: int = 8):
    """Retourne la liste des cameras detectees (index + nom dshow reel).

    L'ouverture camera est isolee dans un subprocess (voir _cameras_via_subprocess)
    car DirectShow leve une exception C++ native non rattrapable qui crashait l'UI.
    """
    if _skip_hw_probe():
        return []
    try:
        import cv2  # noqa: F401 — présence OpenCV avant le subprocess
    except Exception:
        return []
    dshow = list_dshow_names() if os.name == "nt" else {}
    cams = _cameras_via_subprocess(max_index)
    for c in cams:
        if isinstance(c, dict) and "index" in c:
            c["name"] = dshow.get(c["index"], c.get("name", f"Camera #{c['index']}"))
    return cams


def list_audio_devices():
    """Retourne micros (input) et enceintes (output) via sounddevice."""
    if _skip_hw_probe():
        return {"mics": [], "speakers": []}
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
