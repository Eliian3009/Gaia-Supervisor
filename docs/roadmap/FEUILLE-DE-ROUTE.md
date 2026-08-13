# 🗺️ FEUILLE DE ROUTE DÉTAILLÉE — GAIA-OPAL 100 VOLUMES

> **Source de vérité :** `docs/roadmap/volet-XX-*.md` (spec par volume)
> **Suivi continu :** `docs/roadmap/HISTORIQUE.md` (journal des faits)
> **Statut global : 30/100 (30 %) — Palier IV en cours**

---

## LÉGENDE

| Symbole | Signification |
|:---:|:---|
| ✅ | Terminé, vérifié (preuve ad-hoc), commité |
| 🔄 | En cours (agent actif) |
| ⏳ | À faire |
| 🔗 | Dépend du volume indiqué |

**Normes transverses (tous volumes) :** FR · zéro chemin/port/IP en dur (`gc.cfg`/`GAIA_BASE`) · subprocess `text=True, encoding='utf-8', errors='replace'` · Trust=0 (lire avant de modifier) · preuve ad-hoc `hermes-verify-*.py` (%TEMP%, purgé) · NE PAS commiter (le parent commit).

---

# PALIER I — FONDATIONS & KERNEL (Volumes 1-10) ✅ COMPLET

> Spec : `volet-01-fondations.md` · Objectif : noyau robuste, config unique, log structuré.

| Vol | Nom | Résumé | Fichiers | Critère clé | Statut |
|:--:|:--|:--|:--|:--|:--:|
| 1 | Boot robuste | Guard-fou 3 échecs → mode dégradé, boot.lock avec détection PID orphelin, log boot | `kernel/boot.py` | 0 crash au boot | ✅ |
| 2 | gaia_common | Source unique `gc` (cfg/path/run_cmd), 24 chemins en dur corrigés | `core/gaia_common.py` | 0 chemin en dur | ✅ |
| 3 | Bus IPC | ThreadingHTTPServer, messages `{id,type,payload,ts}`, heartbeat 5s, outbox + replay | `kernel/transport.py` | 100 msg round-trip | ✅ |
| 4 | NodeRegistry | 2 nœuds exacts (pc-puissance 10.0.0.1 compute / mini-pc 10.0.0.2 head), ping ICMP | `kernel/node.py` | Topologie RJ45 2 nœuds | ✅ |
| 5 | Dispatcher | Routes GAIA_TYPE_ROUTES (IA→compute, capture→head), file P0/P1, retry 3× | `kernel/gaia.py` | Priorité P0 avant P1 | ✅ |
| 6 | Supervision services | Restart max 3 → degraded, orphan threads, shutdown < 5s | `kernel/service.py` | Shutdown 2.12s mesuré | ✅ |
| 7 | Persistance | `state_store` atomique (tmp+rename), version + migration, checkpoints | `core/state_store.py` | 18/18 checks | ✅ |
| 8 | Logging | JSON `{ts,niveau,module,message}`, rotation 10Mo×5, console+file | `core/logger.py` | UTF-8 sans échappement | ✅ |
| 9 | Config | `gaia.json.example` 62 clés FR documentées, `validate_config()` au boot | `config/gaia.json.example` | 7/7 checks | ✅ |
| 10 | Packaging | `selftest.py` 8 checks, `tests/test_boot_chain.py`, smoke_test GREEN | `kernel/selftest.py` | SELFTEST OK 8 checks | ✅ |

**Validation palier I :** boot → config → bus → registry → dispatch → shutdown, 8/8 selftest. Commit : `6449b40`→`v10`.

---

# PALIER II — ORCHESTRATION MULTI-AGENT (Volumes 11-20) ✅ COMPLET

> Spec : `volet-02-orchestration.md` · Objectif : plusieurs agents collaborent sous supervision.

| Vol | Nom | Résumé | Fichiers | Critère clé | Statut |
|:--:|:--|:--|:--|:--|:--:|
| 11 | Pattern Supervisor | Découpe objectif → sous-tâches → délégation → synthèse, budget itérations, journal `N/total — %` | `kernel/supervisor_agent.py` | 10/10 checks | ✅ |
| 12 | Pattern Handoff | Transfert de contexte A→B (objectif/état/décisions/fichiers), détection boucle max 5 | `kernel/handoff.py` | 20/20 checks | ✅ |
| 13 | Pattern Group Chat | Salon multi-agents, vote majorité, consensus pondéré, arbitre sur égalité, plafond | `kernel/group_chat.py` | 20/20 checks | ✅ |
| 14 | Protocol A2A | AgentCard, registre, tâches standard, filtrage par capacité, publish `a2a.task` | `kernel/a2a.py` | 20/20 checks | ✅ |
| 15 | Mémoire agent | Court terme (fenêtre glissante) + long terme (persistant), consolidation | `kernel/agent_memory.py` | exit 0 | ✅ |
| 16 | Limites & quotas | Quota tokens/appels, file P0, alertes log sur refus | `kernel/budget.py` | exit 0 | ✅ |
| 17 | Évaluation croisée | Juge (grille) + Avocat (défense) + Évaluateur (synthèse), score pondéré, seuil | `kernel/eval.py` | exit 0 | ✅ |
| 18 | Auto-amélioration prompts | Contrats versionnés, journal échecs, A/B mesuré, validation humaine | `kernel/prompts.py` | exit 0 | ✅ |
| 19 | Boucle ORA | observe→reason→act→verify, budget actions, trust 0-3 (approve_fn), history rejouable | `kernel/ora_loop.py` | 23/23 checks | ✅ |
| 20 | Survie multi-agents | Fault injection, safe_run (max_faults), run_isolated (timeout thread), incident report | `kernel/fault_injection.py` | 10/10 checks | ✅ |

**Revue globale (2 agents) appliquée :** P0 deadlock budget.stats corrigé · P1 imports morts config · P1 fenêtre `_history` 100 · P1 vocabulaire compute · P2 imports morts retirés · selftest étendu palier II.
**Validation palier II :** kernel/__init__ exporte 8+ modules orchestration, selftest 8/8 après intégration.

---

# PALIER III — LLM & INFÉRENCE (Volumes 21-30) ✅ COMPLET

> Spec : `volet-03-llm.md` · Objectif : couche LLM robuste, locale d'abord, cloud en secours.

| Vol | Nom | Résumé | Fichiers | Critère clé | Statut |
|:--:|:--|:--|:--|:--|:--:|
| 21 | orca_orchestrator | Normalisation host (`0.0.0.0`→`http://127.0.0.1`), retry, logs appels (tokens/latence) | `modules/orca_orchestrator.py` | Normalisation OK | ✅ |
| 22 | Pool de modèles | 16 modèles dynamiques (config), profils défaut/code/vision/rapide, `list_models()` | `core/models_config.py` | `get_model('defaut')` OK | ✅ |
| 23 | RAG Gaia | Zéro chemin en dur (`gc.path('docs')`), citations sourcées, fallback BM25 | `modules/rag_docs.py` | Source par résultat | ✅ |
| 24 | Quantification GGUF | Bench Q4_K_M/Q5/Q6, règle 8B/9B documentée (VRAM 12 Go) | `scripts/bench/bench_quant.py` + `regle-8b-9b.md` | 12/12 checks | ✅ |
| 25 | Fallback OpenRouter | Bascule auto → nemotron-3-nano si Ollama KO, local-only sans clé, log | `core/gaia_common.py` | 15/15 checks | ✅ |
| 26 | Streaming & timeout | `stream=True` → générateur, timeouts progressifs, fermeture propre | `core/gaia_common.py` | stream+fallback coexistent | ✅ |
| 27 | Cache sémantique | Empreinte + similarité (Jaccard/embedding), TTL, persistance, LRU, thread-safe | `core/cache.py` | 18/18 checks | ✅ |
| 28 | Évaluation modèles | 30 questions (code/logique/FR/norme), score 0-1, latence, rapport JSON | `core/eval_models.py` | Bench réel qwen2.5:3b 0.72 | ✅ |
| 29 | Fine-tuning LoRA | Dataset 51 ex norme Gaia, QLoRA 8B, evaluate before/after, Modelfile | `scripts/finetune/` | dataset ≥ 10, Modelfile OK | ✅ |
| 30 | Observabilité LLM | Wrapper `observe_llm` (modèle/tokens/latence/succès), rapport + export JSON | `core/observability.py` | telemetry actif | ✅ |

**Validation palier III :** `ollama_chat(model, stream, fallback)` unifié, cache + bench + observabilité branchés. Commit : `vol21-23`, `vol24-26`, `vol27-30`.

---

# PALIER IV — UI/UX GAIA-OPAL (Volumes 31-40) 🔄 EN COURS

> Spec : `volet-04-ui.md` · Objectif : interface PyQt6 pro, cohérente, anti-slop, sans crash.

| Vol | Nom | Résumé | Fichiers | Critère clé | Statut |
|:--:|:--|:--|:--|:--|:--:|
| 31 | Architecture UI | Classes GaiaApp/Sidebar/Stack/Preview, bootstrap kernel→UI, fallback degraded, arrêt propre | `gaia_opal.py`, `gaia_opal_run.py` | 0 crash, fenêtre < 10 s | 🔄 |
| 32 | Thème unifié | Tokens THEME centralisés, QSS généré, 0 style inline, CONVENTIONS à jour | `ui/theme.py`, `ui/card_styles.py` | 1 source de thème | 🔄 |
| 33 | Panneaux dynamiques | Ajout/suppression à chaud, lazy-load, drag&drop, sauvegarde layout | `gaia_opal_panels.py`, `ui/` | switch < 100 ms | ⏳ 🔗31 |
| 34 | Modes Expert/Simple | 2 niveaux d'usage, bascule sans relancer, .bat sans GAIA_BASE forcé | `Lancer-GaiaOpal-Mode-*.bat` | bascule < 1 s | ⏳ 🔗32 |
| 35 | Onglet 🧊 3D | Panel3D prompt→STL, connexion `/api/3d/*`, aperçu trimesh, erreurs daemon | `gaia_app.py`, `modules/gaia_3d.py` | STL < 30 s | ⏳ 🔗33 |
| 36 | Onglet Unreal×Hermes | Statut/générer C++/compiler/PIE, workflow Trust=0, Remote Control | `gaia_app.py`, `core/unreal_client.py` | commandes UI → Unreal | ⏳ 🔗33 |
| 37 | Accessibilité | Raccourcis (Ctrl+T/F/Entrée), contraste AA, police réglable, tooltips | `gaia_opal.py`, `ui/theme.qss` | 20 raccourcis OK | ⏳ |
| 38 | Responsive/HiDPI | DPI awareness au démarrage, layouts proportionnels, 1080p/1440p/125-150 % | `gaia_opal_run.py`, `ui/` | rendu net partout | ⏳ |
| 39 | Anti-crash UI | Hook exceptions global → dialog+log, callbacks UI via signals, timeouts | `gaia_opal.py`, `core/exceptions.py` | 10 erreurs → 0 crash | ⏳ |
| 40 | Tests GUI | Suite smoke + screenshots automatiques + régression thème | `Lancer-Tests-GUI.bat`, `tests/gui/` | verte < 3 min | ⏳ 🔗31-39 |

**Validation palier IV :** UI stable 48 h, thème cohérent, 0 crash, tests GUI verts.

---

# PALIER V — SÉCURITÉ & HARDENING (Volumes 41-50) ⏳

> Spec : `volet-05-securite.md` · Objectif : surface d'attaque minimale, Trust=0, audit continu. Base : Phase 1+2 déjà appliquée (31/31 PASS), Norton désinstallé, Defender actif.

| Vol | Nom | Résumé | Fichiers | Critère clé | Statut |
|:--:|:--|:--|:--|:--|:--:|
| 41 | Audit continu | Scripts hermes-verify ad-hoc par changement, checklist ports/services/firewall, intégration CI | `scripts/audit/`, `tests/security/` | rejouable < 2 min, 0 faux positif | ⏳ |
| 42 | Restriction réseau | Règles Ollama LAN-only (existantes), 0 service sur 0.0.0.0 inutile, ports via gc.cfg | `scripts/security/`, `config/gaia.json` | 0 port public | ⏳ |
| 43 | SMB/RDP/IIS durcis | Vérifier persistance post-update (SMB1 off, signature, RDP off, IIS disabled) | `scripts/security/harden_smb.ps1` | 100 % persistant | ⏳ |
| 44 | LLMNR/NetBIOS/mDNS | Vérifier off après reboot, évaluer mDNS, audit nbtstat | `scripts/security/disable_llmnr.ps1` | 0 réponse LLMNR | ⏳ |
| 45 | UAC & privilèges | EnableLUA=1, ConsentPromptBehaviorAdmin=5, FilterAdministratorToken à évaluer, comptes propres | `scripts/security/uac.ps1` | 0 élévation silencieuse | ⏳ |
| 46 | AV & AV tiers | Defender AMRunningMode=Normal à chaque boot, signatures < 7 j, scan hebdo | `scripts/security/defender.ps1` | Defender actif + à jour | ⏳ |
| 47 | Secrets & OAuth | OAuth QR (ids jamais saisis), clés hors repo, .gitignore, confirmation avant envoi | `config/`, `core/secrets.py` | 0 secret dans git/logs | ⏳ |
| 48 | Sandbox subprocess | gaia_3d isolé, whitelist imports, sanitize exec/open, timeouts + kill | `core/sandbox.py`, `modules/gaia_3d.py` | 0 exécution non autorisée | ⏳ |
| 49 | Audit logs | auditpol échecs connexion, logs signés (hash), rétention 30 j, alertes ntfy | `scripts/security/auditpol.ps1`, `core/logger.py` | 100 % actions tracées | ⏳ |
| 50 | Pen-test interne | nmap local, bypass SMB/RDP/LLMNR, clés dans logs ?, rapport score ≥ 90 % | `scripts/security/pentest/` | 0 fail critique | ⏳ 🔗41-49 |

**Validation palier V :** audit 31/31 + pen-test interne 0 fail critique.

---

# PALIER VI — UNREAL ENGINE & 3D (Volumes 51-60) ⏳

> Spec : `volet-06-unreal.md` · Objectif : pipeline text→C++→build→PIE, meshes réalistes, photogrammétrie. Base : UE 5.8.1 + GaiaTestProject compilé (actor ToiletWithHumanHead OK).

| Vol | Nom | Résumé | Fichiers | Critère clé | Statut |
|:--:|:--|:--|:--|:--|:--:|
| 51 | Projet Unreal | Consolider .uproject (Engine 5.8, RemoteControl), Target.cs, git (sans Intermediate/Binaries/Saved), docs setup | `D:\UnrealProjects\GaiaTestProject`, `docs/UNREAL-HERMES.md` | reproductible machine neuve | ⏳ |
| 52 | Actor C++ | ToiletWithHumanHead : rotation Z paramétrable, spawn Remote Control, matériaux | `Source/.../ToiletWithHumanHead.h/.cpp` | acteur stable en PIE | ⏳ |
| 53 | Remote Control API | Plugin RC activé, endpoint HTTP port 30010, `unreal_remote_call`, éditeur ouvert | `core/unreal_client.py`, `config/gaia.json` | spawn distant < 1 s | ⏳ |
| 54 | Build UBT fiable | .NET 10 + VS2022, UBT GaiaTestProjectEditor, wrapper `build_unreal.bat` + log | `scripts/build_unreal.bat` | build incrémental < 1 min | ⏳ |
| 55 | Mesh réaliste | **DÉBLOQUER gaia_3d** (PYTHONPATH core/gaia_common + venv), 4 STL (base/tank/seat/head), daemon CadQuery chaud | `modules/gaia_3d.py`, `D:\Gaia\models` | 4 STL < 60 s, watertight | ⏳ |
| 56 | Import assets | Datasmith/Twinmotion : .udatasmith/.fbx/.obj → UE, nettoyage LOD/collisions | `core/datasmith_client.py` | import 100 Mo < 2 min | ⏳ |
| 57 | Photogrammétrie | RealityScan 2.2 : photos → maillage+textures → FBX/OBJ → Datasmith → UE | `core/realityscan_client.py` | scan→UE < 10 min | ⏳ |
| 58 | Play In Editor | Workflow 6 étapes Trust=0 : Génération→Revue→Validation→Écriture→Build→PIE, capture | `core/unreal_pie.py`, `scripts/` | pipeline < 5 min + preuve | ⏳ 🔗51-55 |
| 59 | LOD & perf | LODs 25/50/100 %, occlusion, nanite, texture streaming, bench FPS | `scripts/unreal_optimize/` | +50 % FPS | ⏳ |
| 60 | Tests 3D | Smoke build+spawn+PIE+capture, régression STL (volume/verts), RC testé, log | `tests/3d/`, `modules/gaia_3d.py` | verte < 10 min | ⏳ |

**Validation palier VI :** pipeline complet 6 étapes opérationnel + mesh réaliste importé (toilette+tête).

---

# PALIER VII — VISION & CAPTURE (Volumes 61-70) ⏳

> Spec : `volet-07-vision.md` · Objectif : perception locale fiable sur Mini-PC (face/présence/caméra) + VLM sur Puissance.

| Vol | Nom | Résumé | Fichiers | Critère clé | Statut |
|:--:|:--|:--|:--|:--|:--:|
| 61 | Face engine stable | Verrouiller cv2 4.9.0.80 + numpy 1.26.4 (fait), FIX WinError5 documenté, import paresseux | `modules/face_engine.py`, `bootstrap.py` | 0 crash d'import | ⏳ |
| 62 | Détection de présence | yunet ONNX, états absent/présent/inconnu, 3 frames anti-faux-positif, ntfy | `modules/presence.py` (existe), `core/events.py` | précision > 95 % | ⏳ |
| 63 | Capture MJPEG | Serveur FastAPI/uvicorn caméra→navigateur, latence < 200 ms, LAN only | `modules/capture.py`, `core/stream.py` | 15+ FPS, < 250 ms | ⏳ |
| 64 | Pipeline ffmpeg | Wrapper utf-8 errors=replace, enregistrement sur événement, rotation/purge | `modules/video.py`, `core/subprocess_utils.py` | 0 UnicodeDecodeError | ⏳ |
| 65 | AR Twinmotion live | Capture → texture live dans maillage, overlay Unreal, pose estimation | `modules/ar_bridge.py` | latence < 500 ms | ⏳ 🔗63 |
| 66 | VLM gemma4 | Ollama gemma4 4-bit (VRAM OK), `vision.analyze(image)`, routage capture→analyse, cache hash | `core/vision.py` | analyse < 10 s | ⏳ |
| 67 | Sécurité caméra | Flux 10.0.0.0/24 only, token rotation quotidienne, opt-in enregistrement, logs accès | `scripts/security/camera.ps1` | 0 accès non autorisé | ⏳ |
| 68 | Multi-caméra | Registre caméras, sync PTP/NTP (drift < 50 ms), mosaïque 2×2, bascule auto | `modules/camera_registry.py` | bascule < 2 s | ⏳ |
| 69 | Pré-processing | Normalisation luminosité/contraste/resize, debruitage léger, exif, par-caméra config | `core/image_utils.py` | < 10 ms/frame | ⏳ |
| 70 | Bench vision | Précision face (TP/FP), présence (latence), VLM (exactitude), dataset local, alerte > 10 % | `tests/vision/` | rejouable < 10 min | ⏳ |

**Validation palier VII :** face + présence + flux stables 72 h, bench vision documenté.

---

# PALIER VIII — OUTILS & INTÉGRATIONS (Volumes 71-80) ⏳

> Spec : `volet-08-outils.md` · Objectif : ToolRegistry (~133 outils) professionnel, MCP standard, intégrations sécurisées.

| Vol | Nom | Résumé | Fichiers | Critère clé | Statut |
|:--:|:--|:--|:--|:--|:--:|
| 71 | ToolRegistry robuste | Enregistrement déclaratif (nom/schéma/permission/nœud), validation args, timeout+retry, catalogue versionné | `registry/`, `core/tool_registry.py` | 133 outils → 100 % appelables | ⏳ |
| 72 | Serveur MCP | stdio/HTTP, schéma name/description/inputSchema, auth token/OAuth, interop Hermes/OpenCode/Cursor | `core/mcp_server.py` (existe), `integrations/` | conformité spec MCP | ⏳ |
| 73 | Intégrations externes | Un module par intégration, feature flags, credentials gc.cfg+secrets, statut UI | `integrations/` | 0 intégration casse les autres | ⏳ |
| 74 | Skills réutilisables | SKILL.md pour workflows (build/audit/3D), testés exécutables, versionnés | `skills/`, `docs/` | 100 % workflows critiques couverts | ⏳ |
| 75 | API internes | /api/3d, /api/chat, /api/system, /api/vision, pydantic, OpenAPI, versionnage /api/v1 | `supervisor.py`, `core/api.py` | 100 % endpoints documentés | ⏳ |
| 76 | Notifications | ntfy topic par événement, priorités, transport Tailscale (iPhone)+LAN, test bout en bout | `core/notify.py` | livraison < 5 s | ⏳ |
| 77 | OAuth apps | QR PKCE (scan→token), chiffré DPAPI, rotation, contrôle total confirmé | `core/oauth.py` (existe oauth_qr), `integrations/` | 0 identifiant saisi | ⏳ |
| 78 | Calendrier & mail | Agenda GCal (daily_agent), mail lire/rechercher/envoyer avec confirmation, résumé quotidien cron | `modules/agenda.py`, `modules/mail.py` | 0 envoi non validé | ⏳ |
| 79 | Stockage & vault | Vault `D:\Gaia\vault`, indexation + recherche, sauvegarde chiffrée hebdo, rétention | `vault/`, `core/vault.py` | restauration < 10 min | ⏳ |
| 80 | Documentation auto | OpenAPI→markdown, docstrings→pages, CHANGELOG auto, vérif liens | `docs/`, `scripts/gen_docs.py` | docs à jour < 5 min | ⏳ |

**Validation palier VIII :** ToolRegistry 133 outils stables + MCP actif + 5 intégrations testées.

---

# PALIER IX — DÉPLOIEMENT & DISTRIBUTION (Volumes 81-90) ⏳

> Spec : `volet-09-deploiement.md` · Objectif : livraison pro (EXE, MAJ, rollback, CI/CD) en contournant Device Guard proprement.

| Vol | Nom | Résumé | Fichiers | Critère clé | Statut |
|:--:|:--|:--|:--|:--|:--:|
| 81 | PyInstaller maîtrisé | build_exe.ps1 one-file → Desktop\Gaia-Opal-v0.1.exe (143 Mo), spec versionnée, build isolé | `build_exe.ps1`, `build_opal.spec`, `deploy_exe.py` | build < 10 min, EXE < 200 Mo | ⏳ |
| 82 | Signature & Device Guard | Constat Device Guard bloque non signés (fait), fallback .bat/.lnk, cert auto-signé à évaluer | `Lancer-GaiaOpal-Log.bat`, `Install-DesktopShortcut.ps1` | 1 launcher à jour | ⏳ |
| 83 | Raccourcis & lancement | .lnk bureau → .bat → gaia_opal_run.py, log visible, icône propre | `Install-DesktopShortcut.ps1` | 0 doublon, < 10 s | ⏳ |
| 84 | MAJ automatiques | Manifeste VERSION+JSON (hash/notes), vérif opt-in, swap atomique, rollback auto | `core/updater.py`, `VERSION` | MAJ < 5 min | ⏳ |
| 85 | Distribution RJ45 | Bundle EXE+config+models → SMB local, sync versionnée, Link-MiniPC.ps1, vérif hash | `Link-MiniPC.ps1`, `Setup-MiniPC-Access-Robust.ps1` | déploiement < 10 min | ⏳ |
| 86 | Conteneurisation | Docker présent → évaluer (RAG/API/workers, pas la UI), compose+healthchecks, sinon documenter | `deploy/docker/` | décision documentée | ⏳ |
| 87 | CI/CD | Pipeline local : lint→unit→intégration→EXE→artifacts, gates, journal horodaté | `scripts/ci/`, `Lancer-Checklist-V1.0.1.bat` | pipeline < 20 min | ⏳ |
| 88 | Releases versionnées | Tag vX.Y, VERSION+CHANGELOG auto, notes, archive EXE+checksums+docs | `VERSION`, `CHANGELOG.md` | 0 release sans tag | ⏳ |
| 89 | Rollback | 3 dernières versions, sauvegarde config avant MAJ, procédure copier-coller, test réel | `core/updater.py`, `docs/ROLLBACK.md` | rollback < 5 min | ⏳ 🔗84 |
| 90 | Télémétrie opt-in | Événements anonymes (jamais contenu/IP/chemins), opt-in 1er lancement, export local | `core/telemetry.py` (existe) | opt-out 1 clic | ⏳ |

**Validation palier IX :** EXE signé ou fallback .bat documenté, MAJ + rollback testés, release v1.1.

---

# PALIER X — QUALITÉ, TESTS & OBSERVABILITÉ (Volumes 91-100) ⏳

> Spec : `volet-10-qualite.md` · Objectif : discipline pro — suite verte, observabilité, zéro régression.

| Vol | Nom | Résumé | Fichiers | Critère clé | Statut |
|:--:|:--|:--|:--|:--|:--:|
| 91 | Tests unitaires pytest | gaia_common/dispatcher/registry/cache, fixtures gaia.json isolé, gate CI, couverture ≥ 70 % | `tests/`, `conftest.py` | 0 test flaky | ⏳ |
| 92 | Tests d'intégration | boot→bus→registry→3 modules, ports dédiés, chemins temp, ordre déterministe | `tests/integration/`, `smoke_test.py` | 100 % intégrations testées | ⏳ |
| 93 | Revue de code | Workflow Nemotron PENDING→batch P0→P1→validation, revue COMPLÈTE, multi-modèles | `REVIEW-BOUCLE-latest.md` | 0 fail P0 | ⏳ |
| 94 | Observabilité centralisée | Traces par requête (id/durée/erreur), métriques latence/erreur/tokens/file, logs JSON corrélés | `core/telemetry.py`, `core/logger.py` | 100 % requêtes tracées | ⏳ |
| 95 | Monitoring & santé | Healthchecks CPU/RAM/VRAM/disque/services/bus, alerte ntfy seuils, watcher os.py, auto-remediation 3× | `core/health.py`, `supervisor.py` | détection < 30 s | ⏳ |
| 96 | Profiling perf | Boot/chat/RAG/vision/3D, baseline versionnée, chasse fuites (QWidget/VRAM/threads) | `tests/perf/`, `docs/BENCHMARKS.md` | boot < 30 s, 0 fuite | ⏳ |
| 97 | Documentation à jour | ARCHITECTURE/CONVENTIONS/README/FEUILLE-DE-ROUTE vivantes, 1 volume→1 section doc | `docs/` | 0 lien mort | ⏳ |
| 98 | Audit accessibilité | WCAG 2.1 AA auto, navigation clavier étendue, daltonisme (palette secours), lecteurs | `ui/theme.qss`, `tests/accessibility/` | 100 % critères OK | ⏳ |
| 99 | Boucle bêta | Channel bêta updater, feedback structuré, demandes triées P0/P1/P2, revue post-release | `docs/FEEDBACK.md`, `core/updater.py` | cycle < 2 semaines | ⏳ |
| 100 | Livraison pro | Freeze features, stabilité 2 semaines, suite verte + audit 31/31 + pen-test 0 fail, tag v1.0, checklist signée | `VERSION`, `CHANGELOG.md`, `docs/` | v1.0 livrée | ⏳ |

**Validation palier X :** suite verte 100 %, observabilité 100 %, v1.0 livrée.

---

## 📈 SYNTHÈSE & PLAN D'EXÉCUTION

### Avancement
```
Palier I   ██████████████████ 10/10 ✅
Palier II  ██████████████████ 10/10 ✅
Palier III ██████████████████ 10/10 ✅
Palier IV  ████████░░░░░░░░░░  2/10  🔄 (V31-32 agents)
Palier V   ░░░░░░░░░░░░░░░░░░  0/10  ⏳
Palier VI  ░░░░░░░░░░░░░░░░░░  0/10  ⏳
Palier VII ░░░░░░░░░░░░░░░░░░  0/10  ⏳
Palier VIII░░░░░░░░░░░░░░░░░░  0/10  ⏳
Palier IX  ░░░░░░░░░░░░░░░░░░  0/10  ⏳
Palier X   ░░░░░░░░░░░░░░░░░░  0/10  ⏳
TOTAL      ████████████████░░  30/100 (30 %)
```

### Dépendances critiques
- **V33 ← V31-32** (panneaux dynamiques nécessitent archi + thème)
- **V35 ← V33** + **V55** (onglet 3D nécessite gaia_3d débloqué)
- **V55 = DÉBLOQUEUR** : fix PYTHONPATH gaia_3d → STL toilette+tête (demande utilisateur directe)
- **V58 ← V51-55** (PIE nécessite projet + actor + RC + meshes)
- **V89 ← V84** (rollback nécessite updater)
- **V92 ← V91**, **V95 ← V94**, **V100 ← tout**

### Ordre d'exécution recommandé
1. **Finir Palier IV** (V31-40) — 2 agents/batch (les 3 provoquent des 429)
2. **Palier VI V55** : débloquer gaia_3d (STL toilette+tête) — demande utilisateur
3. **Palier III fini** → Palier V (sécurité, s'appuie sur l'existant durci) + Palier VII (vision, réutilise modules existants)
4. **Palier VIII** (ToolRegistry/MCP/API existent déjà — intégration) puis **IX** (déploiement)
5. **Palier X** en continu (qualité transversale, V93 revue = boucle récurrente)

### Estimation temps réel (2 agents/batch, ~6 min/batch)
- Palier IV (V31-40) : ~45 min
- Palier V (41-50) : ~40 min
- Palier VI (51-60) : ~50 min (V55 = le plus long)
- Palier VII (61-70) : ~45 min
- Palier VIII (71-80) : ~40 min
- Palier IX (81-90) : ~40 min
- Palier X (91-100) : ~45 min
- **TOTAL restant : ~4 h 30** (2 agents, avec vérifs ad-hoc)

### Mise à jour
Cette feuille de route est mise à jour à **chaque commit de volume** (statut ✅/🔄) dans `HISTORIQUE.md` (journal) — la table ci-dessus est la vue d'ensemble.
