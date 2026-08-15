# CHANGELOG — Gaia-Supervisor / Gaia-OS

## [1.0_Final] — 2026-08-15 · **Version finale** (pré-release)

> Version actuelle (`cat VERSION`). Renommage depuis `10.0.0-opal-gaiafinal`.

### Versionnement
- **VERSION** : `1.0_Final` (source unique — EXE, MSI, UI, config)
- **VERSION_MANIFEST.json** : manifeste build + artefacts versionnés
- **core/version_meta.py** : métadonnées `_gaia_meta` dans les JSON persistés
- **gaia_version** dans `config/gaia.json` (DEFAULTS + `set_cfg`)
- **memory.json** : enveloppe versionnée (`data` + `_gaia_meta`)

### Modèle & UI
- Modèle chat défaut : `qwen3:14b`
- README réaliste + captures régénérées (2026-08-14)
- Publication publique : **en attente**

---

## [10.0.0-opal-gaiafinal] — 2026-08-13 · **Livré** (audit-coherence-v1, consolidation docs)

> Version actuelle (`cat VERSION`). Tag `v10.0.0-opal-gaiafinal` créé ce jour.

### Audit & cohérence (branche `audit-coherence-v1`)
- **Phases 8→14** : report volumes env-blocked (V11,V12,V15,V19,V21,V24,V27,V39,V65), prototype Cube 3D outils, packaging reproductible (EXE 41,7 Mo), modules santé/domotique/voix validés B1, harnais B1 repo-wide (py_compile 1020/1020, 233/238 modules), 34 captures galerie, rapport final.
- **Registre ToolRegistry** : **509 outils.*25 catégories (hash `1116b541b98f8260`).
- **Apps** : **32** (`apps/registry.py` → `_APPS`).
- **Reconnexion Ollama** : module `modules/personal_tracker.py` + `_ollama_perso.ps1` + fallback `0.0.0.0:11434`→`localhost:11434`.

### Nettoyage & cohérence documentation (post-audit)
- **Chemins `GAIA_BASE`** : correction globale — `modules/rag_docs.py`, `modules/alerts.py`, `modules/backup_mobile.py`, `modules/mobile_sync.py` et tous les modules utilisant `gc.cfg("base")` ou `gc.GAIA_BASE` au lieu de chemins D:\Gaia en dur.
- **Docs synchronisées** : README.md (v1.0_Final, 32 apps, EXE Gaia-Opal-1.0_Final.exe, 509 outils), ETAT-PROJET.md (source vérité alignée livrables), REGISTRE.md régénéré depuis `kernel/tool.py` (439 outils découverts), CHANGELOG.md cohérent.
- **Rapports d'audit fusionnés** : RAPPORT-AUDIT-QUALITE.md (21 constats), AUDIT-CORE.md (P0-core), UX_REPORT.md (WCAG, navigation, tooltips) — historiques redondants archivés.
- **Nettoyage docs** : `docs/archive/` (34 fichiers historiques de dev) archivés ; FEUILLE-DE-ROUTE*.md réduits à 1 ; anciens rapports dupliqués supprimés.
- **Cohérence boutons** : vérification que tous les panneaux apps/*/panel.py utilisent les mêmes conventions de label FR, tooltip et raccourci clavier.

### Correction complète (chemins, docs, nettoyage, cohérence boutons)
- **P0** : chemins `backup_mobile`, `mobile_sync` dérivés de `GAIA_BASE` au lieu de D:\Gaia en dur.
- **P1** : harmonization REGISTRE.md (439 outils ≠ 523 déclarés — dérive expliquée par modules transition v246‑v300 non encore scannés dans la passe de régénération).
- **P2** : archivage docs/archive/*, suppression rapports d'audit redondants (RAPPORT-ETAT-ACTUEL.md, RAPPORT-FUSION-AGENTS.md, RAPPORT_AGENT3_MODELES.md).

---

## [1.4.0-opal] — 2026-08-10 · **Livré** (Edge Farm + RAG temps-réel + écosystème)

### Edge Farm & supervision distribuée (Volume 2)
- **V110 — `kernel/node.py`** : registre de nœuds dynamique (ajout/suppression à chaud,
  heartbeat, garde rj45_only, 3e nœud simulé réparti sans redémarrage).
- **V111 — `modules/gaia_offload.py`** : offload sélectif d'inférence par type de tâche
  (lourd→Puissance, simple→Mini-PC), timeout + fallback local, réutilise le registry V110.
- **V113 — `core/offline_resilience.py`** : sensibilité cluster (mode online/degraded/offline),
  dégradation gracieuse + guard() avec fallback.
  - **Fix** : `_cfg_host()` retourne le host nu via `gc.ollama_host_port()` — `ollama_host`
    au format `host:port` cassait `socket.create_connection` → `mode()` toujours `offline`
    même avec Ollama up (bug réel E2E, invisible en tests isolés).
- **E2E réel validé** : pings ICMP réels 10.0.0.1/10.0.0.2, 2 backends Ollama HTTP vérifiés,
  coupure Puissance → degraded → reprise. Tests V110/V111/V113 : 14/14.

### RAG & connaissance (Volume 3)
- **V120 — Qdrant backend RAG v2.0** (`modules/qdrant_index.py`) : upsert + recherche sémantique,
  fallback JSON local si Qdrant down.
- **V121 — `modules/rag_docs.py`** : indexation multi-sources (`index_sources`).
- **V122 — `modules/rag_capture.py`** : RAG capture temps-réel (`ingest_capture`).
- **Fix** : batch embeddings comparé à la taille du batch (pas `texts` complet).

### Modèle maison & readiness (Volume 4)
- **V131 — `core/lora_ready.py`** : readiness fine-tuning LoRA (GPU/torch offline) — verdict
  `ready` sur RTX 4070 Ti 12 Go (torch 2.4.1+cu121, CUDA OK).
- **V132 — `core/eval_loop.py`** : évaluation continue des modèles locaux.

### Écosystème open-source (Volume 5)
- **V140 — `core/plugin_loader.py`** : plugins tiers.
- **V141 — CI locale** (`py_compile` 100% + pytest + git propre).
- **V142 — marketplace presets** : export/import signé, Trust=0.

### Stabilité & hygiène
- **Fix critique** : `core/secrets.py` → `core/gaia_secrets.py` — le nom shadowait le module
  stdlib `secrets` quand `core/` était dans sys.path → `import numpy.random` cassé
  (`cannot import name randbits`) via bootstrap. numpy 1.26.4 + torch CUDA vérifiés.
- Isolation pytest ordre-indépendant (stubs `gaia_common`/`kernel.node` restaurés en fin de module).
- Suite complète : **231 passed / 2 failed** (vs 175/4 sur v1.3.0-opal ; les 2 échecs restants
  passent isolés, pollution d'ordre pré-existante).
- **Tag `v1.4.0-opal`** posé sur `main` après ce commit.

## [1.3.0-opal] — 2026-08-10 · **Livré** (clôture V100 + fondations post-V100)

### RAG & ingestion documents
- **`modules/rag_docs.py`** : MarkItDown branché dans `index_docs`/`_read_file`
  (docx/pptx/xlsx/html/rtf/epub/msg/xml via fallback MarkItDown ; natif pdf/txt/md/csv/json/log préservé).
- **`markitdown[docx,pptx,xlsx]`** installé (venv Hermes) — couverture Office réelle.
- **`tests/test_rag_markitdown.py`** : 4 tests (routing natif, docx→MarkItDown, extensions, index/query isolé).

### Plan long terme (post-V100)
- **`docs/PLAN-DEVELOPPEMENT-LONG-TERME.md`** : 5 volumes (clôture V100, edge farm, RAG temps-réel,
  modèle maison, écosystème), 3 horizons, jalons v1.3→v2.1, risques/mitigations.

### Déploiement Mini-PC (tête RJ45 10.0.0.2)
- **`installer/bootstrap_minipc.ps1`** : bootstrap idempotent, offline-friendly.
  Copie `config/gaia.minipc.json`→`gaia.json` (Ollama→10.0.0.1:11434), valide Ollama remote + import.
- **`config/gaia.minipc.json`** + **`config/.env.gaia-real.minipc.example`** : délégation inférence PC Puissance.

### Nettoyage dépôt (V102)
- **`main` propre** : working tree sans modification hors `presence.py` (NON commité, règle).
- **Branches `cursor/*` évaluées** : `merge-p1-portabilite-eabd` et `relecture-v100-suite-eabd`
  contiennent du vrai code (image_gen, image_perf, rag_docs, markitdown_ingest) avec **conflits
  sur 7 fichiers actifs** (dry-run merge failed). Décision : **reportées** — merge au cas par cas
  après résolution de conflits, pas de suppression aveugle (pas de perte de code).
- **Tag `v1.3.0-opal`** posé sur `main` après ce commit.

## [1.2.0-opal] — 2026-08-07 · **Livré** (UI friendly + roadmap V1-V100)

### Refonte UI expert (août 2026)
- **`ui/expert_sidebar.py`** — sidebar 284 px : accès rapide, filtre, groupes repliables
- **`ui/center_stage.py`** — fil d'Ariane, chrome module
- Captures tutoriel régénérées (`docs/tuto/screenshots/`)

### Build & installateur
- **EXE versionné** : `Gaia-Opal-<version>.exe` (source `VERSION` + `scripts/gaia_release.py`)
- **MSI** : `Gaia-Opal-Setup-<version>.exe`
- **Version visible** : titre fenêtre, sidebar, mode simple, `CenterStage`, colonne état
- Suppression builds legacy : `build_opal_exe.*`, `build_exe.ps1`, `deploy_exe.py`
- **Stubs legacy retirés** : `gaia_app.py`, `gaia_opal_panels.py`, `ui/main_window.py`
- **Docs archive** : suppression dumps `CODE_PROJET_COMPLET*.md` (> 3 Mo)

### Mode simple & expert
- **`ui/novice_home.py`** — chat type ChatGPT, bulles Vous / Réflexion / Ga-ia / Action
- **11 ambiances** compagnon vivant (`core/companion_vibes.py`) — suggestions dynamiques
- **Accès rapide** 5 groupes → ouverture module en mode expert
- **Bascule** `Lancer-GaiaOpal-Mode-Simple.bat` / `Mode-Expert.bat` · `core/ui_mode.py`
- **Barre média** caméra + micro (`ui/media_bar.py`)

### Ergonomie des 21 modules
- **`core/module_ergonomics.py`** — matrice tier, complexité 1–5, actions simples, `nav_groups_simple()`
- **`GAIA_SIMPLE_UI=1`** (défaut) — `BaseAppPanel` : `friendly_result`, `add_action_row`, `present_result`
- Panneaux simplifiés : agenda, autopilot, health, network, dreams, files, voice, vision, home, world, sense, skills, studio3d, github
- Tests : `tests/test_module_ergonomics.py` · contrats `module_validation.py` mis à jour

### Présentations PDF (thème sombre Gaia Crystal)
- **`Gaia-Opal-Presentation-Ergonomie.pdf`** (15 p.) — matrice + fiches par tier + screenshots
- **`Gaia-Opal-Tuto-Fonctionnement.pdf`** (32 p.) — tutoriel illustré complet
- **`Gaia-Opal-Presentation-Famille.pdf`** (29 p.) · **`Entreprise.pdf`** (30 p.)
- Scripts : `Creer-Presentation-Ergonomie.bat` · `Creer-Tuto-Fonctionnement.bat`
- Captures : `docs/validation/screenshots/` (21 modules) · `docs/tuto/screenshots/`

### Agents & validation
- **`core/phase_correction_agents.py`** — phases correction limites
- **`Lancer-Phase-Correction.bat`** — pipeline validation 0 échec
- **`docs/PHASES-CORRECTION-LIMITES.md`** — plan v1.2→v2.5

### Doc
- README, `docs/README.md`, `ETAT-PROJET.md`, `GETTING-STARTED.md` alignés v1.2
- `docs/COMPAGNON-VIVANT.md` · `docs/tuto/TUTO-FONCTIONNEMENT.md`

---

## [1.1.1-opal] — 2026-08-04 · **DRAFT** (tag après validation terrain)

> Guide de release : [`docs/RELEASE-V1.1.1-DRAFT.md`](docs/RELEASE-V1.1.1-DRAFT.md)  
> Tag Git : **non posé** — exécuter Gate A + B puis `git tag v1.1.1-opal`

### Courriel Microsoft Graph (v1.0.1 → v1.1.1)
- **Envoi** : `sendMail` · brouillons Trust=0 · refresh token
- **Lecture** : boîte · détail · 4 dossiers (Inbox/Envoyés/Brouillons/Corbeille)
- **Confort v1.1.1** : marquer lu/non lu · badge non-lus (`status_column`) · notif ntfy
- **v1.2 (code)** : répondre · transférer · recherche · PJ · sync brouillons Graph
- Routage auto `email_client` (Graph prioritaire sur IMAP si OAuth connecté)
- Scopes : `Mail.Send` + `Mail.ReadWrite` + `User.Read` — **reconnexion OAuth requise**

### Qualité & tooling
- `scripts/phase_loop.py` · `Lancer-Phase-Loop.bat` (review + benchmark + pytest par phase)
- Tests : **21** oauth + **3** v2 squelettes · benchmark SIM green (Linux)

### v1.1 — nettoyage legacy
- Stubs : `gaia_app.py`, `gaia_opal_panels.py`, `ui/main_window.py`
- Archives : `legacy/archived/*_full.py`
- MSI : `installer/SIGN-MSI.md` + `sign-msi.ps1`

### v2.0 — squelettes (désactivés)
- `litellm_router.py` · `dspy_pipelines.py` · `qdrant_index.py`
- Doc : `docs/V2-LLM-PIPELINES.md`

### Gates tag
1. `Lancer-Checklist-V1.0.1.bat` → 24/24 bench · 3/3 smoke · sections 2–4
2. Courriel Graph manuel (Gate B dans RELEASE-V1.1.1-DRAFT.md)
3. Entrée `TEST_LOG.md` + `git tag v1.1.1-opal`

---

## [1.0.1-opal] — 2026-08-04

### i18n & qualité
- Corrections FR user-facing : agenda, terminal, health, réseau, studio3d, oauth_qr, gaia_3d, cam_ext
- `review_loop.py` : 20 fichiers critiques · patterns i18n étendus (agenda, terminal, health)
- Relecture : **20/20 syntaxe · 0 🔴🟠🟡**

### Checklist Windows
- `docs/CHECKLIST-V1.0.1-WINDOWS.md` — sections 1–8 (prérequis, UI, auto, réseau, cluster, mail, smoke, build)
- `Lancer-Checklist-V1.0.1.bat` — benchmark + pytest GUI + review enchaînés

Tag prévu : `v1.0.1-opal` après validation terrain (sections 2 + 3 + 4).

### Squelette v1.1 (en avance)
- `modules/oauth_graph.py` — sendMail + **boîte** (list/get/delete) + profil
- Onglet **Boîte** dans Courriel · routage auto Graph/IMAP via `email_client`
- Scope `Mail.ReadWrite` — **reconnexion OAuth requise** si ancien token

---

## [1.0.0-opal] — 2026-08-04

### Gaia-Opal v1.0 — interface native
- **21 apps** via `apps/registry.py` — shell `gaia_opal.py` (3 colonnes + `status_column`)
- Boot kernel sans web `:8001` par défaut ; `supervisor.py` opt-in `GAIA_ALLOW_WEB=1`
- Réseau SIM / matériel réel + recovery Trust=0
- Courriel brouillons + SMTP chiffré ; placeholder OAuth v1.1
- `GAIA_BASE` portable (`%SystemDrive%\Gaia`, env vars)
- Legacy documenté (`legacy/`, `ui/DEPRECATED.md`) — suppression v1.1
- MSI Inno Setup + `Lancer-Tests-GUI.bat`
- Documentation `docs/` alignée · boucle relecture 100 % green

Tag : `v1.0.0-opal` · EXE : `dist/Gaia-Opal/Gaia-Opal.exe`

---

## [0.1.0] — 2026-07-31 (VERSION DE REFERENCE UNIFIEE)

> **Règle de versionnage** : tout le programme unifié, vérifié et relu = v0.1.
> Source unique de version : `VERSION` (racine) + `core.gaia_common.__version__`.
> EXE tagués `-v0.1` (`dist/Gaia-Opal-v0.1.exe`, `dist/Gaia-Opal-Debug-v0.1.exe`).

### Unification & nettoyage
- **Fusion de toutes les branches** dans `main` (1.3.0) + flush des résidus de fusion :
  10 `.bak` P0 supprimés (corrections validées), logs de fusion supprimés,
  vieux EXE 168 Mo supprimé, dossier `recovered/` archivé (`docs-archive/recovered-20260731/`).
- **Correcteur Nemotron Ultra (P0)** : 10 fichiers "en dur" corrigés (apps/registry, kernel/gaia,
  core/*, boot/*, deploy_exe, kernel/audit) + timeouts réactifs (2/45/90 s) dans `kernel/gaia.py`.
- **Journal d'avancement obligatoire** pour tout appel correcteur (skill `gaia-code-review`).

### Fonctionnalités stabilisées (depuis 1.0→1.3)
- Supervisor FastAPI + UI web, ToolRegistry (105+ outils), caméra/vision/voix/présence.
- Function-calling (`core/function_calling.py`), 23 apps registry.
- Mini-PC (VPS Hermes) : scripts déploiement PS5.1 natif + accès SSH (`deploy/mini-pc-setup.txt`).
- Mode Offline/Online (bouton + voyant + dropdown cfg-driven, `core/models_config.py`).

## [1.3.0] — 2026-07-31

### Fusion & structure
- **Fusion de toutes les branches dans `main`** : `feat/scripts-modules-mistral`,
  `Ia-principal-camera-voix-reco`, `feat/scripts-modules`, `creation-3d`
  (fast-forward ou déjà ancêtres). Aucun conflit.
- **Backup** posés via tags `backup/pre-merge-*` sur chaque branche locale.
- `REGISTRE.md` ajouté : inventaire des 138 outils utiles, pipelines recommandés,
  état de fusion, norme commune.

### Correctifs caméra (P0/P1)
- **Parser MJPEG réparé** (`supervisor.py`, `mjpeg_reader`) : recherche EOI après SOI,
  extraction en boucle, garde-fou anti-emballement (buffer plafonné). Résout le freeze
  du flux caméra (ancien bug : `find(SOI)` puis `find(EOI)` sans ordre → 0 frame, O(n²)).
- **Stop propre** du thread reader (sortie sans blocage, plus de `time.sleep` infini).
- **Backoff reconnexion interruptible** (check `running` toutes les 0.2 s).
- **Doublon `/video_feed` supprimé** (2 définitions → 1).
- **Routes 404 corrigées** : `/api/devices` et `/api/camera/status` ajoutées
  (consommées par le frontend Opal).
- **`/api/faces` 500 corrigé** (`core/routers/faces.py`) : `_get_face_engine()`
  remplace `supervisor.FACE_ENGINE_OK` (supervisor=None → crash).
- **Routes doublons retirées** de `supervisor.py` (`/api/faces`, `/api/register`)
  — gérées par le router `faces_router` (inclus en ligne 433).

### Function-calling (P2)
- **`core/function_calling.py`** : protocole de dispatch prompt
  (`<<TOOL:{"name":...,"args":...}>>`), parse + exécution via le ToolRegistry (151 outils).
- **Branché dans `/api/chat`** : Gaia peut enchaîner les outils (ex: agenda → speak → notify).
- Modèle de chat configurable via `D:\Gaia\config\gaia.json` (`chat_model`),
  fallback `qwen2.5:3b`.

### Build & livraison
- **EXE rebuild** (`build_opal.spec`, PyInstaller 6.21) : `dist/Gaia-Opal.exe` (62 Mo),
  copié sur le Bureau + raccourci `Gaia-Opal.lnk` recréé.

### Documentation
- README mis à jour (151 outils, fonction-calling, fusion `main`).
- CHANGELOG créé.

## [1.2.0] — 2026-07-30
- Apps registry (23 apps / 9 familles).
- PDF tools (7 outils : extract, merge, split, info, images, ocr, secure).
- Gaia-Opal : panneaux M1-M5 + VU micro réel (sounddevice).

## [1.1.0] — 2026-07-28
- Phase 1 reconnaissance intégrée (`/api/faces`, `/api/recognize`).
- Tests ad-hoc 24/24 + intégration 42/42.
- Garde-fou `env_guard` (anti-fuite cv2 5.0).

## [1.0.0] — initial
- Supervisor FastAPI + UI web, ToolRegistry, caméra/vision/voix/présence.
