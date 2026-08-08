# Relecture consolidée Gaia-Opal — Audit V1→V100

**Projet :** Gaia-Opal  
**Référence :** `FEUILLE-DE-ROUTE-GAIA-OPAL-V100.md`  
**Branche auditée :** `main` · tag `v1.2.0-opal`  
**Date :** 2026-08-08  
**Périmètre :** 100 volumes · 10 catégories (A→J)

---

## Méthodologie

| Paramètre | Valeur |
|-----------|--------|
| Source roadmap | `FEUILLE-DE-ROUTE-GAIA-OPAL-V100.md` |
| Référence code | `main` @ `v1.2.0-opal` |
| Branche comparative | `Ga-ia-pro-merged` (commits uniques non intégrés à `main`) |
| Agents par catégorie | 5 agents (A→J) |
| Sessions d'audit | 2 sessions · 10 agents au total |
| Critères de statut | **LIVRÉ** = 5/5 idées vérifiables sur `main` · **PARTIEL** = implémentation incomplète ou non validée terrain · **SUR AUTRE BRANCHE** = livrable présent uniquement sur `Ga-ia-pro-merged` · **ABSENT** = aucune trace exploitable |

**Méthode par volume :** lecture des 5 idées du volume → recherche fichiers/modules/tests sur `main` → comparaison `git diff main..Ga-ia-pro-merged` si doute → attribution du statut.

---

## Synthèse exécutive

| Statut | Nombre | % |
|--------|--------|---|
| **LIVRÉ** | 0 | 0 % |
| **PARTIEL** | 71 | 71 % |
| **SUR AUTRE BRANCHE** | 6 | 6 % |
| **ABSENT** | 23 | 23 % |
| **Total** | 100 | 100 % |

**Constat principal :** Aucun volume n'atteint le seuil LIVRÉ sur `main` v1.2.0-opal. La majorité du socle (catégories E, F, G partielle, B, D) est amorcée mais incomplète. Six volumes clés de la catégorie A (fondations image + live) et deux volumes transversaux (performance, UX feed) existent sur `Ga-ia-pro-merged` sans fusion vers `main`. Vingt-trois volumes — surtout 3D/Unreal (C), fine-tuning (B), et horizon (J) — sont absents.

---

## Tableaux par catégorie

### Catégorie A — Fondations & Cœur (V1–V10)

| Vol | Thème | Statut | Note courte |
|-----|-------|--------|-------------|
| V1 | Lancement | PARTIEL | `gaia_opal.py` + launchers `.bat` présents ; `Lancer-GaiaOpal-Diag.bat` et fix `gaia.json` re-exec venv uniquement sur `Ga-ia-pro-merged` |
| V2 | Live Créations v1 | SUR AUTRE BRANCHE | `core/creations_bus.py`, `ui/live_creations.py` sur `Ga-ia-pro-merged` ; absent de `main` |
| V3 | Live Créations v2 | SUR AUTRE BRANCHE | Filtres Tous/Images/3D/Preuves + viewer plein écran dans `ui/live_creations.py` (merged) |
| V4 | Qualité image backend | SUR AUTRE BRANCHE | `modules/image_quality.py` (enrich prompt, presets, neg, seed) sur merged uniquement |
| V5 | Qualité image UI | SUR AUTRE BRANCHE | `apps/imagegen/panel.py` (ImageGenPanel) sur merged uniquement |
| V6 | Audit qualité | PARTIEL | Corrections `GAIA_BASE` partielles sur `main` ; `RAPPORT-AUDIT-QUALITE.md` complet sur merged |
| V7 | Recherche inspiration | ABSENT | Tableau 15 sources GitHub/HF non documenté dans le dépôt |
| V8 | Modèles image | PARTIEL | SD-Turbo/1.5/2.1 + LCM dans `modules/image_gen.py` ; backend LCM dédié et échelle qualité incomplète |
| V9 | RAG docs | PARTIEL | `modules/rag_docs.py` actif ; `markitdown_ingest.py` absent de `main` ; chemins `BASE_GAIA` en dur |
| V10 | Tests ad-hoc | PARTIEL | `verify_opal.py`, tests unitaires épars ; pas de gate exit-0 systématique par changement |

### Catégorie B — Intelligence & Agents (V11–V20)

| Vol | Thème | Statut | Note courte |
|-----|-------|--------|-------------|
| V11 | Image offline | PARTIEL | `modules/image_gen.py` + Ollama local ; ComfyUI/FLUX GGUF non intégrés |
| V12 | Contrôle composition | ABSENT | ControlNet, IP-Adapter, character sheet LoRA non implémentés |
| V13 | Agents autonomes | PARTIEL | `boot/agent_loop.py`, `modules/agent_loop.py` ; Browser Use/Playwright/YOLOv8 partiels |
| V14 | RAG & mémoire | PARTIEL | `modules/rag_docs.py`, `modules/qdrant_index.py` ; Chroma/LangGraph/BM25 hybride incomplet |
| V15 | Fine-tuning | ABSENT | DPO/TRL/LoRA/unsloth/mergekit absents |
| V16 | Optimisation inférence | PARTIEL | Offload Ollama RJ45 possible ; vLLM/speculative decoding non faits |
| V17 | Multimodal agents | PARTIEL | Vision via apps `vision` ; LLaVA/Qwen2-VL comme outil non branché |
| V18 | Orchestration | PARTIEL | O-R-A-V dans agent_loop ; AutoGen/LangGraph checkpoint/MCP unifié partiels |
| V19 | Vidéo générative | ABSENT | FLUX.3 img2vid, storyboard, txt2vid absents |
| V20 | Sécurité R&D | PARTIEL | `REVIEW-BOUCLE-latest.md`, tests ; gaialyzer/DSPy non livrés |

### Catégorie C — Création Visuelle 3D/Unreal/AR (V21–V30)

| Vol | Thème | Statut | Note courte |
|-----|-------|--------|-------------|
| V21 | Pipeline Photogrammétrie | ABSENT | Assistant capture, batch mesh, débruitage nuage absents |
| V22 | Intégration Unreal | PARTIEL | `modules/unreal_bridge.py`, `docs/UNREAL-HERMES.md` ; export .uasset/Lumen/LOD incomplets |
| V23 | Assets 3D procéduraux | PARTIEL | `apps/studio3d` présent ; roches paramétriques/ISM/patine non finalisés |
| V24 | Capture terrain | ABSENT | Drone-to-Gaia, LiDAR, street-view absents |
| V25 | Optimisation perf 3D | ABSENT | Draco, atlas UV, decimation adaptative absents |
| V26 | LOD & Streaming | ABSENT | Tiling, HLOD, transitions fondues absents |
| V27 | AR / VR | ABSENT | Export Quest, ancrage spatial, mains VR absents |
| V28 | Simulation environnement | ABSENT | Cycle jour/nuit, météo, végétation réactive absents |
| V29 | Automation / CLI | PARTIEL | `gaia_opal_run.py`, scripts batch ; webhooks ntfy/file distribuée partiels |
| V30 | Visualisation / UI | PARTIEL | Thème brun grain partiel ; viewport A/B/Three.js galerie incomplets |

### Catégorie D — Multimodal & Sens (V31–V40)

| Vol | Thème | Statut | Note courte |
|-----|-------|--------|-------------|
| V31 | TTS local | PARTIEL | `modules/voice_engine.py` ; edge-tts/cache timbre FR incomplets |
| V32 | STT local | PARTIEL | Whisper dans voice_engine ; commandes vocales créations partielles |
| V33 | Avatar & présence | PARTIEL | `apps/sense`, vision ; historique présence/alerte absente incomplète |
| V34 | Synthèse émotionnelle | PARTIEL | Prosodie basique ; mode débrief/silence intelligent non finalisé |
| V35 | Mode conférence | ABSENT | Débrief vocal créations, export audio programmé absents |
| V36 | Vision & caméra | PARTIEL | MJPEG/supervision dans apps `vision` ; overlay annonces partiel |
| V37 | Domotique lien | PARTIEL | Intégrations registry ; Home Assistant scènes non complètes |
| V38 | Capteur→création | PARTIEL | img2img webcam partiel ; scan→STL/green screen absents |
| V39 | Musique locale | ABSENT | musicgen/audiocraft, SFX, lip-sync absents |
| V40 | Sensor fusion | PARTIEL | Modules séparés ; dashboard sensor unifié et corrélation absents |

### Catégorie E — Cluster & Réseau RJ45 (V41–V50)

| Vol | Thème | Statut | Note courte |
|-----|-------|--------|-------------|
| V41 | Setup SMB Mini-PC | PARTIEL | `deploy/setup-minipc-gaia-share.ps1` sur merged ; absent de `main` |
| V42 | Mapping lecteur | PARTIEL | Doc cluster dans skills ; `net use z:` non automatisé sur `main` |
| V43 | Ollama remote | PARTIEL | Config `ollama_base` possible ; load balancing/cache modèles partiels |
| V44 | Orchestration Ga-ia | PARTIEL | Dispatch tâches IA↔capture conceptuel ; file prioritaire incomplète |
| V45 | Supervision réseau | PARTIEL | Ping/alertes dans modules réseau ; MTU/Jumbo/historique partiels |
| V46 | Sécurité LAN | PARTIEL | Trust=0 localhost ; VLAN dédié/audit connexions SMB incomplets |
| V47 | Sync bidirectionnelle | PARTIEL | Git manuel ; rsync auto et conflit resolve absents |
| V48 | Mode nomade | PARTIEL | Fallback heuristique Ollama ; dégradation gracieuse cluster non testée |
| V49 | Monitoring cluster | PARTIEL | `apps/fleet`, `apps/health` ; heatmap 2 PC GPU/RAM partielle |
| V50 | Extension nœuds | PARTIEL | Architecture 2 nœuds documentée ; mesh multi Mini-PC absent |

### Catégorie F — Sécurité & Confiance (V51–V60)

| Vol | Thème | Statut | Note courte |
|-----|-------|--------|-------------|
| V51 | Confidentialité locale | PARTIEL | Chat JSONL vault, RAG localhost ; exclusion torch du .exe partielle |
| V52 | Chiffrement repos | PARTIEL | SHA-256 .gguf ; AES JSONL chat et wipe TEMP non généralisés |
| V53 | Auth & accès | PARTIEL | `_busy` anti-double ; verrou PIN session absent |
| V54 | Intégrité LLM | PARTIEL | Bind localhost ; empreinte nemotron-nano mismatch gate absente |
| V55 | Isolation sandbox | PARTIEL | `build_opal.spec` versionné ; PYTHONPATH vidé subprocess partiel |
| V56 | Auditabilité | PARTIEL | Logs modules ; `qInstallMessageHandler` Qt et export lisible incomplets |
| V57 | Sécurité build | PARTIEL | MSI Inno Setup ; checksums wheels/anti-python système partiels |
| V58 | Réseau local | PARTIEL | Ollama 127.0.0.1 ; détection exfil DNS externe absente |
| V59 | Résilience offline | PARTIEL | Fallback heuristique, sd-turbo secours ; cache embeddings partiel |
| V60 | Gouvernance | PARTIEL | Overlay OFFLINE ; bannière réseau et purge 1 clic incomplets |

### Catégorie G — Déploiement & Écosystème (V61–V70)

| Vol | Thème | Statut | Note courte |
|-----|-------|--------|-------------|
| V61 | EXE frozen | PARTIEL | `build_opal.spec`, `Gaia-Opal-1.2.0-opal.exe` ; excludes torch partiels |
| V62 | Installateur | PARTIEL | MSI Inno Setup ; `.bat` setup venv+rollback incomplet |
| V63 | Sync repo | PARTIEL | Git manuel ; `git pull` auto `Ga-ia-pro-merged` et CHANGELOG auto absents |
| V64 | Plugins tiers | PARTIEL | `apps/registry.py` 21 apps ; SDK `import gaia` hot-reload partiel |
| V65 | Marketplace presets | ABSENT | Partage styles/prompts inter-instances absent |
| V66 | Mode démo | ABSENT | Instance publique safe/showcase absent |
| V67 | CI local | PARTIEL | pytest + scripts ; smoke UI headless et notif rollback incomplets |
| V68 | Monitoring prod | PARTIEL | `TEST_LOG.md` ; dash health centralisé et SLA local absents |
| V69 | Documentation | PARTIEL | PDF ergonomie/tuto/famille livrés ; vidéos et glossaire incomplets |
| V70 | Communauté | ABSENT | Contrib guide, issues template, discussions absents |

### Catégorie H — Performance & Données (V71–V80)

| Vol | Thème | Statut | Note courte |
|-----|-------|--------|-------------|
| V71 | torch.compile | SUR AUTRE BRANCHE | `modules/image_perf.py`, `docs/BENCH-TORCH-COMPILE.md`, `scripts/bench_image_compile.py` sur merged |
| V72 | Quantization | ABSENT | T5 8-bit SD3.5, LoRA 4-bit, AWQ/GPTQ absents |
| V73 | Cache GPU persistant | PARTIEL | Pipe cache dans `gaia_dreams_image` ; preload/unload intelligent incomplets |
| V74 | Batch generation | ABSENT | N images parallèle, queue VRAM split absents |
| V75 | Index sémantique | PARTIEL | `modules/qdrant_index.py` ; nomic-embed clustering/similarité partiels |
| V76 | Mémoire épisodique | PARTIEL | Sessions JSONL ; timeline rejouable et export incomplets |
| V77 | Déduplication | ABSENT | Hash near-duplicate, anti ré-ingest docs/images absent |
| V78 | Profiling live | PARTIEL | Bench scripts ; tableau FPS/VRAM live et recommandations absents |
| V79 | Mode éco | PARTIEL | Throttle conceptuel ; bascule modèle léger batterie non implémentée |
| V80 | Stockage intelligent | PARTIEL | `GEN_DIR` créations ; archival SMB backup/purge auto incomplets |

### Catégorie I — UX & Ergonomie (V81–V90)

| Vol | Thème | Statut | Note courte |
|-----|-------|--------|-------------|
| V81 | Thèmes multiples | PARTIEL | `ui/themes.py` wasteland ; switch clair/scientist et persistance partiels |
| V82 | Layout sauvegardable | ABSENT | Position panneaux mémorisée, presets multi-écran absents |
| V83 | Raccourcis clavier | ABSENT | Ctrl+G/Ctrl+L, map customizable absents |
| V84 | Mode tactile | PARTIEL | `GAIA_SIMPLE_UI` gros boutons ; gestures/kiosk absents |
| V85 | Aide contextuelle | PARTIEL | Tooltips partiels ; onboarding assistant inline incomplet |
| V86 | Feed ergonomique | SUR AUTRE BRANCHE | Auto-scroll, mini-viewer, zoom dans `ui/live_creations.py` (merged) |
| V87 | Notifications | PARTIEL | Toasts basiques ; historique/mute/son local incomplets |
| V88 | Accessibilité | PARTIEL | Contrastes partiels ; lecteur écran et daltonisme absents |
| V89 | Mode focus | PARTIEL | Mode simple zen ; cache panneaux expert et plein écran partiels |
| V90 | Personnalisation | PARTIEL | Ambiances compagnon ; accent couleur/fonts/density par user incomplets |

### Catégorie J — Horizon & Vision (V91–V100)

| Vol | Thème | Statut | Note courte |
|-----|-------|--------|-------------|
| V91 | OS créatif | PARTIEL | Gaia-OS kernel + 21 apps ; fenêtrage OS dédié non atteint |
| V92 | Edge AI farm | PARTIEL | Doc cluster 2 nœuds ; grappe multi Mini-PC scale absente |
| V93 | Modèle maison distillé | ABSENT | Fine-tune léger style perso absent |
| V94 | Studio complet | PARTIEL | Modules image/3D/voix séparés ; flux unifié Unreal absent |
| V95 | Open source friendly | ABSENT | Licence claire + contrib guide + issues template absents |
| V96 | Charte Trust=0 | PARTIEL | Principes offline dans docs ; document charte dédié absent |
| V97 | Souveraineté données | PARTIEL | Export local ; portabilité totale et 0 lock-in non formalisés |
| V98 | Éducation | PARTIEL | PDF tuto/famille ; mode pédagogique guidé/quiz absents |
| V99 | Roadmap vivante | PARTIEL | `CHANGELOG.md`, `ETAT-PROJET.md` ; auto-génération commits absente |
| V100 | Manifeste Gaia | ABSENT | Vision long-terme, pacte user, document manifeste absent |

---

## Volumes ABSENT (23)

| Vol | Catégorie | Thème |
|-----|-----------|-------|
| V7 | A | Recherche inspiration |
| V12 | B | Contrôle composition |
| V15 | B | Fine-tuning |
| V19 | B | Vidéo générative |
| V21 | C | Pipeline Photogrammétrie |
| V24 | C | Capture terrain |
| V25 | C | Optimisation perf 3D |
| V26 | C | LOD & Streaming |
| V27 | C | AR / VR |
| V28 | C | Simulation environnement |
| V35 | D | Mode conférence |
| V39 | D | Musique locale |
| V65 | G | Marketplace presets |
| V66 | G | Mode démo |
| V70 | G | Communauté |
| V72 | H | Quantization |
| V74 | H | Batch generation |
| V77 | H | Déduplication |
| V82 | I | Layout sauvegardable |
| V83 | I | Raccourcis clavier |
| V93 | J | Modèle maison distillé |
| V95 | J | Open source friendly |
| V100 | J | Manifeste Gaia |

---

## Volumes SUR AUTRE BRANCHE (6) — fichiers sur `Ga-ia-pro-merged`

| Vol | Thème | Fichiers clés sur `Ga-ia-pro-merged` | Absent de `main` |
|-----|-------|----------------------------------------|------------------|
| V2 | Live Créations v1 | `core/creations_bus.py`, `ui/live_creations.py` | Oui |
| V3 | Live Créations v2 | `ui/live_creations.py` (filtres, viewer plein écran), `captures/live_creations_capture.png` | Oui |
| V4 | Qualité image backend | `modules/image_quality.py` | Oui |
| V5 | Qualité image UI | `apps/imagegen/__init__.py`, `apps/imagegen/panel.py` | Oui |
| V71 | torch.compile | `modules/image_perf.py`, `docs/BENCH-TORCH-COMPILE.md`, `scripts/bench_image_compile.py`, `tests/test_image_perf.py` | Oui |
| V86 | Feed ergonomique | `ui/live_creations.py` (auto-scroll, overlay, zoom) | Oui |

**Écart branches :** `git diff main..Ga-ia-pro-merged` → **195 fichiers** modifiés (~110 k insertions). Les six volumes ci-dessus constituent le cœur fonctionnel non fusionné.

---

## Top 20 priorités transversales (sessions 1 + 2)

| # | Priorité | Périmètre | Justification |
|---|----------|-----------|---------------|
| 1 | P0 | Fusion `Ga-ia-pro-merged` → `main` | 6 volumes critiques (V2–V5, V71, V86) bloqués hors `main` |
| 2 | P0 | Live Créations (V2–V3) | Bus + panneau latéral = pilier supervision live (jalon M3) |
| 3 | P0 | Qualité image (V4–V5) | `image_quality.py` + ImageGenPanel = jalon M2 image studio |
| 4 | P0 | Aligner claim roadmap « V1–V10 livrés » | 0/10 LIVRÉ sur `main` ; risque de dette documentaire |
| 5 | P0 | Lancement fiable (V1) | `Lancer-GaiaOpal-Diag.bat` + fix `gaia.json` re-exec venv sur merged |
| 6 | P0 | Audit GAIA_BASE (V6) | `RAPPORT-AUDIT-QUALITE.md` et corrections P0/P1/P2 à intégrer |
| 7 | P1 | torch.compile (V71) | Gain 1,5–3,5× documenté ; `image_perf.py` prêt sur merged |
| 8 | P1 | RAG docs (V9) | `markitdown_ingest.py` + migration chemins `GAIA_BASE` dans `rag_docs.py` |
| 9 | P1 | Tests ad-hoc gate (V10) | Gate exit-0 systématique avant merge/release |
| 10 | P1 | Cluster M1 (V41–V42) | `setup-minipc-gaia-share.ps1` + mapping `z:` automatisé |
| 11 | P1 | ControlNet composition (V12) | Création dirigée ; gap majeur catégorie B |
| 12 | P2 | Monde 3D M6 (V21–V28) | 6/8 volumes absents ; photogrammétrie → AR bloqués |
| 13 | P2 | Agents + RAG M4 (V13–V14, V67) | AutoGen/LangGraph + CI local à consolider |
| 14 | P2 | Quantization VRAM (V72) | Prérequis SD3.5/FLUX sur RTX 4070 Ti 12 Go |
| 15 | P2 | Mode conférence + musique (V35, V39) | Gap multimodal catégorie D |
| 16 | P2 | UX layout/raccourcis (V82–V83) | Confort expert après refonte v1.2.0 sidebar |
| 17 | P3 | Marketplace + démo (V65–V66) | Adoption réseau local ; non bloquant court terme |
| 18 | P3 | Fine-tuning maison (V15, V93) | Modèles propriétaires ; horizon long |
| 19 | P3 | Vidéo générative (V19) | FLUX.3 img2vid ; dépend V4–V5 + VRAM |
| 20 | P3 | Manifeste + OSS (V95, V100) | Gouvernance et vision ; documentation stratégique |

---

## Plan de fusion recommandé — `Ga-ia-pro-merged` → `main`

### Phase P0 — Fonctionnalités utilisateur critiques (bloquant release image + live)

| Ordre | Contenu | Volumes | Fichiers | Risque |
|-------|---------|---------|----------|--------|
| 1 | Bus créations + panneau Live | V2, V3, V86 | `core/creations_bus.py`, `ui/live_creations.py` | Conflit UI v1.2.0 sidebar — résolution manuelle |
| 2 | Qualité image backend + UI | V4, V5 | `modules/image_quality.py`, `apps/imagegen/` | Dépendances `huihui-4:8b` enrich prompt |
| 3 | Fix lancement + diag | V1 | `Lancer-GaiaOpal-Diag.bat`, fix `gaia.json` dans bootstrap | Faible |
| 4 | Audit qualité intégré | V6 | `RAPPORT-AUDIT-QUALITE.md`, corrections chemins | Régression chemins Windows |

**Critère de sortie P0 :** Live Créations visible en mode expert · génération image avec presets · `Lancer-GaiaOpal-Diag.bat` exit 0.

### Phase P1 — Performance et modèles

| Ordre | Contenu | Volumes | Fichiers | Risque |
|-------|---------|---------|----------|--------|
| 5 | torch.compile image | V71 | `modules/image_perf.py`, `scripts/bench_image_compile.py` | CUDA warmup ; test RTX 4070 Ti |
| 6 | Modèles image étendus | V8 | `core/image_models.py` | VRAM 12 Go |
| 7 | Ingestion RAG multi-format | V9 | `modules/markitdown_ingest.py` | Dépendance markitdown optionnelle |

**Critère de sortie P1 :** Bench torch.compile documenté · ingest `.docx/.xlsx` gracieux.

### Phase P2 — Cluster et infrastructure

| Ordre | Contenu | Volumes | Fichiers | Risque |
|-------|---------|---------|----------|--------|
| 8 | Setup SMB Mini-PC | V41 | `deploy/setup-minipc-gaia-share.ps1`, `deploy/GUIDE-MINIPC-SMB.md` | Admin Windows Mini-PC requis |
| 9 | Tests image perf | V10, V71 | `tests/test_image_perf.py` | CI headless |
| 10 | Réconciliation apps registry | V5, V64 | `apps/registry.py`, `config/gaia_apps_manifest.json` | 21 apps → 22 avec imagegen |

**Critère de sortie P2 :** Partage `\\10.0.0.2\gaia` validé · tests PASS sur Puissance.

### Phase P3 — Consolidation et documentation

| Ordre | Contenu | Volumes | Fichiers | Risque |
|-------|---------|---------|----------|--------|
| 11 | Doc bench compile | V71 | `docs/BENCH-TORCH-COMPILE.md` | Aucun |
| 12 | Captures preuves | V2–V3 | `captures/live_creations_capture.png` | Aucun |
| 13 | Mise à jour roadmap | V99 | `FEUILLE-DE-ROUTE-GAIA-OPAL-V100.md` (retrait claim V1–V10 livrés) | Dette doc |
| 14 | Tag release | V61, V63 | `VERSION`, `CHANGELOG.md` | Validation terrain Windows |

**Critère de sortie P3 :** Tag `v1.3.0-opal` · roadmap alignée audit · CHANGELOG fusion documenté.

---

## Écart roadmap ↔ réalité `main`

La feuille de route V100 affirme en bas de document :

> *Vérifié : V1–V10 livrés & poussés (`Ga-ia-pro-merged`) avec preuves ad-hoc (6/6 à 12/12 PASS).*

| Affirmation roadmap | Réalité `main` v1.2.0-opal | Écart |
|---------------------|----------------------------|-------|
| V1–V10 livrés | 0 LIVRÉ · 5 PARTIEL · 4 SUR AUTRE BRANCHE · 1 ABSENT | **9/10 non livrés sur `main`** |
| Poussés sur `Ga-ia-pro-merged` | Vrai pour V2–V6, V8–V10 (commits déc. 2025–août 2026) | Branche **non fusionnée** dans `main` |
| Preuves ad-hoc PASS | Présentes sur merged (captures, rapports) | **Non reproductibles** sur `main` sans merge |
| V7 Recherche inspiration | ABSENT des deux branches | Jamais démarré |

**Synthèse :** Le claim « V1–V10 livrés » décrit l'état de `Ga-ia-pro-merged`, pas de `main` v1.2.0-opal. La refonte UI v1.2.0 (sidebar expert, mode simple, 21 apps) a divergé sans réintégrer les apports fondations (Live Créations, ImageGen, audit, SMB). **Dette de fusion estimée : 195 fichiers.**

---

## Jalons transversaux M1–M7

| Jalon | Contenu roadmap | Volumes liés | Statut global | Détail |
|-------|-----------------|--------------|---------------|--------|
| **M1** Cluster | SMB `gaia` + Ollama remote + mapping `z:` | E (V41–V42), F (V58) | **PARTIEL** | Script SMB sur merged uniquement ; Ollama remote configurable mais non validé terrain ; V58 réseau local partiel |
| **M2** Image studio | LCM + Hi-Res + presets + torch.compile | A (V4–V5), B (V11–V12), H (V71–V73) | **PARTIEL** | V4–V5 sur merged ; LCM basique sur `main` ; V12 ABSENT ; V71 sur merged ; V73 cache pipe partiel |
| **M3** Supervision live | Live Créations + présence + dashboard cluster | C (V30), D (V36), E (V49) | **PARTIEL** | Live Créations sur merged (V2–V3) ; vision/presence partiels ; fleet/health partiels |
| **M4** Autonomie | Multi-agents + RAG + CI | B (V13–V14), G (V67) | **PARTIEL** | agent_loop actif ; RAG/qdrant partiels ; CI smoke incomplet |
| **M5** Release v0.2 | EXE + sync + index + thèmes | G (V61–V63), H (V75), I (V81) | **PARTIEL** | EXE v1.2.0-opal livré ; sync auto merged absent ; index sémantique partiel ; thèmes partiels |
| **M6** Monde 3D | Unreal + photogrammétrie + AR | C (V21–V28) | **ABSENT / PARTIEL** | 6/8 volumes ABSENT ; unreal_bridge partiel seulement |
| **M7** Horizon | OS créatif + souveraineté | J (V91–V100) | **PARTIEL** | OS kernel amorcé ; V93/V95/V100 ABSENT ; souveraineté non formalisée |

**Aucun jalon M1–M7 n'est atteint intégralement sur `main`.** Le jalon le plus avancé est **M5** (EXE v1.2.0-opal livré). Le plus en retard est **M6** (6 volumes 3D absents).

---

## Annexes

| Référence | Chemin |
|-----------|--------|
| Roadmap V100 | `FEUILLE-DE-ROUTE-GAIA-OPAL-V100.md` |
| État projet | `ETAT-PROJET.md` |
| Branche à fusionner | `origin/Ga-ia-pro-merged` |
| Diff branches | `git diff main..Ga-ia-pro-merged` (195 fichiers) |
| Version auditée | `VERSION` → `1.2.0-opal` |

---

*Document généré le 2026-08-08 · Audit consolidé 10 agents · 2 sessions · branche `main` @ `v1.2.0-opal`.*
