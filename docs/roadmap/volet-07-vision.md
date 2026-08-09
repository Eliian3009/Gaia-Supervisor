# VOLET VII — VISION & CAPTURE (Volumes 61–70)

> Roadmap développement Gaia-Supervisor — palier 7/10
> Objectif : perception locale fiable (face, présence, caméra) sur Mini-PC + inférence vision sur Puissance.

---

## Volume 61 — Face engine stable (cv2)
**Objectif :** reconnaissance faciale sans crash (dépendance fragile).

**Actions :**
- Verrouiller cv2 4.9.0.80 + numpy 1.26.4 dans `D:\Gaia\.venv` (fait)
- FIX documenté : WinError 5 → réinstall dans `D:\Gaia\site_ext` + bootstrap prepend
- Wrapper `face_engine` : import paresseux, fallback si module cassé
- Tests de démarrage : cv2 importe + modèle chargé

**Fichiers :** `modules/face_engine.py`, `bootstrap.py`
**Test :** `python -c "import cv2"` dans le venv → OK
**Critère :** 0 crash d'import, 0 fuite numpy (PYTHONPATH vide)

---

## Volume 62 — Détection de présence
**Objectif :** savoir si quelqu'un est devant la machine.

**Actions :**
- Capteur : caméra + détection visage/corps (yunet 2023mar onnx)
- États : absent / présent / inconnu, avec timestamp
- API : `presence.status` → événements (ntfy si changement)
- Résilience : 3 frames consécutives pour confirmer (anti-faux positif)

**Fichiers :** `modules/presence.py`, `core/events.py`
**Test :** présence simulée (image) → détection < 2 s
**Critère :** précision > 95 %, 0 faux positif prolongé

---

## Volume 63 — Capture caméra (MJPEG)
**Objectif :** flux vidéo local vers l'UI.

**Actions :**
- Serveur MJPEG local (FastAPI/uvicorn) : caméra → navigateur
- Latence faible (< 200 ms), buffer court
- Vue dans Gaia-Opal (onglet supervision)
- Sécurité : accès LAN uniquement (firewall)

**Fichiers :** `modules/capture.py`, `core/stream.py`
**Test :** ouvrir le flux dans le navigateur → image fluide
**Critère :** 15+ FPS, latence < 250 ms, 0 crash caméra

---

## Volume 64 — Pipeline vidéo ffmpeg
**Objectif :** enregistrement et traitement robustes.

**Actions :**
- Wrapper ffmpeg : toujours `text=True, encoding='utf-8', errors='replace'`
- Enregistrement sur événement (mouvement, présence)
- Rotation des fichiers, purge des anciens
- Gestion des erreurs (codec, chemin) sans crash

**Fichiers :** `modules/video.py`, `core/subprocess_utils.py`
**Test :** enregistrer 60 s → fichier lisible + log propre
**Critère :** 0 UnicodeDecodeError (0x88), 0 fichier corrompu

---

## Volume 65 — Réalité augmentée (Twinmotion/Datasmith live)
**Objectif :** scène 3D enrichie par le flux caméra.

**Actions :**
- Capture → texture live dans un maillage (Datasmith/Twinmotion)
- Positionnement : overlay du flux dans la scène Unreal
- Synchronisation caméra (pose estimation)
- Prototype : flux caméra dans un panneau du niveau

**Fichiers :** `modules/ar_bridge.py`, `core/unreal_client.py`
**Test :** flux caméra visible dans Unreal PIE
**Critère :** latence < 500 ms, overlay stable

---

## Volume 66 — Modèles vision (gemma4 sur 4070 Ti)
**Objectif :** compréhension de scène (VLM) sur le nœud Puissance.

**Actions :**
- Ollama : gemma4 (ou similaire) quantifié 4-bit, VRAM OK (12 Go)
- API : `vision.analyze(image) → description/objets`
- Routage : capture (Mini-PC) → analyse (Puissance) via bus
- Cache des résultats par hash d'image

**Fichiers :** `core/vision.py`, `config/gaia.json`
**Test :** image de test → description correcte < 10 s
**Critère :** analyse < 10 s, 0 OOM

---

## Volume 67 — Sécurité caméra
**Objectif :** pas de fuite de flux.

**Actions :**
- Flux accessible uniquement depuis 10.0.0.0/24 (firewall)
- Auth token sur le flux (rotation quotidienne)
- Pas d'enregistrement permanent par défaut (opt-in)
- Logs d'accès au flux

**Fichiers :** `scripts/security/camera.ps1`, `modules/capture.py`
**Test :** accès depuis une IP hors LAN → bloqué
**Critère :** 0 accès non autorisé, 0 flux public

---

## Volume 68 — Multi-caméra & synchronisation
**Objectif :** plusieurs flux cohérents.

**Actions :**
- Registre des caméras (id, source, résolution)
- Sync temporelle (PTP/NTP local) pour les événements
- Vue mosaïque dans l'UI (2×2)
- Bascule caméra morte → caméra de secours

**Fichiers :** `modules/camera_registry.py`, `gaia_opal.py`
**Test :** 2 caméras simulées → mosaïque + événements alignés
**Critère :** drift < 50 ms, bascule auto < 2 s

---

## Volume 69 — Pré-processing images
**Objectif :** qualité d'entrée constante.

**Actions :**
- Normalisation : luminosité, contraste, redimensionnement
- Debruitage léger (bruit faible coût)
- Rotation/exif corrigés
- Pipeline configurable par caméra (gc.cfg)

**Fichiers :** `core/image_utils.py`
**Test :** 10 images sombres → sortie normalisée
**Critère :** amélioration mesurable, coût < 10 ms/frame

---

## Volume 70 — Benchmark vision
**Objectif :** métriques objectives.

**Actions :**
- Suite : précision face (TP/FP), présence (latence), VLM (exactitude)
- Dataset local de référence (images étiquetées)
- Rapport comparatif : modèles, quantisations, latence
- Alerte si dégradation > 10 % après un changement

**Fichiers :** `tests/vision/`, `BENCHMARK-BOUCLE-latest.md`
**Test :** bench complet → rapport JSON
**Critère :** bench rejouable < 10 min, 0 régression non signalée

---

---

## Mapping V62 vs V66 (recadrage `vision_analyze_image`)

Le pipeline `vision_analyze_image(image_path, model='gemma3-4b-vision')` livré dans
`modules/vision_engine.py` répond au **Volume 66 — Modèles vision** (VLM maison,
gemma3-4b-vision sur le nœud Puissance), et **NON** au Volume 62.

- **V62** = Détection de présence (`modules/presence.py`) : savoir si quelqu'un est
  devant la machine (états absent / présent / inconnu, événements ntfy).
- **V66** = Modèles vision (`vision.analyze(image) → description/objets`) : analyse
  d'image via VLM (gemma3-4b-vision, fallback `/api/chat` natif Ollama).
  `vision_analyze_image` en est l'implémentation UI-ready (sim mode
  `GAIA_VISION_BACKEND=sim` → `ok=True` avec structure
  `{ok, description, objects:[{label,conf}], confidence_avg}`).

> Note : la doc initiale numérotait le pipeline image→analyse en V62 par erreur.
> Correct ici : V62 = présence, V66 = modèles vision.

---

**Validation palier VII :** face + présence + flux stables 72 h, bench vision documenté.
