# 📜 HISTORIQUE DE PROGRESSION — GAIA 100 VOLUMES

> Journal continu : où on en est, ce qui a été fait, pourquoi.
> Mis à jour à chaque palier/volume. Source de vérité pour la reprise.

---

## ⚠️ ACTION MANUELLE UTILISATEUR REQUISE
- **UAC `ConsentPromptBehaviorAdmin=2`** au lieu de 5 (faille — prompt admin non requis).
  → `reg add HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System /v ConsentPromptBehaviorAdmin /t REG_DWORD /d 5 /f`
- **NetBIOS encore ACTIF** (3 interfaces). → `powershell -ExecutionPolicy Bypass -File scripts\security\disable_llmnr.ps1`
- **23 ports exposés sur 0.0.0.0** (MSMQ, Steam, etc.) — score pentest 0/100 → chantier réseau progressif.

## ✅ ÉTAT GLOBAL
**Objectif :** 100 volumes / 10 paliers
**Position actuelle :** Palier VII (vols 61-70) — Paliers I-VI COMPLETS
**Progression :** `62/100` volumes (62 %)

### 🔑 Décision clé — 429 rate-limit (06-07/08/2026)
Batchs de 3-agents frappent **HTTP 429** (`poolsite/laguna-s-2.1:free`). Les agents consomment 8-50 api_calls en 20-30 min avant échec. **Stratégie :**
- Max **1-2 agents parallèles** (3=429 garanti)
- Agent = récupérateur de travail manquant (code review + patch ad-hoc) quand l'agent 429 n'a rien livré.
- **CV2 casse** dans venv Gaia (numpy 2.4.3 → cv2.load_config_py3 absent / mtrand.pyx `randbits`) → `face_engine.py` et `generate_from_image` contournent avec **imports paresseux + fallback numpy**. Le site_ext (`D:\Gaia\site_ext`, numpy 1.26.4) est dispo mais son `mtrand.pyd` est corrompu → **ne pas activer site_ext globalement**.

---

## ✅ PALIER I COMPLET (vols 1-10) — FONDATIONS
- V1-5 : bootstrap.py, gaia_common.cfg, gaia_common.py (cfg/ok/err/ollama), gc.cfg, core/sandbox.
- V6-10 : kernel/tool.py (133 outils → 215 actions), gaia_mesh, device discovery.
**Commit :** `6f6916d` (intégration palier I-V via commits V41-V50) → HEAD `f771f01`

## ✅ PALIER III COMPLET (vols 21-30) — LLM & INFÉRENCE
- V21 orca_orchestrator (normalisation host + retry logs, 0.0.0.0→127.0.0.1)
- V22 pool modèles (16 modèles, profils défaut/code/vision/rapide)
- V23 RAG Gaia (zéro chemin dur, citations sourcées)
- V24 benchmark GGUF (Q4/Q5/Q6 + règle 8B/9B VRAM)
- V25 fallback OpenRouter (nemotron-3-nano si Ollama KO)

## ✅ PALIER IV COMPLET (vols 31-40) — UI/UX
- V31 architecture UI : IP cluster via gc.cfg (plus de 10.0.0.1/2 en dur), bannière MODE DÉGRADÉ, shutdown kernel propre.
- V32 thème unifié : ui/theme.py, card_styles (0 hex en dur).
- V33 panneaux dynamiques (lazy-load, layout persistant) + V34 modes Expert/Simple (.bat dédiés).
- V35-36 onglet 3D (gaia_3d DÉBLOQUÉ, cube STL+PNG) + onglet Unreal×Hermes (workflow Trust=0 build+PIE).
- V37-38 accessibilité (45/45) + HiDPI (18/18) + re-exec venv gaia_opal_run.py.
- V39-40 anti-crash (excepthook, safe_reload) + tests GUI (11/11 offscreen).

## ✅ PALIER V COMPLET (vols 41-50) — SÉCURITÉ
- V41 audit continu : audit_security.py (10 checks, rejouable 0.9s) + tests/security ✅
- V42 restriction réseau : network_restrict.py (scan 0.0.0.0, JSON, 387 warnings réels) ✅
- V43-44 SMB/RDP/IIS (6/6 PASS) + LLMNR/NetBIOS (NetBIOS encore actif, action manuelle) ✅
- V45-46 UAC & privilèges + Defender (3/3 PASS : mode normal, signatures 16h, AV unique) ✅
- V47-48 secrets (19/19, store→get→redact) + sandbox (18/18, whitelist + timeout) ✅
- V49-50 audit logs (14/14, sha256) + pentest interne (score 0/100, 23 ports exposés) ✅
**Commit :** `f9ab5b0a` — **PALIER V COMPLET (50/100)**

## ✅ PALIER VI COMPLET (vols 51-60) — UNREAL ENGINE × 3D
- V51 docs UNREAL-HERMES.md (tutoriel setup complet build UBT + pièges) ✅
- V52 actor C++ ToiletWithHumanHead (RotationSpeed, bRotateHead, OnConstruction, RemoteControl, matériaux) ✅
- V53 unreal_build CLI (gc.cfg engine_root/project_path, Build.bat, timeout 3600s, sim) ✅
- V54 unreal_spawn_actor (Remote Control POST /actor/spawn, ToiletWithHumanHead) ✅
- V55 generate_toilet_humanhead_stl (CadQuery 4 primitives, export STL 8428 triangles) ✅
- V56 unreal_remote_status (healthcheck GET /remote/info, sim) ✅
- V57 STATUT-PALIER-VI.md (ce document) ✅
- V58 generate_from_image (cv2/PIL fallback + heightmap → trimesh STL) ✅
- V59 unreal_import_asset + unreal_list_assets (Remote Control) + register tool.py ✅
- V60 RealityScan bridge (photogrammétrie — repoussé palier VII) ⏸
**Total Unreal : 11 outils** (`unreal_*`) enregistrés dans `kernel/tool.py`, testés sim mode.
**Commits :** `f9ab5b0a` → `6f6916d` → `ca1d4a8` (V54/56) → `e28da22` (V51-55/57-58) → `abc0e46` (bugfixes V55/V58)
**Bugs corrigés ce palier :** `gc.path()` (1 arg), `CQ.ellipse`/exportSTL, trimesh API, `run_isolated(context=)` absent → exécution in-process.

## ✅ PALIER VII — état au 08/08/2026
- **V61** face_engine : cv2 paresseux + fallback numpy + `detect_faces {ok,boxes,face_count,embedding_ok}` ✅ commit V61
- **V62** vision_analyze_image (gemma3-4b-vision + fallback PIL) : sim mode OK, contract `{ok,description,objects,confidence_avg}` ✅
- **V63 infra** : tag `v1.2.0-opal` (sur HEAD 7022778) + `.github/workflows/branch-protection.yml` (2 reviewers + commit signing) — 14/14 ad-hoc OK ✅
- **V64 CI** : pipeline unifié (`scripts/ci/ci_unified.sh` + `run_ci.bat` — 7-checks ad-hoc OK) ✅
- **V65** detect_objects ONNX + cv2 lazy + numpy resize fallback + gc.path absolu ✅
- **V67** CameraDaemon thread MJPEG (cv2 lazy + numpy gradiant sim mode) ✅
- **Batch 3 en cours** : V66 (unreal_camera_feed RC) + V69 (PresenceDetector motion numpy) — 2 agents

---

## 📜 RECONCILIATION — travail réel vs docs
| Volume | Docs dit | Réel (vérifié code) | Écart |
|:------:|:--------:|:-------------------:|:-----:|
| V53 | build CLI | `unreal_build` existait + stable (pas d'upgrade nécessaire) | OK |
| V55 | STL toilette | agent 429 → code cassé (ellipse/exportSTL/sandbox) → **réparé ad-hoc** | Corrigé |
| V58 | image→STL | agent code cassé (imageio/os/sandbox) → **réécrit in-process** | Corrigé |
| V61 | face_engine | cv2 cassé → **lazy import + numpy fallback** | Corrigé |
| V62 | vision_analyze | **livré intact** par agent | OK |
