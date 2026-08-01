"""devices.py - Enumeration des peripheriques (cameras + micros) pour Gaia-Supervisor.

Utilise cv2 (dshow, Windows) pour les cameras et sounddevice pour les micros.
100% offline. Fonctions: list_cameras(), list_microphones().
Le serveur (supervisor.py) et l'UI (ui/widgets/crt.py) importent ce module.
"""
import sys


def list_cameras():
    """Retourne la liste des cameras disponibles (index + nom).

    Methode: teste cv2.VideoCapture(i) pour i in 0..MAX.
    Retour: [{"index": int, "name": str}, ...]
    """
    cams = []
    try:
        import cv2
    except Exception as e:
        # Pas de cv2 (cas EXE bundle) -> on ne peut pas enumer, on renvoie vide
        print(f"[devices] cv2 indisponible: {e}")
        return cams

    MAX = 8
    for i in range(MAX):
        cap = None
        try:
            cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
            if cap.isOpened():
                # recuperer une propriete pour confirmer le flux
                w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
                name = f"Camera {i}"
                # certains drivers exposent le nom via backend, sinon on garde index
                cams.append({"index": i, "name": name, "width": w})
        except Exception:
            pass
        finally:
            if cap is not None:
                try:
                    cap.release()
                except Exception:
                    pass
    return cams


def list_microphones():
    """Retourne la liste des micros (entrees audio) via sounddevice.

    Retour: [{"index": int, "name": str}, ...]
    """
    mics = []
    try:
        import sounddevice as sd
    except Exception as e:
        print(f"[devices] sounddevice indisponible: {e}")
        return mics
    try:
        devs = sd.query_devices()
        for i, d in enumerate(devs):
            if d.get("max_input_channels", 0) > 0:
                mics.append({"index": i, "name": d.get("name", f"Micro {i}")})
    except Exception as e:
        print(f"[devices] query_devices err: {e}")
    return mics


if __name__ == "__main__":
    print("CAMERAS:", list_cameras())
    print("MICROS:", list_microphones())
