# Feuille de route Gaia-Opal — V1 → V100 (restructurée)

> Cluster RJ45 : Puissance `10.0.0.1` (RTX 4070 Ti 12 Go, Ollama) ↔ Mini-PC `10.0.0.2` (Ryzen9)
> Principe : **100% offline / Trust=0** · PyQt6 · Ollama local · pas de cloud
> Restructuration : **10 catégories × 10 volumes = 100**, chaque volume = 5 idées concrètes
> Sources : recherches GitHub/HF (SDXL Turbo, LCM, SD3.5, ControlNet, LoRA, crewAI, AutoGen,
> Microsoft Agent Framework, torch.compile 1.5-3.5×, quantization 8-bit, TEE) + agents multi-rôles
> (Sécurité, 3D/Unreal, R&D) + idées validées session.

## Index des 10 catégories

| Cat | Axe | Volumes |
|-----|-----|---------|
| **A** | Fondations & Cœur | V1-V10 |
| **B** | Intelligence & Agents | V11-V20 |
| **C** | Création Visuelle (3D/Unreal/AR) | V21-V30 |
| **D** | Multimodal & Sens (voix/vision/présence) | V31-V40 |
| **E** | Cluster & Réseau (RJ45/SMB) | V41-V50 |
| **F** | Sécurité & Confiance (Trust=0) | V51-V60 |
| **G** | Déploiement & Écosystème | V61-V70 |
| **H** | Performance & Données | V71-V80 |
| **I** | UX & Ergonomie | V81-V90 |
| **J** | Horizon & Vision | V91-V100 |

> Format par volume : `| Vxx | Thème | 5 idées (offline-first) | Gain |`

---

## 🅰️ Catégorie A — Fondations & Cœur (V1-V10)

| Vol | Thème | 5 idées | Gain |
|-----|-------|---------|------|
| V1 | Lancement | Raccourci bureau permanent ; `gaia.json["base"]=D:\Gaia` restaure re-exec venv ; log parallèle `Lancer-GaiaOpal-Diag.bat` ; crash « fenêtre disparaît » corrigé ; boot `Gaia-OS Ready` | Démarrage fiable |
| V2 | Live Créations v1 | Panneau latéral feed live ; bus `creations_bus` ; poll 1.5s ; miniatures ; dédup ; clear | Voir les créations en direct |
| V3 | Live Créations v2 | Émissions dreams/3D ; filtres Tous/Images/3D/Preuves ; viewer plein écran double-clic | Tri + inspection |
| V4 | Qualité image backend | `image_quality.py` : enrich prompt LLM (`huihui-4:8b`) ; neg défaut ; 5 presets (cinéma/photo/oneirique/esquisse/3D) ; seed lock | Rendu pro sans effort |
| V5 | Qualité image UI | App `Images` (`ImageGenPanel`) : prompt, presets, enrich, neg, seed+variante, résolution → thread | Contrôles exposés |
| V6 | Audit qualité | Corrections P0/P1/P2 chemins durs → `GAIA_BASE` (rag_docs, alerts, gaia.json, prompt_contract, legacy camera) ; `RAPPORT-AUDIT-QUALITE.md` | Code propre |
| V7 | Recherche inspiration | Tableau 15 sources GitHub+HF (A1111/Forge/Fooocus/LCM/SDXL) | Capitalisation |
| V8 | Modèles image | SD-Turbo (1 step), SD 1.5 (20 steps), SD 2.1 (25 steps) ; backend LCM à ajouter | Échelle qualité/vélocité |
| V9 | RAG docs | `markitdown_ingest.py` (gracieux) ; `rag_docs.py` BASE→GAIA_BASE ; extensions étendues | Ingestion tout format |
| V10 | Tests ad-hoc | Vérification exit 0 par changement ; temp purgé ; preuve d'exécution réelle | Non-régression |

---

## 🅱️ Catégorie B — Intelligence & Agents (V11-V20)  *(agent R&D)*

| Vol | Thème | 5 idées (technos réelles) | Gain |
|-----|-------|---------------------------|------|
| V11 | Image offline | Ollama+ComfyUI+FLUX.1 GGUF Q4+CUDA ; postes Windows ; postes sans GPU cloud | 100% local |
| V12 | Contrôle composition | ControlNet (pose/depth/scribble)+SDXL ; IP-Adapter réf multi-img ; character sheet LoRA | Création dirigée |
| V13 | Agents autonomes | ReAct (LangChain)+Ollama ; Browser Use+Playwright ; OpenInterpreter sandbox ; Codex/Claude Code via Hermes ; supervision cam YOLOv8 | Autonomie |
| V14 | RAG & mémoire | BM25+vectoriel (Chroma/Qdrant) ; mémoire glissante (LangGraph) ; LLM-Wiki ; recherche privée (Qdrant embedded+bge-m3) | Mémoire fiable |
| V15 | Fine-tuning | DPO/TRL+LoRA+unsloth ; distillation→nemotron-nano ; mergekit (model soup) ; router MoE ; synthèse Self-Instruct | Modèles maison |
| V16 | Optimisation inférence | Speculative decoding (vLLM) ; batching continu ; AWQ/GPTQ<8Go ; offload RJ45 (Gaia mesh) ; WebGPU transformers.js | Vélocité |
| V17 | Multimodal agents | LLaVA/Qwen2-VL→outil ; édition NL ; doc→image (Excalidraw) ; QA UI Playwright+vision ; img→vidéo FLUX.3 | Vision-to-action |
| V18 | Orchestration | AutoGen (rôles Juge/Avocat) ; LangGraph (checkpoint) ; parallel-teams isolated ; MCP unifié ; loop-engineering | Robustesse |
| V19 | Vidéo générative | FLUX.3 img2vid (keyframe fixe) ; storyboard 1-10 imgs ; txt2vid+audio ; continuation ≤15s ; MJPEG cam→nav | Mouvement |
| V20 | Sécurité R&D | windows-security-audit ; validation-arch gate ; tests ad-hoc obligatoires ; self-improving-prompts (DSPy) ; gaia-os-audit (gaialyzer) | Confiance dev |

---

## 🅲️ Catégorie C — Création Visuelle 3D/Unreal/AR (V21-V30)  *(agent 3D)*

| Vol | Thème | 5 idées | Gain |
|-----|-------|---------|------|
| V21 | Pipeline Photogrammétrie | Assistant capture guidée ; batch dossiers→mesh ; retouche texture non destructive ; débruitage nuage ; EXIF→géoréf | Scans propres |
| V22 | Intégration Unreal | Exporteur .uasset PBR ; bridge socket live ; presets lumière Lumen ; LOD auto ; validation conformité | Monde Unreal |
| V23 | Assets 3D procéduraux | Roches paramétriques seedées ; matériaux Gaia (brun/grain) ; ISM instancié ; patine ; remix scans | Bibliothèque |
| V24 | Capture terrain | Drone-to-Gaia (DJI) ; LiDAR fusion ; street-view mobile IMU ; masquage passants ; heightmap | Terrain réel |
| V25 | Optimisation perf | Compression Draco ; atlas UV ; decimation adaptative ; cache GPU ; profilage FPS/poly | Léger |
| V26 | LOD & Streaming | Tiling tuilé ; transitions fondues ; HLOD ; priorité distance ; prévisu hors-ligne | Grands mondes |
| V27 | AR / VR | Export XR Quest ; ancrage spatial ; visite immersive ; mains VR ; passthrough annoté | Immersion |
| V28 | Simulation environnement | Cycle jour/nuit ; météo procédurale ; végétation réactive ; eau/caustiques ; saisonnalité | Réalisme |
| V29 | Automation / CLI | CLI `gaia-opal` headless ; batch Python ; webhooks ntfy ; file distribuée (Puissance↔Mini-PC) ; rapports PDF | Pipeline CI |
| V30 | Visualisation / UI | Thème brun grain ; viewport A/B ; mini-carte ; inspecteur mesh ; galerie Three.js | Clarté |

---

## 🅳️ Catégorie D — Multimodal & Sens (V31-V40)  *(en attente agent Audio ; idées de base)*

| Vol | Thème | 5 idées | Gain |
|-----|-------|---------|------|
| V31 | TTS local | edge-tts / OpenAI TTS local ; voix FR ; cache audio ; sélection timbre ; mode hors-ligne | Gaia parle |
| V32 | STT local | Whisper (Nous actif) ; commandes vocales ; dictée créations ; filtrage bruit ; offline | Main libre |
| V33 | Avatar & présence | Visage détecté Mini-PC pilote UI ; réaction émotionnelle ; état「qui est là」 ; historique présence ; alerte absente | Personnalisation |
| V34 | Synthèse émotionnelle | Ton adapté au contexte (alarme=grave) ; prosodie ; silence intelligent ; ponctuation parlée ; mode débrief | UX humane |
| V35 | Mode conférence | Gaia dicte compte-rendu des créations à voix haute ; résumé session ; export audio ; programmation ; pause | Débrief |
| V36 | Vision & caméra | Flux MJPEG Mini-PC→Puissance ; supervision ; détection objet ; seuil facial ; overlay annon | Surveillance |
| V37 | Domotique lien | Gaia↔Home Assistant ; scènes ; capteurs ; thermosta ; mode cinéma | Lieu réactif |
| V38 | Capteur→création | Webcam init_image img2img ; AR preview overlay ; scan→STL ; green screen ; timelapse | Réel→virtuel |
| V39 | Musique locale | musicgen/audiocraft offline ; SFX auto ; lip-sync ; mixeur live ; podcast auto | Bande-son |
| V40 | Sensor fusion | Présence+vision+audio unifiés ; dashboard sensor ; corrélation ; alertes multi ; mode calme | Comprehension |

---

## 🅴️ Catégorie E — Cluster & Réseau RJ45 (V41-V50)

| Vol | Thème | 5 idées | Gain |
|-----|-------|---------|------|
| V41 | Setup SMB Mini-PC | `setup-minipc-gaia-share.ps1` (partage `gaia`, firewall 445 scoping 10.0.0.1, SMB1 off) | Partage fichiers |
| V42 | Mapping lecteur | `net use z: \\10.0.0.2\gaia` validé ; reconnexion auto ; fallbacks ; droit ACL | Accès transparent |
| V43 | Ollama remote | Mini-PC utilise `huihui-4:8b` sur Puissance :11434 ; load balancing ; cache modèles ; fallbacks | Compute partagé |
| V44 | Orchestration Ga-ia | Tâches IA→Puissance, capture→Mini-PC ; dispatch ; file ; priorité | Répartition charge |
| V45 | Supervision réseau | Ping 10.0.0.2 ; alertes coupure ; MTU/Jumbo ; diagnostique ; historique | Fiability |
| V46 | Sécurité LAN | Pare-feu strict ; pas 0.0.0.0 ; VLAN dédié ; chiffrement SMB3 ; audit connexions | Local sûr |
| V47 | Sync bidirectionnelle | rsync/sync `Gaia-Opal-Work`↔Mini-PC ; git pull auto ; conflit resolve ; backup | Toujours à jour |
| V48 | Mode nomade | Si Mini-PC absent → tout sur Puissance ; dégradation ; reprise ; notif | Résilience |
| V49 | Monitoring cluster | Tableau bord 2 PC (CPU/GPU/RAM/Ollama) ; heatmap ; alertes ; export | Pilotage |
| V50 | Extension nœuds | Plusieurs Mini-PC en grappe RJ45 ; mesh ; rôle tête/puissance ; scale ; discovery | Fédération |

---

## 🅵 Catégorie F — Sécurité & Confiance (V51-V60)  *(agent Sécurité)*

| Vol | Thème | 5 idées (offline-first) | Gain |
|-----|-------|-------------------------|------|
| V51 | Confidentialité locale | Chat JSONL vault local ; RAG nomic-embed-text localhost ; exclusion torch/diffusers du .exe ; subprocess venv ; cfg() pas de littéraux | Zéro fuite |
| V52 | Chiffrement repos | AES JSONL chat (passphrase) ; chiffre dossier `base_memory` ; SHA-256 .gguf au boot ; wipe %TEMP% ; signature archives | Données privées |
| V53 | Auth & accès | Verrou session PIN ; .exe léger vs subprocess ; `_has_torch` reject ; `_busy` anti-double ; ACL GAIA_BASE | Surface réduite |
| V54 | Intégrité LLM | Empreinte nemotron-nano:9b ; blocage si mismatch ; version par requête ; bind localhost seul ; mode dégradé sûr | Modèle fiable |
| V55 | Isolation sandbox | .exe one-file isolé ; PYTHONPATH vidé subprocess ; excludes PyQt inutiles ; serveur :8001 subprocess ; console=False | Surface min |
| V56 | Auditabilité | `core/error_log.py` hooks ; log ToolRegistry (133 outils) ; horodatage ; `qInstallMessageHandler` Qt ; export lisible | Crash jamais invisible |
| V57 | Sécurité build | `build_opal.spec` versionné ; checksums wheels ; anti-python système ; .exe debug séparé ; nettoyage dist_op | Reproductible |
| V58 | Réseau local | Ollama 127.0.0.1 ; :8001 localhost ; aucun DNS externe ; détection exfil ; cfg() centralisé | LAN fermé |
| V59 | Résilience offline | Fallback heuristique ; cache embeddings ; redémarrage serveur cam ; sd-turbo secours ; 0 tiers critique | Fonctionne débranché |
| V60 | Gouvernance | Overlay OFFLINE/Local ; bannière si réseau ; politique FR ; purge 1 clic ; code auditable | Contrôle user |

---

## 🅶️ Catégorie G — Déploiement & Écosystème (V61-V70)  *(en attente agent DevOps ; idées de base)*

| Vol | Thème | 5 idées | Gain |
|-----|-------|---------|------|
| V61 | EXE frozen | PyInstaller one-file `Gaia-Opal-v0.2.exe` via `image_gen_cli.py` ; excludes torch ; console=False | Double-clic |
| V62 | Installateur | `.bat`/`msi` setup venv+raccourci+partage SMB ; détection Python ; rollback ; uninstall | Onboarding |
| V63 | Sync repo | `git pull` auto `Ga-ia-pro-merged` les 2 PC ; branch protection ; tag release ; CHANGELOG | Toujours à jour |
| V64 | Plugins tiers | API apps ; template panneau 10 min ; hot-reload ; SDK `import gaia` ; registry dynamique | Extensibilité |
| V65 | Marketplace presets | Partage styles/prompts entre instances ; validation ; catalogue ; import/export ; versioning | Réseau local |
| V66 | Mode démo | Instance publique safe (filtres) ; showcase ; capture ; replay ; feedback | Adoption |
| V67 | CI local | pytest + smoke UI headless ; build automatique ; artefacts ; notif ; rollback | Qualité |
| V68 | Monitoring prod | Logs centralisés ; alertes ; dash health ; traces ; SLA local | Supervision |
| V69 | Documentation | Guide FR pas-à-pas (copier-coller) ; tutos ; FAQ ; vidéos ; glossaire | Autonomie user |
| V70 | Communauté | Contrib guide ; licence claire ; issues template ; discussions ; showcase | Écosystème |

---

## 🅷 Catégorie H — Performance & Données (V71-V80)

| Vol | Thème | 5 idées | Gain |
|-----|-------|---------|------|
| V71 | torch.compile | `torch.compile` transformer/VAE (1.5-3.5×) ; warmup ; max-autotune ; CUDA graphs ; channels_last | Vélocité |
| V72 | Quantization | T5 8-bit SD3.5 ; LoRA 4-bit ; GGUF Q4_K_M ; AWQ/GPTQ ; offload CPU | VRAM |
| V73 | Cache GPU persistant | Pipe reste chargé ; reuse cross-génération ; preload modèles ; unload intelligent ; profil | 0 reload |
| V74 | Batch generation | N images parallèle si VRAM ; queue ; priorités ; split VRAM ; agrégation | Débit |
| V75 | Index sémantique | nomic-embed-text local ; Chroma/Qdrant embedded ; recherche ; clustering ; similarité | Mémoire |
| V76 | Mémoire épisodique | Sessions passées ; ce qui a été créé/dit ; timeline ; rejoue ; exporte | Continuité |
| V77 | Déduplication | Pas de ré-ingest docs/images ; hash ; near-duplicate ; nettoyage ; stats | Propre |
| V78 | Profiling live | Tableau FPS/VRAM/CPU ; bottleneck ; recommandations ; historique ; alertes | Optim |
| V79 | Mode éco | Réduit steps/résolution si batterie/charge ; throttle ; bascule modèle léger ; notif | Préservation |
| V80 | Stockage intelligent | Triage créations ; archival ; compression ; SMB backup ; purge auto | Disque sain |

---

## 🅸️ Catégorie I — UX & Ergonomie (V81-V90)

| Vol | Thème | 5 idées | Gain |
|-----|-------|---------|------|
| V81 | Thèmes multiples | Wasteland + clair + scientist ; switch ; persistance ; CSS coher ; dark default | Choix |
| V82 | Layout sauvegardable | Position panneaux mémorisée ; presets ; reset ; multi-écran ; snap | Confort |
| V83 | Raccourcis clavier | Ctrl+G générer, Ctrl+L live ; map customizable ; hints ; mode vim ; discoverability | Vitesse |
| V84 | Mode tactile | Gros boutons ; écran PC Puissance ; gestures ; calibration ; kiosk | Flex |
| V85 | Aide contextuelle | Tooltip par panneau ; onboarding ; assistant ; recherche aide ; tuto inline | Onboarding |
| V86 | Feed ergonomique | Auto-scroll pause survol ; mini-viewer overlay ; zoom ; tri ; recherche | UX |
| V87 | Notifications | Toast non bloquant ; priorité ; historique ; mute ; son local | Information |
| V88 | Accessibilité | Contrastes ; taille texte ; lecteur écran ; navigation clavier ; daltonisme | Inclusif |
| V89 | Mode focus | Cache panneaux ; zen ; raccourci ; session unique ; plein écran | Concentration |
| V90 | Personnalisation | Accent couleur ; fonts ; density ; langue ; layout par user | Propriété |

---

## 🅹️ Catégorie J — Horizon & Vision (V91-V100)

| Vol | Thème | 5 idées | Gain |
|-----|-------|---------|------|
| V91 | OS créatif | Gaia-Opal comme OS à part entière (fenêtrage, apps, launcher) | Ambition |
| V92 | Edge AI farm | Plusieurs Mini-PC en grappe RJ45 (scale hors nuage) | Fédération |
| V93 | Modèle maison distillé | Fine-tune léger sur tes créations (style perso) | Propriété |
| V94 | Studio complet | Image+3D+voix+monde Unreal en un flux | Studio local |
| V95 | Open source friendly | Licence claire + contrib guide + issues template | Communauté |
| V96 | Charte Trust=0 | Document principes (offline, contrôle, transparence) | Éthique |
| V97 | Souveraineté données | Tes créations restent à toi ; export total ; portabilité ; 0 lock-in | Liberté |
| V98 | Éducation | Mode pédagogique explique chaque étape ; tutos ; quiz ; guided | Pédagogie |
| V99 | Roadmap vivante | Doc auto-généré depuis commits ; versions ; trend | Documentation vivante |
| V100 | Manifeste Gaia | Vision long-terme ; valeurs ; engagement user ; pacte ; ouverture | Sens |

---

## 🏁 Jalons transversaux

| Jalon | Catégories | Contenu |
|-------|-----------|---------|
| **M1** Cluster | E (V41-42), F (V58) | SMB `gaia` + Ollama remote + mapping `z:` validé |
| **M2** Image studio | A (V4-5), B (V11-12), H (V71-73) | LCM + Hi-Res + presets + torch.compile |
| **M3** Supervision live | C (V30), D (V36), E (V49) | Live Créations + présence + dashboard cluster |
| **M4** Autonomie | B (V13-14), G (V67) | Multi-agents + RAG + CI |
| **M5** Release v0.2 | G (V61-63), H (V75), I (V81) | EXE + sync + index + thèmes |
| **M6** Monde 3D | C (V21-28) | Unreal + photogrammétrie + AR |
| **M7** Horizon | J (V91-100) | OS créatif + souveraineté |

---

*Vérifié : V1-V10 livrés & poussés (`Ga-ia-pro-merged`) avec preuves ad-hoc (6/6 à 12/12 PASS).
Agents multi-rôles (Sécurité, 3D/Unreal, R&D) ont nourri F/C/B. Audio (D) & DevOps (G) complétés
dès leurs retours. Recherche GitHub/HF ancrée (SDXL Turbo, LCM, SD3.5, ControlNet, LoRA, crewAI,
AutoGen, MS Agent Framework, torch.compile, quantization 8-bit, TEE).*
