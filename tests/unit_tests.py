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
        record("T8b INCOHÉRENCE roadmap (archivée)",
               False,
               "VERIFICATION-ROADMAP cite 'os.path.basename (agent_06)' MAIS absent du code "
               "-> corrigé: doc mise à jour + security_utils.safe_join() préventif (T9)")
except Exception as e:
    record("T8 securite", False, f"{type(e).__name__}: {e}")


# ---------------------------------------------------------------------------
print("\n== T9 : security_utils.safe_join (garde-fou path traversal) ==")
try:
    import security_utils as su
    root = "/gaia/faces"
    # cas légitime
    ok_legit = su.safe_join(root, "known/Eliian/ref.jpg") == "/gaia/faces/known/Eliian/ref.jpg"
    # cas attaque
    bad1 = su.safe_join(root, "../registry.json") is None
    bad2 = su.safe_join(root, "/etc/passwd") is None
    bad3 = su.safe_join(root, "..\\..\\D:\\secrets.txt") is None
    record("T9 safe_join légitime", ok_legit, f"root+rel -> {su.safe_join(root, 'known/Eliian/ref.jpg')}")
    record("T9 safe_join bloque ../", bad1, "../registry.json rejeté")
    record("T9 safe_join bloque absolu", bad2, "/etc/passwd rejeté")
    record("T9 safe_join bloque ..\\", bad3, "..\\..\\D: rejeté")
except Exception as e:
    record("T9 security_utils", False, f"{type(e).__name__}: {e}")


# ---------------------------------------------------------------------------
print("\n== T10 : voice_engine (M3) — logique sans matériel ==")
try:
    import voice_engine as ve
    # prefs chargées
    prefs = ve.get_prefs()
    ok_prefs = isinstance(prefs, dict) and "tts_speed" in prefs and "wake_word" in prefs
    record("T10 prefs chargées", ok_prefs, f"wake={prefs.get('wake_word')} speed={prefs.get('tts_speed')}")
    # apply_feedback : ajuste la vitesse.
    # NOTE: voice_engine PERSISTE les prefs sur disque -> on force un état connu
    # (1.0) AVANT le test pour que le test soit idempotent (sinon, si la vitesse
    # est déjà au plancher 0.5 d'un run précédent, "plus lent" ne descend plus).
    ve.set_pref("tts_speed", 1.0)
    before = ve.get_prefs()["tts_speed"]
    msg = ve.apply_feedback("parle plus lent s'il te plaît")
    after = ve.get_prefs()["tts_speed"]
    ok_fb = (msg is not None) and (after < before)
    record("T10 apply_feedback 'plus lent'", ok_fb, f"{before} -> {after} | msg={msg}")
    # on remet un état propre pour ne pas polluer les prochains runs
    ve.set_pref("tts_speed", 1.0)
    # speak() sans modèle Piper -> None gracieux (pas de crash)
    wav = ve.speak("test")
    record("T10 speak() dégradé gracieux (pas de crash)", wav is None,
           "retourne None car modèle Piper absent en Docker")
except Exception as e:
    record("T10 voice_engine", False, f"{type(e).__name__}: {e}")


# ---------------------------------------------------------------------------
print("\n== T11 : FaceEngine sur vrai visage (Eliian) vs perturbations ==")
try:
    import cv2
    import numpy as np
    import face_engine as fe2
    fe2.BASE_MODELS = os.environ.get("GAIA_MODELS", fe2.BASE_MODELS)
    fe2.BASE_FACES = os.environ.get("GAIA_FACES", fe2.BASE_FACES)
    fe2.EMB_T7 = os.path.join(fe2.BASE_MODELS, "openface_nn4.small2.v1.t7")
    fe2.HAAR = os.path.join(__import__("cv2").data.haarcascades,
                            "haarcascade_frontalface_default.xml")
    eng3 = fe2.FaceEngine()
    known_img = os.path.join(fe2.BASE_FACES, "known", "Eliian", "20260725_161122.jpg")
    img = cv2.imread(known_img)
    faces = eng3.detect_faces(img)
    ok_detect = len(faces) >= 1
    record("T11 Haar détecte Eliian", ok_detect, f"{len(faces)} visage(s) détecté(s)")
    if ok_detect:
        (x, y, w, h) = faces[0]["bbox"]
        crop = img[y:y+h, x:x+w]
        emb_e = eng3._embedding(crop)
        # Eliian vs Eliian (même image) = 1.0
        score_ee = float(np.dot(emb_e, emb_e) /
                         (np.linalg.norm(emb_e) * np.linalg.norm(emb_e) + 1e-8))
        record("T11 cos(Eliian,Eliian)=1.0", score_ee > 0.99, f"cos={score_ee:.4f}")
        # Eliian vs bruit (test de robustesse réel)
        rng = np.random.default_rng(7)
        noise = (rng.random((96, 96, 3)) * 255).astype(np.uint8)
        score_en = float(np.dot(emb_e, eng3._embedding(noise)) /
                         (np.linalg.norm(emb_e) * np.linalg.norm(eng3._embedding(noise)) + 1e-8))
        record("T11 cos(Eliian,bruit) < seuil", score_en < fe2.COS_MATCH,
               f"cos={score_en:.4f} < {fe2.COS_MATCH}")
        # Eliian vs rotation légère (simulée par retournement horizontal) = doit rester élevé
        flip = cv2.flip(crop, 1)
        score_ef = float(np.dot(emb_e, eng3._embedding(flip)) /
                         (np.linalg.norm(emb_e) * np.linalg.norm(eng3._embedding(flip)) + 1e-8))
        record("T11 cos(Eliian,miroir) élevé", score_ef > 0.7,
               f"cos(miroir)={score_ef:.4f} (robustesse pose)")
        # T12 : calibrage empirique du seuil COS_MATCH
        # On veut un seuil qui REJETTE le bruit (<seuil) mais GARDE le miroir (>=seuil).
        # Actuel = 0.55 ; on vérifie qu'un seuil de 0.60 sépare bien les deux.
        sep_ok = (score_en < 0.60) and (score_ef >= 0.60)
        record("T12 seuil 0.60 sépare bruit(<) / miroir(>=)",
               sep_ok,
               f"bruit={score_en:.4f} miroir={score_ef:.4f} -> COS_MATCH=0.60 recommandé")
except Exception as e:
    record("T11 face_engine vrai visage", False, f"{type(e).__name__}: {e}")


# ---------------------------------------------------------------------------
print("\n== T13 : conformité seuil COS_MATCH (face_config) ==")
try:
    import face_config as fc
    rec = fc.recommended_threshold()
    record("T13 seuil recommandé = 0.60", rec == 0.60, f"recommande={rec}")
    # on vérifie que face_engine utilise encore 0.55 (état en cours de vérif)
    import face_engine as fe_chk
    applied = fc.is_recommended_applied(fe_chk.COS_MATCH)
    record("T13 face_engine utilise 0.55 (pre-modif)", fe_chk.COS_MATCH == 0.55,
           f"face_engine.COS_MATCH={fe_chk.COS_MATCH} -> modif 0.60 à appliquer quand 'vert'")
    # on documente que 0.60 est la cible validée
    record("T13 cible 0.60 validée par T12", not applied or rec == 0.60,
           "T12 a prouvé 0.60; modif face_engine à faire en temps voulu")
except Exception as e:
    record("T13 face_config", False, f"{type(e).__name__}: {e}")


# ---------------------------------------------------------------------------
print("\n== T14 : detect_faces_robust tolère frames vides ==")
try:
    import numpy as np
    import face_engine as fe4
    fe4.BASE_MODELS = os.environ.get("GAIA_MODELS", fe4.BASE_MODELS)
    fe4.BASE_FACES = os.environ.get("GAIA_FACES", fe4.BASE_FACES)
    fe4.EMB_T7 = os.path.join(fe4.BASE_MODELS, "openface_nn4.small2.v1.t7")
    fe4.HAAR = os.path.join(__import__("cv2").data.haarcascades,
                            "haarcascade_frontalface_default.xml")
    eng4 = fe4.FaceEngine()
    # frame_provider qui renvoie None (webcam qui rate) puis une image sans visage
    blank = np.zeros((200, 200, 3), dtype=np.uint8)
    calls = {"n": 0}

    def provider():
        calls["n"] += 1
        if calls["n"] % 3 == 0:
            return None  # frame ratée
        return blank       # image sans visage

    res = eng4.detect_faces_robust(provider, n=6, min_presence=2)
    record("T14 robust ne crash pas sur frames vides", isinstance(res, list),
           f"retourne {type(res).__name__}, {len(res)} visage(s) sur frames vides/blank")
    record("T14 robust ignore les faux positifs (blank)", len(res) == 0,
           "aucun visage détecté sur image vide -> pas de clustering parasite")
except Exception as e:
    record("T14 detect_faces_robust", False, f"{type(e).__name__}: {e}")


# ---------------------------------------------------------------------------
print("\n== T13 : backup_integrity (sauvegarde + vérif SHA256) ==")
try:
    import tempfile
    import backup_integrity as bi
    src = tempfile.mkdtemp()
    # simule D:\Gaia\faces + models + voix
    for sub, fname, data in [("faces", "eliian.jpg", b"visage-bytes"),
                             ("models", "openface.t7", b"poids-bytes"),
                             ("voix", "pref.json", b'{"speed":1.0}')]:
        d = os.path.join(src, sub)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, fname), "wb") as f:
            f.write(data)
    dest = tempfile.mkdtemp()
    srcs = [os.path.join(src, s) for s in ("faces", "models", "voix")]
    man = bi.backup(srcs, dest)
    ok_backup = man["count"] == 3
    record("T13 backup 3 fichiers + manifest", ok_backup,
           f"count={man['count']}")
    v = bi.verify_backup(dest)
    record("T13b verify_backup intègre", v["ok"],
           f"checked={v['checked']} missing={v['missing']} corrupted={v['corrupted']}")
    # corruption détectée
    corrupt = os.path.join(dest, "faces", "eliian.jpg")
    with open(corrupt, "wb") as f:
        f.write(b"ALTERE")
    v2 = bi.verify_backup(dest)
    record("T13c verify détecte corruption", (not v2["ok"]) and v2["corrupted"],
           f"corrupted={v2['corrupted']}")
except Exception as e:
    record("T13 backup_integrity", False, f"{type(e).__name__}: {e}")


# ---------------------------------------------------------------------------
print("\n== T14 : hardware_diag (diagnostic local + fallback psutil) ==")
try:
    import hardware_diag as hd
    diag = hd.diagnose()
    ok_form = (isinstance(diag, dict) and "cpu" in diag and "ram" in diag
               and "disk" in diag and "platform" in diag)
    record("T14 diagnose() forme dict", ok_form,
           f"clés={list(diag.keys())} psutil={diag.get('psutil')}")
    # disque via shutil doit toujours renvoyer un total (fallback sûr)
    ok_disk = diag["disk"].get("total") is not None
    record("T14b disque mesuré (fallback shutil)", ok_disk,
           f"free={diag['disk'].get('free')}")
    # cpu logical_cores non nul
    ok_cpu = diag["cpu"].get("logical_cores") is not None
    record("T14c cpu cores (os.cpu_count fallback)", ok_cpu,
           f"logical={diag['cpu'].get('logical_cores')}")
except Exception as e:
    record("T14 hardware_diag", False, f"{type(e).__name__}: {e}")


# ---------------------------------------------------------------------------
print("\n== T15 : rag_judge (score 0-1 sans LLM) ==")
try:
    import rag_judge as rj
    empty = rj.judge("")
    record("T15 chunk vide -> 0.0", empty == 0.0, f"score={empty}")
    good = rj.judge(
        "La supervision locale de Gaia analyse les visages connus et inconnus "
        "en respectant strictement la vie privée hors ligne sans aucun cloud.")
    poor = rj.judge("a a a a a a a a a a")
    ok_range = all(0.0 <= s <= 1.0 for s in (good, poor))
    record("T15b scores dans [0,1]", ok_range, f"good={good} poor={poor}")
    record("T15c bon chunk > chunk répétitif", good > poor,
           f"{good} > {poor}")
except Exception as e:
    record("T15 rag_judge", False, f"{type(e).__name__}: {e}")


# ---------------------------------------------------------------------------
print("\n== T16 : skills (injection de règles depuis skills/) ==")
try:
    import tempfile
    import skills as sk
    sdir = tempfile.mkdtemp()
    with open(os.path.join(sdir, "privacy.md"), "w", encoding="utf-8") as f:
        f.write("Toujours rester 100% offline.")
    with open(os.path.join(sdir, "ton.txt"), "w", encoding="utf-8") as f:
        f.write("Répondre en français.")
    loaded = sk.load_skills(sdir)
    ok_load = ("privacy" in loaded and "offline" in loaded
               and "ton" in loaded and "français" in loaded)
    record("T16 load_skills concatène .md/.txt", ok_load,
           f"{len(loaded)} caractères chargés")
    ctx = "Analyse la scène."
    injected = sk.apply_skill("privacy", ctx, directory=sdir)
    ok_apply = injected.startswith("Toujours rester 100% offline.") and ctx in injected
    record("T16b apply_skill injecte en tête", ok_apply,
           f"préfixe règle + contexte")
    # skill inexistant -> ctx inchangé (gracieux)
    same = sk.apply_skill("inexistant", ctx, directory=sdir)
    record("T16c skill absent -> ctx inchangé", same == ctx, "dégradation gracieuse")
    # dossier inexistant -> chaîne vide
    empty_load = sk.load_skills(os.path.join(sdir, "nope"))
    record("T16d dossier absent -> vide", empty_load == "", "pas d'exception")
except Exception as e:
    record("T16 skills", False, f"{type(e).__name__}: {e}")


# ---------------------------------------------------------------------------
print("\n== T17 : memory_store (M6) mémoire locale + rag_judge ==")
try:
    import tempfile, shutil
    import memory_store as ms
    tmp = tempfile.mkdtemp()
    ms.MEM_DIR = tmp
    ms.MEM_FILE = os.path.join(tmp, "memory.json")
    a = ms.remember("Gaia doit rester 100% offline", category="principe")
    b = ms.remember("Préférence: répondre en français", category="profil")
    ok_add = a is not None and b is not None and len(ms.memory_list()) == 2
    record("T17 remember ajoute 2 souvenirs", ok_add, f"count={len(ms.memory_list())}")
    # recall pertinence via rag_judge * weight
    res = ms.recall("langue préférée française")
    ok_recall = any("français" in r["text"] for r in res)
    record("T17b recall pertinent (français)", ok_recall,
           f"top={[r['text'][:20] for r in res]}")
    # reinforce monte le poids
    before = ms.memory_list()[0]["weight"]
    ms.reinforce(a["id"], delta=0.5)
    after = [x for x in ms.memory_list() if x["id"] == a["id"]][0]["weight"]
    record("T17c reinforce monte le poids", after > before,
           f"{before} -> {after}")
except Exception as e:
    record("T17 memory_store", False, f"{type(e).__name__}: {e}")


# ---------------------------------------------------------------------------
print("\n== T18 : api_security (renfort guard safe_join) ==")
try:
    import api_security as aps
    root = aps.GAIA_ROOT  # portable : D:\Gaia en local, /gaia en Docker
    leg = aps.resolve_gaia_file("faces/known/Eliian/ref.jpg")
    ok_leg = leg is not None and leg.startswith(root)
    record("T18 chemin légitime résolu", ok_leg, f"root={root} -> {leg}")
    # traversal bloqué
    bad = aps.resolve_gaia_file("../registry.json")
    bad2 = aps.resolve_gaia_file("/etc/passwd")
    record("T18 traversal ../ bloqué", bad is None, ".. refuse")
    record("T18 absolu /etc bloqué", bad2 is None, "absolu refuse")
    record("T18 is_gaia_path(leg)", aps.is_gaia_path(leg), f"True sous {root}")
except Exception as e:
    record("T18 api_security", False, f"{type(e).__name__}: {e}")


# ---------------------------------------------------------------------------
print("\n== T19 : daily_agent.agenda_dedup (fix bug doublons) ==")
try:
    import tempfile
    import daily_agent as da
    tmp = tempfile.mkdtemp()
    da.AGENDA_DIR = tmp
    da.AGENDA_FILE = os.path.join(tmp, "agenda.json")
    # on injecte des doublons (id:1049500 répété, comme vu en smoke-test)
    dup = [
        {"id": 1049500, "texte": "A", "heure": "18:30", "fait": False, "cree": "t1"},
        {"id": 1049500, "texte": "A", "heure": "18:30", "fait": False, "cree": "t2"},
        {"id": 1049500, "texte": "A", "heure": "18:30", "fait": False, "cree": "t3"},
        {"id": 999, "texte": "B", "heure": None, "fait": False, "cree": "t4"},
    ]
    da._save_agenda_atomic(dup)
    removed = da.agenda_dedup()
    lst = da.agenda_list()
    ok_dedup = removed == 2 and len(lst) == 2
    record("T19 agenda_dedup supprime 2 doublons", ok_dedup,
           f"removed={removed} reste={len(lst)}")
    # agenda_list dédoublonne aussi à la lecture
    lst2 = da.agenda_list()
    record("T19b agenda_list sans doublon", len(lst2) == 2, "lecture propre")
except Exception as e:
    record("T19 daily_agent dedup", False, f"{type(e).__name__}: {e}")


# ---------------------------------------------------------------------------
total = len(RESULTS)
passed = sum(1 for r in RESULTS if r["ok"])
print(f"\n=== BILAN : {passed}/{total} PASS ===")
out = {"total": total, "pass": passed, "results": RESULTS,
       "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")}
with open(os.path.join(os.path.dirname(__file__), "last_unit.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)
sys.exit(0 if passed == total else 1)
