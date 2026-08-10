# CHANGELOG — Gaia-Supervisor / Gaia-OS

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
