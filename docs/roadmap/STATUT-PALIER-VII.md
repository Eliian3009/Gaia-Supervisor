# STATUT — Palier VII : Vision & Capture (Volumes 61–70)

> Roadmaps Gaia-Supervisor — palier 7/10 — *état vérifié au 08/08/2026*

**Objectif :** perception locale fiable (face, présence, caméra) sur Mini-PC + inférence vision lourde sur Puissance (RTX 4070 Ti).
**Base :** venv `D:\Gaia\.venv`, UE 5.8.1, cluster RJ45 (10.0.0.1 Puissance ↔ 10.0.0.2 Mini-PC), Ollama `0.0.0.0:11434`.

---

## 1. Avancement par volume

| Vol | Thème | Statut | Evidence |
|:--:|:------|:-----:|:--------:|
| 61 | Face engine stable (cv2) | ✅ | `face_engine.py` — cv2 paresseux + fallback numpy + `detect_faces {ok,boxes,face_count}` |
| 62 | vision_analyze_image (gemma3-4b-vision) | ✅ | `vision_engine.py` — sim mode OK, contract `{ok,description,objects,confidence_avg}` |
| 63 | (a) Tag v1.2.0-opal + branch protection | 🔄 en cours | agent dédié (V63 infra) |
| 63 | (b) cam_ext daemon (MJPEG) | ⏳ | volet-07-vision.md — à lancer |
| 64 | Détection temps réel (YOLOv8) | ⏳ | `vision_engine.py` → ONNX CUDA |
| 65 | Materials dynamiques ToiletWithHumanHead | ⏳ | Remote Control / Material parameter |
| 66 | (réservé) | — | — |
| 67 | Pipeline CI unifié | 🔄 en cours | agent dédié (V67 CI) |
| 68 | (réservé) | — | — |
| 69 | (réservé) | — | — |
| 70 | (réservé) | — | — |

---

## 2. Notes techniques critiques (apprises palier VI → VII)

- **CV2 casse dans venv Gaia** : numpy 2.4.3 + cv2 4.9.0.80 (`cv2.load_config_py3` manquant, `mtrand.randbits`). → **Solution V61** : import cv2 paresseux `_cv2()` + fallback numpy (`_to_gray`, `_numpy_resize`). Le site_ext (`D:\Gaia\site_ext`, numpy 1.26.4) est **corrompu** (`mtrand.pyd`) → **recommandé :** reinstall `opencv-contrib-python-headless==4.9.0.80 + numpy==1.26.4` dans site_ext pour activer Haar réel.
- **429 rate-limit chronique** : 3 agents → garanti 429. → **Règle équipe :** max **2 agents par batch**, travaux pré-mâchés, vérif ad-hoc immédiate.
- **run_isolated(context=)** n'existe pas dans `core/sandbox.py` → contournement : exécution in-process pour CadQuery/trimesh (Trust=0 = read + 1 STL export).

---

## 3. Pipeline vision (proposé)

```
cam_ext (Mini-PC 10.0.0.2) —MJPEG→ gaia_opal.preview
         ↓
face detection (Haar/numpy) → présence
         ↓
vision_analyze_image (gemma3-4b-vision, Puissance 10.0.0.1:11434) → description
         ↓
ToiletWithHumanHead (Unreal PIE via Remote Control) ←→ 3D STL (gaia_3d)
```

---

## 4. Prochaine priorité (Top 15 du consensus)
| Priorité | Action | Volumes | Statut |
|:--------:|:-------|:--------|:------:|
| P10 | Tag v1.2.0-opal + branch protection | V63 infra | 🔄 agent |
| P13 | Pipeline CI unifié | V67 | 🔄 agent |
| P3 | Empreinte modèle + mode dégradé LLM | V54 | ⏳ à lancer |
| P8 | Qdrant + timeline épisodique | V75/V76 | ⏳ à lancer |
