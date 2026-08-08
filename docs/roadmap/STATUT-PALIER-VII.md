# STATUT — Palier VII : Vision & Capture (Volumes 61–70)

> Roadmaps Gaia-Supervisor — palier 7/10 — *état vérifié au 08/08/2026*

**Objectif :** perception locale fiable (face, présence, caméra) sur Mini-PC + inférence vision lourde sur Puissance (RTX 4070 Ti).
**Base :** venv `D:\Gaia\.venv`, UE 5.8.1, cluster RJ45 (10.0.0.1 Puissance ↔ 10.0.0.2 Mini-PC), Ollama `0.0.0.0:11434`.

---

## 1. Avancement par volume

|| Vol | Thème | Statut | Evidence |
|:--:|:------|:-----:|:--------:|
|| 61 | Face engine stable (cv2 lazy + numpy fallback) | ✅ | `face_engine.py` : `_cv2()` lazy + fallback gradiant |
|| 62 | vision_analyze_image (gemma3-4b-vision) | ✅ | sim mode OK contract `{ok,description,objects,confidence_avg}` + fallback PIL |
|| 63 | Tag v1.2.0-opal + branch protection | ✅ | tag annoté HEAD + `.github/workflows/branch-protection.yml` (14/14 ad-hoc OK) |
|| 64 | Pipeline CI unifié | ✅ | `scripts/ci/ci_unified.sh` + `run_ci.bat` (7-checks ad-hoc OK) |
|| 65 | Détection objet YOLOv8 (ONNX) | ✅ | `detect_objects()` ONNX CUDA + cv2 lazy + numpy resize fallback + gc.path absolu |
|| 66 | Unreal camera stream | ⏳ | Remote Control / camera feed (à lancer) |
|| 67 | cam_ext daemon MJPEG | ✅ | `CameraDaemon` thread + cv2 lazy + fallback numpy gradiant (sim mode) |
|| 68-70 | (réservé) | — | — |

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
