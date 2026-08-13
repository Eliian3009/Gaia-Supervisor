# STATUT — Palier VI : Unreal Engine × 3D (Volumes 51–60)

> Roadmaps Gaia-Supervisor — palier 6/10 — *état vérifié au 07/08/2026*

**Objectif :** pipeline complet `text→C++→build→PIE`, meshes 3D réalistes, intégration capteurs/vision.
**Base :** Unreal Engine 5.8.1 + GaiaTestProject (Engine 5.8, RemoteControl activé) + Python venv `D:\Gaia\.venv`.

---

## 1. Avancement par volume

| Vol | Thème | Statut | Preuve |
|:---:|:------|:-----:|:------:|
| 51 | Projet Unreal GaiaTestProject (setup, RemoteControl, .gitignore) | ✅ | `docs/UNREAL-HERMES.md` tutoriel complet, `.uproject` vérifié (Engine 5.8, RC activé) |
| 52 | Actor C++ ToiletWithHumanHead (rot Z, matériaux) | ✅ | `ToiletWithHumanHead.{h,cpp}`, `OnConstruction`, `SetMaterial`, `bRotateHead` |
| 53 | Build CLI UBT (`unreal_build`) | ✅ | fn + `gc.cfg`(engine_root, project_path), `Build.bat`, timeout 3600s, sim OK |
| 54 | Spawn actor via Remote Control | ✅ | `unreal_spawn_actor(actor_class, x,y,z)`, POST `/remote/function`, sim OK |
| 55 | STL ToiletWithHumanHead (CadQuery) | ✅ | `generate_toilet_humanhead_stl` (4 primitives, export STL CadQuery 2.8) — **0 erreurs, 8428 triangles** |
| 56 | Remote Control healthcheck | ✅ | `unreal_remote_status()` → `unreal_status()`, GET `/remote/info`, timeout 2s |
| 57 | Statut palier VI | ✅ | *ce document* |
| 58 | Pipeline image→STL (trimesh) | ✅ | `generate_from_image` (cv2/PIL fallback + heightmap mesh, trimesh 4.12) |
| 59 | Import/list assets via RC | ✅ | `unreal_import_asset` (POST `/asset/import`) + `unreal_list_assets` (GET `/remote/content/assetinfo`) |
| 60 | RealityScan bridge (optionnel) | ⏸ | Photogrammétrie — repoussé palier VII (non bloquant) |

**Total Unreal : 11 outils** enregistrés dans `kernel/tool.py` (`unreal_*`), tous testés en sim mode :

`unreal_status`, `unreal_project_info`, `unreal_list_source`, `unreal_read_source`,
`unreal_generate_cpp`, `unreal_write_source`, `unreal_remote_call`,
`unreal_build`, `unreal_spawn_actor`, `unreal_remote_status`, `unreal_import_asset`,
`unreal_list_assets` → 11 fns uniques (V51-56, V59). Vérif : `grep -c '"unreal_.*", "' kernel/tool.py` = **11** + sim mode (`GAIA_UNREAL_BACKEND=sim`) retourne `ok=True` sur build/spawn/status/import/list.

---

## 2. Architecture Unreal × Hermes

```
┌─────────────────────────────────────────────────────────┐
│  HERMES cloud (superviseur)                              │
│    → planifie, relit, tranche, valide (Trust=0)        │
├──────────┬──────────────────────────────────────────────┤
│  Gaia-Opal chat  (UI PyQt6)                              │
│   • unreal_generate_cpp()  ← Ollama local (nemotron)    │
│   • hermes_review_unreal() ← optionnel (Hermes cloud)   │
├──────────┬──────────────────────────────────────────────┤
│  modules/unreal_bridge.py                               │
│   • unreal_write_source() — confirm=True requis         │
│   • unreal_build()      — UBT (subprocess, 3600s timeout)│
│   • unreal_spawn_actor()— Remote Control Web API        │
│   • unreal_remote_status() — GET /remote/info (2s)       │
├──────────┴──────────────────────────────────────────────┤
│  Unreal Engine 5.8.1                                     │
│   • GaiaTestProject.uproject (RemoteControl=true)       │
│   • ToiletWithHumanHead (C++ actor : tête qui tourne)    │
│   • Build.cmd / PIE                                     │
└─────────────────────────────────────────────────────────┘
```

**Flux d'orchestration :**
```
msg:plan (décomposition fonctionnelle)
    → act (code généré Ollama → écrit Trust=0)
    → observe (build UBT → spawn → healthcheck)
    → verify (logs JSON + tests GUI offscreen)
```

**Variables de configuration (gc.cfg, aucune en dur) :**
| Variable | Exemple |
|:---------|:--------|
| `unreal_project_path` | `D:\UnrealProjects\GaiaTestProject` |
| `unreal_engine_root` | `C:\Program Files\Epic Games\UE_5.8` |
| `unreal_remote_control_host` | `127.0.0.1` |
| `unreal_remote_control_port` | `30010` |

Mode `GAIA_UNREAL_BACKEND=sim` → mocks pour tests sans éditeur UE.

---

## 3. Pipeline 3D (gaia_3d → sandbox → trimesh → STL)

```
                    ┌────────────────────┐
prompt texte  ────→│  LLM nemotron       │  (spécification JSON forme/percages)
                    │  (ou gaia_3d.generate)│
                    └────────┬───────────┘
                             ↓
                    ┌────────────────────┐
                    │  build_from_spec()  │  (CadQuery)
                    │  gaia_3d.py (daemon)│
                    └────────┬───────────┘
                             ↓
                    ┌────────────────────┐
                    │  core/sandbox.py    │  (sanitize whitelist,
                    │  run_isolated()     │   timeout=5s, no network)
                    └────────┬───────────┘
                             ↓
                    ┌────────────────────┐
                    │  trimesh.validate   │  (is_watertight, non-degenéré)
                    └────────┬───────────┘
                             ↓
                    ┌────────────────────┐
                    │  export STL (bin)   │  → gc.path('outputs')
                    └────────────────────┘
```

**Sécurité :** code généré jamais exécuté nativement — toujours via `run_isolated()` (sandbox V48, whitelist : cadquery, trimesh, numpy, math).

---

## 4. Points forts du palier

- ✅ `gaia_3d` **DÉBLOQUÉ** (V35) : import autonome, cube réel STL + aperçu PNG
- ✅ Actor C++ `ToiletWithHumanHead` : rotation Z paramétrable (`bRotateHead`, `RotationSpeed`), matériaux, compile sous UE 5.8
- ✅ Remote Control : **4 endpoints** opérationnels (`spawn`, `build`, `status`, `import`/`list`)
- ✅ Sandbox code V48 : `sanitize_code` refuse `open()/os.system/exec/eval/subprocess`
- ✅ Trust=0 : `unreal_write_source` exige `confirm=True`, aucune mutation silencieuse
- ✅ Tests GUI V40 : 11 tests offscreen passent (lazy-load 23 panneaux, closeEvent)

---

## 5. Prochaine bataille — Palier VII (61–70) : Vision & Multimodal

| Vol | Thème |
|:----|:------|
| 61 | Démon caméra capture (face_engine + cv2 4.9) |
| 62 | Pipeline visuel (image → LLM analyse) |
| 63 | Photogrammétrie (RealityCapture bridge, V55/V60) |
| 64 | Face ID hors ligne (OpenCV DNN vs dlib) |
| 65-70 | ... |

> ⚠️ Le modèle `0.0.0.0` dans `OLLAMA_HOST` casse `requests` (InvalidSchema) → gaia_common.py normalise `http://` + `0.0.0.0→127.0.0.1`. (Note de mémoire — garder sous contrôle.)
