# Gaia-Supervisor — Feuille de route du projet

> Compagnon IA **100% local / offline / privé** qui accompagne au quotidien :
> détection entrées/sorties, agenda familial, accompagnateur de projets,
> adapté à la personne. Voix STT/TTS local (micro + enceintes) en Milestone 3.
>
> **Principes** : robustesse > performance brute · sécurité défensive uniquement ·
> pragmatique (bénéfice/perte, pas radin sur l'espace disque).
> **Stockage** : code sur `C:\` (vault) · runtime + données (visages/archives) sur `D:\`.

---

## État global

| Milestone | Objectif | Statut |
|-----------|----------|--------|
| **M1** | Supervision caméra local (flux MJPEG + vision) | 🟢 **Livré + vérifié** |
| **M2** | Reconnaissance faciale locale (A2: OpenCV DNN) | 🟡 **En cours — moteur créé, détection NON vérifiée** |
| **M3** | Voix STT/TTS local (micro + enceintes) | ⚪ À faire |
| **M4** | Agent quotidien (agenda, entrées/sorties, dialogue) | ⚪ À faire |

---

## M1 — Supervision caméra (🟢 terminé)

- Serveur web local FastAPI sur `127.0.0.1:8001`
- Flux MJPEG via FFmpeg (pipe stdout → thread lecteur → `multipart/x-mixed-replace`)
- UI style Hermes (sombre, accent orange), boutons Démarrer/Arrêter/Plein écran/Snapshot/Qualité auto
- Vision `@vision` (gemma4:12b via Ollama) — correction du décrochage base64
- Gestionnaire de périphériques (caméras/micros/enceintes)
- Garde-fou anti-serveur-fantôme (refuse le démarrage si port pris)
- **Vérif** : batterie `tests/benchmark.py` = **8/8 verts**

---

## M2 — Reconnaissance faciale (🟡 en cours)

### Choix validé
- **Option A2** : OpenCV DNN faceNet (embeddings 128-d, clustering par individu)
  - Raison : dlib (A1) n'a pas de wheel Windows précompilé → build CMake qui foire.
  - A2 = wheel officiel, zéro build, 100% local/sûr.

### Architecture mise en place
- Venv isolé `D:\Gaia\.venv` (Python 3.11)
  - ⚠️ **Piège** : `PYTHONPATH` global fuit le venv Hermes (cv2 5.0).
    Lancer avec `PYTHONPATH=` (vider) pour utiliser cv2 4.9 du venv Gaia.
  - Packages : `opencv-contrib-python==4.9.0.80` (Caffe/Torch), `numpy==1.26.4`,
    `fastapi`, `uvicorn`, `requests`
- Poids faceNet dans `D:\Gaia\models\`
  - `res10_300x300_ssd_iter_140000.caffemodel` (détection)
  - `deploy.prototxt` (config détection)
  - `openface_nn4.small2.v1.t7` (embeddings 128-d)
- `face_engine.py` créé :
  - `detect_faces(frame)` → visages + embeddings
  - `identify(embedding)` → nom connu ou `inconnu_N` (similarité cosinus, seuil 0.55)
  - `register(nom, embedding)` → dialogue d'identification
  - `save_unknown(frame, id)` → capture dans `D:\Gaia\faces\unknown\`
  - `registry.json` → index des individus (dans `D:\Gaia\faces\`)

### ✅ Vérifié
- Chargement des 2 réseaux (détection + embeddings) : OK (cv2 4.9 contrib, Caffe/Torch présents)
- Environnement isolé fonctionnel (sans fuite Hermes)

### ❌ NON vérifié (bloqueur)
- **Détection sur image réelle** : la webcam `UVC HD Camera` renvoie une frame
  **noire (luminance ~0.5)** dans tous les tests automatiques → 0 visage détecté.
  - OpenCV `VideoCapture(0)` ne capte pas cette caméra (noir).
  - Le flux FFmpeg du serveur filme bien (luminance 70 prouvée hier), mais au
    moment des tests auto l'image était noire (exposition/caméra pas prête).
- **Pour débloquer** : tester sur une photo de toi (.jpg) OU quand tu es devant
  la caméra (lumière allumée) et relancer la vérif ad-hoc.

### Prochaines étapes (M2)
1. **Vérifier la détection** (photo de toi ou caméra live exposée)
2. Brancher `face_engine` dans `supervisor.py` :
   - Détection de mouvement (diff frames) → déclenche la vision auto
   - Au mouvement : détecte visage → embedding → `inconnu_N` ou match connu
   - Sauvegarde capture + embedding dans `D:\Gaia\faces\`
3. Dialogue d'identification (tu confirmes « c'est Paul » → je note dans vault)
4. UI : afficher le nom + cadre vert sur le visage

---

## M3 — Voix STT/TTS (⚪ à faire)
- Micro (STT local) + enceintes (TTS local)
- Modèles locaux (ex: whisper.cpp pour STT, Piper/Coqui pour TTS)
- Dépend de M2 (l'agent « écoute »)

---

## M4 — Agent quotidien (⚪ à faire)
- Agenda familial, détection entrées/sorties, accompagnateur projets
- Mémoire locale (vault) des individus connus
- Adaptation à la personne

---

## Arborescence
```
C:\Users\sangoku\Documents\Gaia-Vault\03-Projects\Gaia-Supervisor\
├── supervisor.py          (serveur M1 + hook M2 à venir)
├── devices.py             (périphériques)
├── face_engine.py         (M2 : moteur reconnaissance)
├── tests\benchmark.py     (batterie 8/8 verts)
├── ROADMAP.md             (ce fichier)
└── static\

D:\Gaia\                    (runtime + données, isolé du vault)
├── .venv\                 (env Python isolé M2)
├── models\                (poids faceNet)
├── faces\
│   ├── known\             (tes références : paul/, sangoku/...)
│   ├── unknown\           (captures inconnues)
│   └── registry.json      (index individus)
└── archive\               (archivage long terme)
```

---

## Légende statut
🟢 Livré/vérifié · 🟡 En cours · ⚪ À faire
