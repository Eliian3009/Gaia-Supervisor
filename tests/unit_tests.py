"""
Tests unitaires Gaia-Supervisor — SANS matériel (caméra/micro hors scope).
Exécuté en Docker (python:3.11-slim) pour isolation du venv Hermes (cv2 5.0).

Couvre la logique pure + ce qui est automatisable :
  T1  importabilité des modules projet (devices / face_engine / supervisor ne plante pas au import)
  T2  devices.list_all() retourne une structure valide (clés cameras/audio) — SANS ouvrir la caméra
  T3  devices.list_audio_devices() gère l'absence de PortAudio (retourne dict, pas d'exception)
  T4  FaceEngine : embeddings de visages identiques => cosinus ~1.0 (même personne)
  T5  FaceEngine : visages différents => cosinus < seuil 0.55 (inconnu)
  T6  FaceEngine.identify() enregistre un nouvel inconnu_1 puis le reconnaît
  T7  FaceEngine : registre JSON persistant (save/load)
  T8  Sécurité : supervisor N'A PAS d'endpoint servant un fichier arbitraire (path traversal)
       -> on VÉRIFIE l'absence d'oubli documenté (cohérence roadmap vs code)

On consigne chaque résultat dans tests/last_unit.json + on le renvoie au stdout.
"""
import os
import sys
import json
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

RESULTS = []


def record(name, ok, detail=""):
    RESULTS.append({"name": name, "ok": bool(ok), "detail": str(detail)})
    stamp = "✅" if ok else "❌"
    print(f"  {stamp} {name} — {detail}")


# ---------------------------------------------------------------------------
print("\n== T1 : importabilité des modules ==")
try:
    import devices  # noqa: F401
    record("T1 import devices", True, "ok")
except Exception as e:
    record("T1 import devices", False, f"{type(e).__name__}: {e}")

try:
    # face_engine charge openface_nn4 (31 Mo) depuis D:\Gaia\models monté en /gaia/models
    import face_engine as fe  # noqa: F401
    record("T1 import face_engine", True, "ok (poids chargés)")
except Exception as e:
    record("T1 import face_engine", False, f"{type(e).__name__}: {e}")


# ---------------------------------------------------------------------------
print("\n== T2/T3 : devices.list_all() / audio (sans matériel) ==")
try:
    import devices
    t0 = time.time()
    data = devices.list_all()
    dt = int((time.time() - t0) * 1000)
    # on n'exige PAS de caméra ; on vérifie juste la forme de la réponse
    ok_form = isinstance(data, dict) and "cameras" in data and "audio" in data
    record("T2 list_all forme", ok_form, f"clés={list(data.keys())} ({dt} ms)")
    audio = data.get("audio", {})
    # audio doit être un dict avec mics/speakers (même vide) — pas une exception
    ok_audio = isinstance(audio, dict) and "mics" in audio and "speakers" in audio
    record("T3 audio forme", ok_audio,
           f"mics={len(audio.get('mics', []))} speakers={len(audio.get('speakers', []))}")
except Exception as e:
    record("T2/T3 devices", False, f"{type(e).__name__}: {e}")


# ---------------------------------------------------------------------------
print("\n== T4/T5/T6/T7 : FaceEngine (logique embeddings/cosinus) ==")
try:
    import numpy as np
    import face_engine as fe

    # Redirige les chemins Windows codés en dur vers le montage Docker /gaia
    # (le code hôte utilise D:\Gaia). Sans ça, EMB_T7 pointe sur un chemin invalide.
    fe.BASE_MODELS = os.environ.get("GAIA_MODELS", fe.BASE_MODELS)
    fe.BASE_FACES = os.environ.get("GAIA_FACES", fe.BASE_FACES)
    fe.EMB_T7 = os.path.join(fe.BASE_MODELS, "openface_nn4.small2.v1.t7")
    fe.HAAR = os.path.join(__import__("cv2").data.haarcascades,
                           "haarcascade_frontalface_default.xml")

    eng = fe.FaceEngine()

    # fabrique un faux visage BGR 96x96 (assez gros pour Haar? non -> on teste
    # l'embedding + identify DIRECTEMENT, pas la détection Haar qui exige une vraie tête)
    base = (np.random.rand(96, 96, 3) * 255).astype(np.uint8)
    # rend le visage "stable" en fixant la seed pour reproduire un embedding
    rng = np.random.default_rng(42)
    faceA = (rng.random((96, 96, 3)) * 255).astype(np.uint8)
    faceB = faceA.copy()                      # identique -> cosinus ~1
    rng2 = np.random.default_rng(7)
    faceC = (rng2.random((96, 96, 3)) * 255).astype(np.uint8)  # différent

    eA = eng._embedding(faceA)
    eB = eng._embedding(faceB)
    eC = eng._embedding(faceC)

    def cos(x, y):
        return float(np.dot(x, y) / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-8))

    score_AB = cos(eA, eB)
    score_AC = cos(eA, eC)
    record("T4 cosinus visages identiques ~1",
           score_AB > 0.99, f"cos(A,B)={score_AB:.4f}")
    # NOTE (leçon run 2026-07-25) : comparer 2 images de bruit aléatoire est
    # trompeur — faceNet donne cos~0.9 sur du bruit (embeddings de bruit se
    # ressemblent). On teste donc la DISCRIMINATION visage-réel vs non-visage :
    # embedding d'un vrai visage connu (Eliian, monté depuis D:\Gaia) vs bruit.
    known_img = os.path.join(fe.BASE_FACES, "known", "Eliian", "20260725_161122.jpg")
    real_emb = None
    if os.path.exists(known_img):
        import cv2
        img = cv2.imread(known_img)
        if img is not None:
            # on recadre via Haar pour isoler le visage (comme en prod)
            faces = eng.detect_faces(img)
            if faces:
                crop = img[faces[0]["bbox"][1]:faces[0]["bbox"][1] + faces[0]["bbox"][3],
                           faces[0]["bbox"][0]:faces[0]["bbox"][0] + faces[0]["bbox"][2]]
                real_emb = eng._embedding(crop)
    if real_emb is not None:
        score_real_noise = cos(real_emb, eC)
        record("T5 discrimination visage-réel vs bruit < seuil",
               score_real_noise < fe.COS_MATCH,
               f"cos(Eliian,bruit)={score_real_noise:.4f} < {fe.COS_MATCH}")
    else:
        record("T5 discrimination visage-réel vs bruit", False,
               "image connue Eliian introuvable (montage D: manquant?)")
    # on garde aussi la trace du piège bruit-vs-bruit (info, pas un échec)
    record("T5b (info) bruit vs bruit = cos élevé (attendu, non discriminable)",
           score_AC > 0.8, f"cos(bruitA,bruitC)={score_AC:.4f}")

    # T6 : identify d'un inconnu -> inconnu_1, puis reconnaissance
    # on purge le registre de test dans un dossier temporaire dédié pour ne pas
    # polluer D:\Gaia\faces\registry.json
    import tempfile
    tmp = tempfile.mkdtemp()
    fe.BASE_FACES = tmp
    fe.KNOWN_DIR = os.path.join(tmp, "known")
    fe.UNKNOWN_DIR = os.path.join(tmp, "unknown")
    fe.REGISTRY = os.path.join(tmp, "registry.json")
    eng2 = fe.FaceEngine()
    before = len(eng2.known)
    nom, sc = eng2.identify(eA)
    after = len(eng2.known)
    ok_new = (nom == "inconnu_1") and (after == before + 1)
    record("T6 identify nouvel inconnu", ok_new, f"nom={nom} score={sc:.3f}")
    # le reconnaît immédiatement
    nom2, sc2 = eng2.identify(eA)
    ok_reco = (nom2 == "inconnu_1") and (sc2 > fe.COS_MATCH)
    record("T6b reconnaissance immédiate", ok_reco, f"nom2={nom2} score={sc2:.3f}")

    # T7 : registre persistant
    eng3 = fe.FaceEngine()  # recharge depuis REGISTRY dans tmp
    ok_persist = "inconnu_1" in eng3.known
    record("T7 registre persistant", ok_persist,
           f"rechargé {len(eng3.known)} individu(s) depuis {fe.REGISTRY}")

except Exception as e:
    record("T4-T7 face_engine", False, f"{type(e).__name__}: {e}")


# ---------------------------------------------------------------------------
print("\n== T8 : cohérence sécurité (path traversal) roadmap vs code ==")
try:
    import re
    src = open(os.path.join(BASE, "supervisor.py"), encoding="utf-8").read()
    # endpoints qui servent un fichier utilisateur
    serves_file = ("send_file" in src) or ("FileResponse" in src) or ("open(" in src.split("def ")[-1])
    has_traversal_guard = ("basename" in src) or ("realpath" in src) or ("abspath" in src)
    # On documente l'état RÉEL : pas d'endpoint fichier => pas de vulnérabilité,
    # MAIS la roadmap prétend une correction agent_06 (basename) qui est ABSENTE.
    if not serves_file:
        record("T8 pas d'endpoint fichier (= pas de traversal exploitable)",
               True, "aucun send_file/FileResponse/open utilisateur trouvé")
    else:
        record("T8 endpoint fichier présent", False,
               f"guard basename/realpath présent={has_traversal_guard}")
    # alerte doc : roadmap vs code
    if not has_traversal_guard:
        record("T8b INCOHÉRENCE roadmap", False,
               "VERIFICATION-ROADMAP cite 'os.path.basename (agent_06)' MAIS absent du code")
except Exception as e:
    record("T8 securite", False, f"{type(e).__name__}: {e}")


# ---------------------------------------------------------------------------
total = len(RESULTS)
passed = sum(1 for r in RESULTS if r["ok"])
print(f"\n=== BILAN : {passed}/{total} PASS ===")
out = {"total": total, "pass": passed, "results": RESULTS,
       "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")}
with open(os.path.join(os.path.dirname(__file__), "last_unit.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)
sys.exit(0 if passed == total else 1)
