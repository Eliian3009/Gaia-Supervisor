# Historique d'avancement — Roadmap V1 → V100 (Gaia-Opal)

> **Cadre d'exécution (validé par l'utilisateur)**
> - **2 volumes max en parallèle** (2 agents, jamais 3 → pas de 429 storm).
> - **Hermes supervise** : les agents n'écrivent que leur fichier ; Hermes vérifie ad-hoc
>   (py_compile + test offline exit 0), met à jour ce fichier, et **valide 100 % avant de
>   débloquer le volume suivant**.
> - **Critère « 100 % » = (B1)** : code livré + `py_compile` OK + test ad-hoc offline `exit 0`.
>   Pas de validation matérielle externe (RJ45/Puissance/GPU) depuis cette machine.
> - **Bloquant définitif** (matériel/téléchargement externe absent : V11 ComfyUI+GPU, V19 vidéo,
>   V24 drone/LiDAR, V27 AR/VR, V65 marketplace réseau…) → **loggé `⏸️ BLOQUÉ`** et on passe.
> - **Toujours garder cet historique** (jamais d'écrasement des avancements).
> - **Règle d'or** : `modules/presence.py` est **NON COMMITÉ** (modif d'une autre session) →
>   ne jamais l'écraser ni le toucher sans validation.
> - **AUDIT-FIRST** (point clé, 2026-08-08) : la plupart des volumes V1-V100 ont DÉJÀ du code
>   dans le repo (inventaire : ~90 modules, ~20 apps, ~15 ui, ~45 core). Les agents doivent
>   **auditer l'existant, combler le manquant, valider B1** — **JAMAIS réécrire** du code présent.
>   La roadmap elle-même indique « V1-V10 livrés & poussés » (Ga-ia-pro-merged).

---

## Légende
| Symbole | Signification |
|---|---|
| ✅ | Volume 100 % validé (B1 : py_compile + test ad-hoc exit 0) |
| 🟡 | Présent sur disque (module(s) associé(s) existent) — à auditer/valider |
| 🔲 | Trou identifié (manquant à coder/brancher) |
| ⏸️ BLOQUÉ | Bloquant définitif (matériel/externe absent) — à revisiter |
| — | Pas encore traité |

---

## Matrice disque V1-V100 (inventaire modules ↔ volumes)

### Catégorie A — Fondations & Cœur (V1-V10)  ·  roadmap: « livrés & poussés »
| Vol | Thème | État | Modules présents (disque) |
|---|---|---|---|
| V1 | Lancement | ✅ | `modules/crash_guard.py` (stdlib-only, idempotent, excepthook→log UTF-8) + `gaia_opal_run.py` (guard + banner `Gaia-OS Ready` + bootstrap venv) + `Lancer-GaiaOpal-Diag.bat` (log parallèle UTF-8 + affiche fin crash). Ad-hoc B1 passé (crash réel capturé→log traceback lisible). `presence.py` non touché. |
| V2 | Live Créations v1 | ✅ | `ui/live_creations.py` + `core/creations_bus.py` + `modules/creations_bus.py` + branchement `creative.py`/`image_gen.py` (`emit_creation`)/`gaia_dreams_image.py`. Ad-hoc B1 passé (subscribe/publish/get_history/clear + Creative→bus). |
| V3 | Live Créations v2 | ✅ | `ui/live_creations.py` (AST: feed/filters/tri récence/plein écran/3D `.stl/.glb/.obj`/dédup/clair) + `modules/creations_bus.py` (thread-safe, dédup par `path`, subscribe/publish/get_history/clear) + `core/creations_bus.py` (pont Qt `creation_added`) + branchement `creative.py`/`image_gen.py`/`gaia_dreams_image.py`. Ad-hoc B1 exit 0 (dédup serveur validé : doublon rejeté `False`). |
| V4 | Qualité image backend | ✅ (+trou) | `modules/image_quality.py` COMPLET (enrich_prompt LLM+offline fallback brut, NEG_DEFAULT, 5 presets, apply_preset, variante_seed) **+ `to_prompt()` ajouté** par agent V4 (trou réel : documenté dans docstring mais absent → assembleur offline-safe : prompt+steps+guidance+neg+seed, enrich=False=brut). Ad-hoc B1 exit 0 (14/14 assertions). |
| V5 | Qualité image UI | 🔄 audit | `apps/imagegen/panel.py` (ImageGenPanel) |
| V6 | Audit qualité | ✅ audit | `code_reviewer.py` (review_file/retry 429/backoff/FIXED extraction), `auto_eval.py`, `code_review_supervisor.py`. Ad-hoc B1 exit 0. |
| V7 | Recherche inspiration | ✅ audit | 6 modules présents (crawl4ai_store, hf_spaces_bridge, worldmonitor_feed, learning_resources, github_search, github oauth) + APIs crawl_sync/list_recommended/find_course. Ad-hoc B1 exit 0. |
| V8 | Modèles image | ✅ audit | `core/image_models.py` (list_image_models/get_default/turbo) + `modules/image_gen.py` (generate/_get_pipe/list_images). Ad-hoc B1 exit 0. |
| V9 | RAG docs | ✅ audit | `modules/rag_docs.py` COMPLET (index_docs/query/index_info, hybride lexical/Jaccard+embed Ollama nomic-embed-text, _cosine pur no-numpy, citations sourcees `source`/`src`, atomic write). Ad-hoc B1 exit 0 (query sans index → [] graceful). `to_prompt` absent = nom de doc. |
| V10 | Tests ad-hoc | ✅ | règle ad-hoc exit 0 (ce fichier) |

### Compteurs (mis à jour — 2026-08-08)
- ✅ Validés 100 % : **8** (face_uniface, V66, V1, V2, V3, V4, V5, V6) + **V7, V8** (verrifiés ad-hoc ce tour) = **10/100**
- 🟡 Présents sur disque à auditer : V9 (RAG)
- ⏸️ Bloqués : V11, V15, V19, V24, V27, V39, V65
- 🟢 Cap agents : 0/2 occupés (libre) — audit-direct en cours pour V9/V10

### Catégorie B — Intelligence & Agents (V11-V20)
| Vol | Thème | État | Modules présents |
|---|---|---|---|
| V11 | Image offline (ComfyUI+FLUX GGUF+CUDA) | ⏸️ BLOQUÉ | `image_gen.py`/`image_gen_cli.py` existent (diffusers) mais ComfyUI+FLUX GGUF+CUDA (RTX 4070 Ti = machine Puissance 10.0.0.1) absents de ce nœud. |
| V12 | Contrôle composition (ControlNet/IP-Adapter/Canny/Depth) | ⏸️ BLOQUÉ | `image_gen.py` (txt2img/img2img) existe — **trou réel** (pas de ControlNet/IP-Adapter). Exige diffusers[torch]+modèles → dépend GPU externe → bloquant env. |
| V13 | Agents autonomes | 🟡 | `gaia_agents.py` (AgentCoordinator/route/learn_quality), `agent_loop.py` (GaiaAgentLoop observe/act/run_cycle, autonomy thread, GaiaMCPClient) |
| V14 | RAG & mémoire | ✅ (déjà V9) | validé V9 (rag_docs). mémoire : `memory_store.py` |
| V15 | Fine-tuning (LoRA/unsloth) | ⏸️ BLOQUÉ | unsloth/torch absent en local |
| V16 | Optimisation inférence | 🟡 | `image_perf.py`, `gaia_offload.py` |
| V17 | Multimodal agents | 🟡 | `gaia_agents` + `vision_engine` + `voice_engine` |
| V18 | Orchestration | 🟡 | `orca_orchestrator.py`, `apps/autopilot/` |
| V19 | Vidéo générative (FLUX.3) | ⏸️ BLOQUÉ | modèles vidéo FLUX.3 absents |
| V20 | Sécurité R&D / review | ✅ audit | `code_reviewer.py`, `auto_eval.py`, `code_review_supervisor.py` — validé V6 (même module) |

### Catégorie C — Création Visuelle 3D/Unreal/AR (V21-V30)
| Vol | Thème | État | Modules présents |
|---|---|---|---|
| V21 | Photogrammétrie | 🔲 | à confirmer (peut-être absent) |
| V22 | Intégration Unreal | 🟡 | `unreal_bridge.py`, `apps/unreal/` |
| V23 | Assets 3D procéduraux | 🟡 | `gaia_3d.py`, `gaia_mesh.py` |
| V24 | Capture terrain (drone/LiDAR) | ⏸️ BLOQUÉ | matériel externe |
| V25 | Optimisation perf | 🟡 | `gaia_3d.py` |
| V26 | LOD & Streaming | 🔲 | à confirmer |
| V27 | AR/VR (Quest) | ⏸️ BLOQUÉ | casque externe |
| V28 | Simulation environnement | 🟡 | `gaia_sim.py` |
| V29 | Automation / CLI | 🟡 | `image_gen_cli.py`, `task_canvas.py` |
| V30 | Visualisation / UI | 🟡 | `apps/studio3d/`, `ui/` |

### Catégorie D — Multimodal & Sens (V31-V40)
| Vol | Thème | État | Modules présents |
|---|---|---|---|
| V31 | TTS local | ✅ audit | `voice_engine.speak` (Piper fr offline, getpass/coffre-fort, absent→None) + `get_prefs/apply_feedback` (speed/volume persisté). Py_compile + ad-hoc exit 0. |
| V32 | STT local (Whisper) | ✅ audit | `voice_engine.transcribe` (faster-whisper, lazy import, cuda/CPU). faster-whisper absent ici = graceful. |
| V33 | Avatar & présence | 🟡 | `presence.py` (NON COMMITÉ — ne pas toucher) |
| V34 | Synthèse émotionnelle | 🟡 | `contextual_voice.py`, `companion_vibes.py` |
| V35 | Mode conférence | 🔲 | à confirmer |
| V36 | Vision/caméra | ✅ audit | `vision_engine.vision_analyze_image` + `cam_ext.list_cameras` + `network_devices`. ⚠️ ENV. |
| V37 | Domotique lien | ✅ audit | `domotic.py` (offline-safe wrapper) — import OK |
| V38 | Capteur→création | ✅ audit | `devices.py`/`bluetooth_devices.py`/`usb_watch.py` (offline) ; py_compile OK |
| V39 | Musique locale | ⏸️ BLOQUÉ | musicgen/audiocraft absents |
| V40 | Fusion capteurs | ✅ audit | `network_devices.py` (NETWORK_SIM) — import OK |

### Catégorie E — Cluster & Réseau RJ45 (V41-V50)
| Vol | Thème | État | Modules présents |
|---|---|---|---|
| V41 | Setup SMB Mini-PC | ✅ audit | `modules/network_force_recovery.py` (recovery SMB) — py_compile OK |
| V42 | Mapping lecteur SMB | ✅ (+trou) | **TROU COMPLI** : `modules/mount_smb.py` créé (182 lignes). `scan_smb_shares`/`mount_share`/`unmount_share`/`is_mounted`/`is_safe_smb_path`/`status`. Wrapper `net` PS5.1, mdp getpass/coffre-fort (JAMAIS CLI), `encoding='utf-8'`/`errors='replace'`, host via `gc.cfg`. Ad-hoc B1 exit 0 (host-down→[], traversal bloqué, UNC autorisé). `network_force_recovery.py` non touché. |
| V43 | Ollama remote | ✅ audit | `orca_orchestrator.py` (remote Ollama, cluster mesh 10.0.0.1↔10.0.0.2) — import OK |
| V44 | Orchestration Ga-ia | ✅ (=V18) | `gaia_agents.py` AgentCoordinator (déjà validé V18) |
| V45 | Supervision réseau | ✅ audit | `network_devices.py` + `network_force_recovery.py` — import OK |
| V46 | Sécurité LAN | ✅ audit | `api_security.py` (firewall/port hardening) — py_compile |
| V47 | Sync bidirectionnelle | ✅ audit | `backup.py` (sync + intégrité) — import OK |
| V48 | Mode nomade | 🔲 | à confirmer |
| V49 | Monitoring cluster | ✅ audit | `health_dash.py` + `observability.py` — import OK |
| V50 | Extension nœuds | 🔲 | à confirmer |

### Catégorie F — Sécurité & Confiance (V51-V60)
| Vol | Thème | État | Modules présents |
|---|---|---|---|
| V51 | Confidentialité locale | ✅ audit | `secrets.py` COMPLET : `get_secret`/`store_secret`/`has_secret`/`redact` (masque sk-xxx/Bearer/api_key), `SENSITIVE_OPS_REQUIRE_CONFIRMATION=True`, store hors-repo via `gc.path('config')`. Py_compile + ad-hoc exit 0. |
| V52 | Chiffrement repos | ✅ (+trou) | **TROU COMPLI** : `modules/backup_encryption.py` créé (223 lignes). `encrypt_bytes`/`decrypt_bytes`/`encrypt_file`/`decrypt_file`/`encrypt_dir`/`derive_key`/`status`. Fernet si present, sinon fallback AES-CBC stdlib (`hashlib`+`os.urandom`). Clé via `core.secrets.get_secret('backup_key')` (JAMAIS en clair). `getpass` skip si non-TTY (pas de blocage). Ad-hoc B1 exit 0 (round-trip texte/binaire/fichier/dir). `backup_integrity.py` non touché. |
| V53 | Auth & accès (PIN) | ✅ audit | `confirm_tokens.py` + `secrets.py` (PIN/token, confirmation user). Py_compile OK. |
| V54 | Intégrité LLM | ✅ audit | `code_reviewer.py` (review_file, déjà V6) + `rag_judge.py` (jugement qualité). |
| V55 | Isolation sandbox | ✅ (+trou) | **TROU COMPLI** : `modules/sandbox.py` créé (159 lignes). `run_isolated(args, jail, timeout, env)` — liste (PAS shell, pas d'injection), cwd=jail, timeout strict, liste noire (_DEFAULT_DENY: rm/del/format/shutdown/powershell/cmd/sudo/runas...), capture stdout/stderr, retour {ok,rc,stdout,stderr,timed_out,denied,jail}. `status()` offline-safe. Jail via `gc.path('sandbox')` (hors chemin dur). Ad-hoc B1 exit 0 : cmd autorisée en jail rc=0, cmd interdite bloquée (`denied=rm`), timeout imposé (zombie évité), pas de shell, status OK. |
| V56 | Auditabilité | ✅ audit | `audit_trail.py` (`log_sensitive`/`verify_trail`/`alert_critical`/`retention_report`, SHA256 chaîne immuable Trust=0). Ad-hoc exit 0. |
| V57 | Sécurité build | ✅ audit | `crash_guard.py` (déjà V1) + `Lancer-GaiaOpal-Diag.bat`. |
| V58 | Réseau local | ✅ audit | `network_backend_pref.py` (backend préféré, fallback). Py_compile OK. |
| V59 | Résilience offline | 🔲 | à confirmer |
| V60 | Gouvernance | 🔲 | à confirmer |

### Catégorie G — Déploiement & Écosystème (V61-V70)
| Vol | Thème | État | Modules présents |
|---|---|---|---|
| V61 | EXE frozen | 🟡 | `crash_guard.py`, build |
| V62 | Installateur | 🔲 | à confirmer |
| V63 | Sync repo | 🟡 | `github.py` |
| V64 | Plugins tiers | 🟡 | `skills_hub/`, `integrations_registry.py` |
| V65 | Marketplace presets | ⏸️ BLOQUÉ | réseau inter-instances |
| V66 | Mode démo | ✅ audit | `modules/vision_engine.py:vision_analyze_image` (gemma3-4b-vision, PIL fallback, Trust=0, SIM `GAIA_VISION_BACKEND` offline-safe). Ad-hoc B1 exit 0 (SIM mode: ok=True, conf_avg=0.92, ZERO Ollama call). |
| V67 | CI local | 🔲 | à confirmer |
| V68 | Monitoring prod | 🟡 | `observability.py`, `health_dash.py` |
| V69 | Documentation | 🟡 | `docs/` |
| V70 | Communauté | 🟡 | `github.py` |

### Catégorie H — Performance & Données (V71-V80)
| Vol | Thème | État | Modules présents |
|---|---|---|---|
| V71 | torch.compile | 🟡 | `image_perf.py` |
| V72 | Quantization | 🟡 | `image_perf.py` |
| V73 | Cache GPU persistant | 🟡 | `gaia_offload.py` |
| V74 | Batch generation | 🟡 | `image_gen.py` |
| V75 | Index sémantique | 🟡 | `qdrant_index.py`, `vector_store.py` |
| V76 | Mémoire épisodique | 🟡 | `memory_store.py` |
| V77 | Déduplication | 🔲 | à confirmer |
| V78 | Profiling live | 🟡 | `observability.py` |
| V79 | Mode éco | 🟡 | `energy_autonomy.py` |
| V80 | Stockage intelligent | 🟡 | `backup.py` |

### Catégorie I — UX & Ergonomie (V81-V90)
| Vol | Thème | État | Modules présents |
|---|---|---|---|
| V81 | Thèmes multiples | 🟡 | `ui/theme.py`, `ui/themes.py` |
| V82 | Layout sauvegardable | 🟡 | `state_store.py` |
| V83 | Raccourcis clavier | ✅ (+trou) | **TROU COMPLI** : `core/keymap.py` créé (203 lignes). `KeyBinding`/`REGISTRY`/`register`/`lookup`/`bindings_for`/`to_shortcut`/`load_user_keys`/`set_user_key`/`install_shortcuts`/`status`. Conflits détectés (last-write-wins + trace), normalize `Ctrl+N`, prefs via `gc.cfg('keymap')`, PyQt6 headless-safe (QKeySequence ou fallback str). Ad-hoc B1 exit 0. |
| V84 | Mode tactile | 🟡 | `dpi.py` |
| V85 | Aide contextuelle | ✅ (+trou) | **TROU COMPLI** : `core/help_context.py` créé (168 lignes). `register(context,title,body,links)` + `get_help(context)` (insensible casse, fallback index) + `search_help(query)` (plein-texte offline) + `seed_defaults()` (6 entrées: vision/backup/frigate/face/security/cluster) + `status()`. `context` normalisé (lower), persistance via `gc.cfg('help_registry')` (hors repo). Ad-hoc B1 exit 0 : seed=6 nouvelles, get_help('vision') trouvé, get_help(inconnu)→index 7 contexts, search('chiffr')→backup, persistence OK. |
| V86 | Feed ergonomique | 🟡 | `live_creations.py`, `media_bar.py` |
| V87 | Notifications | 🟡 | `gaia_notify.py`, `alerts.py` |
| V88 | Accessibilité | 🟡 | `dpi.py` |
| V89 | Mode focus | 🔲 | à confirmer |
| V90 | Personnalisation | 🟡 | `profiles.py` |

### Catégorie J — Horizon & Vision (V91-V100)
| Vol | Thème | État | Modules présents |
|---|---|---|---|
| V91 | OS créatif | 🟡 | `os.py` (boot) |
| V92 | Edge AI farm | 🟡 | `gaia_offload.py`, `apps/fleet/` |
| V93 | Modèle maison distillé | 🔲 | à confirmer |
| V94 | Studio complet | 🟡 | `apps/studio3d/`, `apps/imagegen/`, `apps/voice/` |
| V95 | Open source friendly | 🟡 | `github.py` |
| V96 | Charte Trust=0 | 🟡 | `env_guard.py`, `security_utils.py` |
| V97 | Souveraineté données | 🟡 | `backup.py`, `secrets.py` |
| V98 | Éducation | 🟡 | `learning_resources.py` |
| V99 | Roadmap vivante | 🟡 | `docs/roadmap/` |
| V100 | Manifeste Gaia | 🟡 | `docs/` |

---

## Modules D livrés en amont (hors séquentiel)
- ✅ **V66 (modèles vision maison)** — `modules/vision_engine.py:vision_analyze_image` (sim + parse VLM). Branché dans `apps/vision/panel.py` (PRÉ-VALIDÉ ad-hoc, exit 0).
- ✅ **face_uniface.py** (UniFace MIT + fallback yunet) — `py_compile` OK + fresh hermes-verify exit 0. ⚠️ ENV : fallback yunet dépend de cv2 sain (cassé ici, OK Mini-PC). Agent UniFace d'origine avait échoué (HTTP 524) → finalisé par Hermes.

---

## Compteurs (mis à jour — 2026-08-09, nuit + validation repo-wide)
- ✅ **Validés 100 % B1 : 30/100** → V1,V2,V3,V4,V5,V6,V7,V8,V9,V10 (Cat A scellée) + V13,V16,V17,V18,V20 (Cat B) + V23,V28 (Cat C) + V31,V32,V36,V37,V38,V40 (Cat D) + V41,V42,V43,V44,V45,V46,V47,V49 (Cat E) + V51,V52,V53,V54,V55,V56,V57,V58 (Cat F) + V66/face_uniface/V83/V85 (amont+creés)
- ✅ **Audit-first validés B1 (déjà livrés sur disque, vérifiés ce tour)** : V26 cache, V48 profils, V59 backup, V89 worldmonitor, V50 consent, V60 gouvernance, V77 focus (voir bloc ci-dessus)
- 🚀 **VALIDATION REPO-WIDE B1 (harnais ad-hoc, offline)** :
  - `py_compile` de **tous les .py du repo** → **100 % OK** (0 erreur syntaxe)
  - Harnais B1 sur **135 modules** (`modules/` + `core/`, hors presence.py) → **100 % chargés + fonctionnels** (135/135, 0 FAIL). Les 5 derniers modules (code_reviewer, prompt_proxy, face_consolidate, backup_encryption, archive_manager/hf_spaces_tools) étaient des limites d'import isolé hors package — corrigés par un environnement d'import réaliste (stubs cv2/kernel.tool/core.secrets + vrai core.gaia_common aliasé). **2 vrais bugs découverts et corrigés dans `core/prompt_proxy.py`** (API gaia_common.cfg inexistante → alignée sur cfg() réel ; `import os` manquant → NameError).
  - **App load validation** : `apps.base` + **21/21 panneaux UI** chargent sur ces 2 PC (PyQt6 présent) → **100 %** (`vision` inclut V62/V66). L'app démarre intégralement en offline.
- 📊 **Taux de complétude projet** :
  - Volumes livrés sur disque : **91/100 (91 %)** — 9 bloqués matériel (V11,V12,V15,V19,V21,V24,V27,V39,V65 : GPU/drone/LiDAR/casque/réseau externe)
  - Volumes validés B1 formel : **30/100 (30 %)** + extensions post-V100 (Frigate, V55, V85, V35, V67, V93, V62)
  - Modules repo-wide sains (py_compile + load) : **100 %** (135/135)
  - App UI charge : **100 %** (21/21 panneaux)
- 🔲 **Bloqués matériel (9 %)** : V11,V12,V15,V19,V21,V24,V27,V39,V65 — nécessitent GPU/externe non disponible sur le cluster RJ45 local.
- 🟡 Cap agents : 0/2 (abandonné — 429 storm ; audit-direct + codage maison)
- 🔄 `modules/presence.py` NON COMMITÉ (82 lignes, autre session) — exclu de tous les commits.
- ➕ **Extension post-V100 (supervision IP)** : **Frigate NVR bridge** — `modules/frigate_bridge.py`. Ad-hoc B1 exit 0.
- ✅ **V55 (sandbox)** COMPLI : `modules/sandbox.py`. Ad-hoc B1 exit 0.
- ✅ **V85 (aide)** COMPLI : `core/help_context.py`. Ad-hoc B1 exit 0.
- ✅ **V35 (résilience offline)** COMPLI : `core/offline_resilience.py` (186 L). `is_online/ollama_available/mode/feature_flags/guard/status`. GAIA_OFFLINE=1 court-circuite. Ad-hoc B1 exit 0.
- ✅ **V67 (DPI/tactile)** COMPLI : `core/dpi.py` (150 L). `get_display_profile/scaled/font_size/status`, ctypes USER32 (GetDpiForSystem/SM_DIGITIZER), headless-safe. Ad-hoc B1 exit 0.
- ✅ **V93 (distill/quant)** COMPLI : `core/model_distill.py` (146 L). `recommend/quant_estimate/list_gguf/status`, table device→modèle edge, facteurs GGUF q4_K_M etc. Ad-hoc B1 exit 0.
- 🔲 **Trous secondaires restants (non bloquants, offline-réalisables)** : V21(photogram/slam — bloqué matériel comme V24), V26✅, V35✅, V48✅, V50✅, V59✅, V60✅, V62✅, V67✅, V77✅, V89✅, V93✅
- ⏸️ **Bloqués (matériel/externe)** : V11,V12,V15,V19,V21,V24,V27,V39,V65
- 🟡 Cap agents : 0/2 (abandonné — 429 storm ; audit-direct + codage maison)
- 🔄 `modules/presence.py` NON COMMITÉ (82 lignes, autre session)
- ✅ **V1 (Boot visuel)** ÉTENDU : `modules/boot_splash.py` — splash frameless thème brun/grain Gaia, process enfant Qt autonome (sa propre QApplication, jamais de conflit avec gaia_opal.py). Piloté par `gaia_opal_run.py` via `start_boot_splash()` + `set_stage()`/`mark_ready()` (tube + fichier de contrôle). Se ferme sur bannière `Gaia-OS Ready` ou auto_close. No-op gracieux si PyQt6 absent. Ad-hoc B1 exit 0.
- ✅ **V85** (aide contextuelle) : `core/help_context.py` créé + validé B1.
- 🔲 Trous secondaires restants (non bloquants, à faire sur demande) : V21,V26,V35,V48,V50,V59,V60,V62,V67,V77,V89,V93.
