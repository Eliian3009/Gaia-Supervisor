# VOLET VI — UNREAL ENGINE & 3D (Volumes 51–60)

> Roadmap développement Gaia-Supervisor — palier 6/10
> Objectif : pipeline complet text→C++→build→PIE, meshes réalistes, photogrammétrie. Base : UE 5.8.1 + GaiaTestProject compilé.

---

## Volume 51 — Projet Unreal GaiaTestProject
**Objectif :** projet de référence stable.

**Actions :**
- Consolider `D:\UnrealProjects\GaiaTestProject` : .uproject Engine 5.8, RemoteControl activé
- Structure Source/ (Target.cs explicites, module GaiaTestProject)
- Git : versionner le projet (sauf Intermediate/, Binaries/, Saved/)
- Documentation de setup : docs/UNREAL-HERMES.md

**Fichiers :** `D:\UnrealProjects\GaiaTestProject\`, `docs/`
**Test :** `git clone` → build → éditeur s'ouvre
**Critère :** projet reproductible sur une machine neuve

---

## Volume 52 — Actor C++ ToiletWithHumanHead
**Objectif :** premier actor Gaia, compilé et animé.

**Actions :**
- Actor existant compilé (dll 92 KB OK) : ToiletMesh (cylindre) + HumanHeadMesh (sphère)
- Rotation Z paramétrable (`RotationSpeed`, `bRotateHead`)
- Ajouter : spawn via Remote Control, matériaux de base
- Remplacer les primitives par le mesh réaliste (Volume 55)

**Fichiers :** `Source/GaiaTestProject/Public/ToiletWithHumanHead.h`, `Private/ToiletWithHumanHead.cpp`
**Test :** spawn en scène → tête tourne
**Critère :** actor stable en PIE, 0 crash

---

## Volume 53 — Remote Control API
**Objectif :** piloter l'éditeur depuis Hermes/Gaia.

**Actions :**
- Activer le plugin RemoteControl (fait dans .uproject)
- Configurer l'endpoint HTTP (port 30010) + générer le contrôleur
- `unreal_remote_call` : exécuter des commandes console (spawn, set actor)
- Garder l'éditeur ouvert pendant les sessions Hermes

**Fichiers :** `core/unreal_client.py`, `config/gaia.json`
**Test :** `curl http://127.0.0.1:30010/...` → réponse JSON
**Critère :** spawn d'actor à distance < 1 s

---

## Volume 54 — Build UBT fiable
**Objectif :** compilation reproductible en CLI.

**Actions :**
- Environnement : .NET 10 + VS2022 BuildTools C++ (installés ✅)
- Commande standard : `UnrealBuildTool GaiaTestProjectEditor Win64 Development`
- Pièges résolus : Target.cs explicites, `bOverrideBuildEnvironment=true`, V7
- Script `build_unreal.bat` wrapper + log

**Fichiers :** `scripts/build_unreal.bat`, `docs/`
**Test :** build propre + build incrémental < 1 min
**Critère :** build reproductible, 0 erreur

---

## Volume 55 — Mesh réaliste (gaia_3d → STL)
**Objectif :** toilette + tête humaine en vrai mesh importable.

**Actions :**
- Corriger `gaia_3d` : PYTHONPATH avec `core/` (gaia_common) + venv `D:\Gaia\.venv`
- Générer : `toilet_base.stl`, `toilet_tank.stl`, `toilet_seat.stl`, `human_head.stl`
- Daemon CAD chaud (CadQuery) — pas de re-spawn à chaque génération
- Importer dans UE et remplacer les meshes de l'actor

**Fichiers :** `modules/gaia_3d.py`, `D:\Gaia\models\`
**Test :** génération → STL > 100 KB, imprimable (watertight)
**Critère :** 4 STL générés < 60 s (daemon chaud)

---

## Volume 56 — Import assets (Datasmith/Twinmotion)
**Objectif :** scènes réalistes depuis des sources externes.

**Actions :**
- Plugin Datasmith Twinmotion Content (UE 5.1–5.4 ; 2024.1+ intégré)
- Import : .udatasmith, .fbx, .obj depuis RealityScan/Twinmotion
- Pipeline : source → Datasmith → UE → actor Gaia
- Nettoyage des assets (LOD, collisions)

**Fichiers :** `core/datasmith_client.py`, `config/gaia.json` (twinmotion)
**Test :** import .udatasmith → mesh visible en scène
**Critère :** import < 2 min pour 100 Mo, 0 erreur

---

## Volume 57 — Photogrammétrie (RealityScan)
**Objectif :** objets réels → 3D.

**Actions :**
- RealityScan 2.2 (détecté) : photos → maillage + textures
- Export : FBX/OBJ → Datasmith → UE
- Workflow Gaia : « scan → import → place dans le niveau »
- QC : densité du maillage, échelle réelle

**Fichiers :** `core/realityscan_client.py`, `docs/`
**Test :** scan de test (10 photos) → mesh importable
**Critère :** scan→UE < 10 min pour un objet simple

---

## Volume 58 — Play In Editor (PIE)
**Objectif :** pipeline complet 6 étapes automatisé.

**Actions :**
- Workflow Trust=0 : Génération → Revue Hermes → Validation user → Écriture → Build → PIE
- Script PIE : lancer l'éditeur en mode jeu, vérifier l'actor
- Capture d'écran automatique (preuve visuelle)
- Rapport : build OK, actor présent, PIE stable

**Fichiers :** `core/unreal_pie.py`, `scripts/`
**Test :** commande « compile unreal » → build + PIE + capture
**Critère :** pipeline complet < 5 min, preuve visuelle fournie

---

## Volume 59 — LOD & performance
**Objectif :** scènes fluides même sur Mini-PC.

**Actions :**
- Génération de LODs pour les meshes importés (25/50/100 %)
- Occlusion culling, nanite où applicable
- Texture streaming, budget VRAM
- Bench : FPS en PIE avant/après

**Fichiers :** `scripts/unreal_optimize/`
**Test :** scène de test → FPS mesuré
**Critère :** +50 % FPS sans perte visuelle visible

---

## Volume 60 — Tests 3D automatisés
**Objectif :** la 3D ne casse jamais silencieusement.

**Actions :**
- Smoke test : build + spawn + PIE + capture (ad-hoc, purgé après)
- Test de régression des STL (volume, verts)
- Test Remote Control : commande → effet vérifié
- Journal : `D:\Gaia\logs\unreal_test.log`

**Fichiers :** `tests/3d/`, `modules/gaia_3d.py`
**Test :** suite complète → exit 0
**Critère :** suite verte < 10 min, 0 régression

---

**Validation palier VI :** pipeline complet 6 étapes opérationnel + mesh réaliste importé.
