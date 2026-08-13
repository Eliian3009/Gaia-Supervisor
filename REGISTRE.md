# REGISTRE Gaia-Supervisor

État de fusion, inventaire des outils (ToolRegistry) et pipelines recommandés.
Généré le 2026-07-31. Source unique de vérité : `kernel/tool.py` (`get_tool_registry()`).

## 1. Branches — état de fusion (2026-07-31)

Toutes les branches de travail sont **fusionnées dans `main`** (fast-forward ou
déjà ancêtres). Backup posés via tags `backup/pre-merge-*` sur chaque branche.

| Branche | Tip | Dans main ? | Note |
|---|---|---|---|
| `main` | `a5066fd` | — | branche unique de référence |
| `feat/scripts-modules-mistral` | `a5066fd` | ✅ | fix P0/P1 + function-calling |
| `Ia-principal-camera-voix-reco` | `a4a0e79` | ✅ | ancêtre de mistral |
| `feat/scripts-modules` | `ef8e945` | ✅ | ancêtre de mistral |
| `creation-3d` | `ce75a2e` | ✅ | ancêtre de main (outils 3D inclus) |

> `creation-3d` et `memoir` conservent leur `core/` isolé (worktrees séparés) :
> on n'écrase pas leur `core/memory_store.py` / `presence.py` depuis ici.
> Leurs outils 3D sont exposés via `modules/gaia_3d.py` (catégorie `3d`).

## 2. Norme commune (NORME Gaia)

- **Aucun chemin / IP / port en dur** dans la logique métier.
  Source unique : `core/gaia_common.py` (`gc.cfg(...)`) + override env `GAIA_BASE`.
- **Port Ollama** : `11434` (défaut toléré, sinon via `OLLAMA_BASE`).
- **PYTHONPATH** au runtime : `.;./core;./modules;./kernel`.
- **100 % local / privé / offline / gratuit** (sauf OAuth optionnel).
- **Langue** : français (UI + réponses Gaia).
- **ToolRegistry** : enregistrement auto des modules (`@tool` ou `scan_all`).

## 3. Inventaire des outils (138 utiles / 151 enregistrés*)

\*Les 151 incluent des symboles stdlib captés par introspection (`Path`, `Any`,
`Dict`, classes exposées). Les 138 ci-dessous sont les vrais outils actionnables.

### general (26)
agenda_add, agenda_due_now, agenda_list, create_contract, detect_changes,
get_mcp_client, is_gaia_path, list_all, list_devices, list_dshow_names,
mcp_generate_response, ping, resolve_gaia_file, safe_join, select_backend,
status, tool, GaiaMCPClient, ProfileManager, PromptContract,
PromptContractManager, TelemetryCollector, TelemetryEvent

### vision (19)
camera_status, consolidate_from_frame, flash_firmware, illustrate,
inject_extension, is_recommended_applied, list_archive, list_cameras,
mcp_face_recognize, recommended_threshold, register_default_contracts,
run_extension, scan, PresenceTracker, SceneAnalysis, VideoSummary,
VisionDetection, VisionEngine, backup

### agent (18)
agenda_dedup, agenda_del, agenda_toggle, agenda_update, get_agent_loop,
mcp_evaluate_answer, start_autonomy_thread, AgentCoordinator, AutoEvaluator,
DevilResult, EvaluationResult, GaiaAgentLoop, JudgeResult, Observation, Plan,
Action, TokenBudget

### reseau (17)
bluetooth_devices, bt_connect, bt_disconnect, connected_devices, entry_event,
exit_event, identify_device, intrusion_event, intrusions, load_nodes, mark_known,
notify, wifi_connect, wifi_disconnect, wifi_networks, wifi_status, Mesh

### system (10)
diagnose, eventbus_history, mcp_get_config, nodes_healthcheck, nodes_list,
toggle, vault_query, ContextWindowManager, EnergyAutonomyManager, ProfileConfig

### code (10)
exchange_code, gen_code, poll, scaffold_module, standardize_file,
standardize_project, start, GaiaStandardizer, StandardizationResult, Violation

### documents (7)
pdf_extract_text, pdf_info, pdf_merge, pdf_ocr, pdf_secure, pdf_split, pdf_to_images

### creatif (6)
append, dream_all, dream_cycle, dream_last, AgentState, NarrativeEngine

### audio (6)
apply_feedback, ask_agent, build_greeting, list_audio_devices, speak,
EnergyProfile

### communication (6)
confirm_send, delete_message, draft, save_credentials, test_connection, MIMEText

### recherche (6)
analyze_local, clone_or_pull, mcp_rag_search, parse_repo, repo_info, search_repos

### archive (3)
verify_backup, BackupManager, SupervisorState

### 3d (2)
generate, CircadianConfig

### audit (1)
gaialyzer

### router (1)
router_dispatch

## 4. Pipelines recommandés (combinaisons d'outils)

Ces pipelines sont déclenchables via le **function-calling par dispatch prompt**
(`core/function_calling.py`) : Gaia émet `<<TOOL:{"name":...,"args":...}>>`,
le backend exécute via le ToolRegistry.

1. **Présence + Notif** (M7) : `scan` → `mcp_face_recognize` → `notify`
2. **Agenda → Rappel vocal** : `agenda_due_now` → `speak` → `confirm_send`
3. **Recherche → Document** : `mcp_rag_search` → `pdf_extract_text` → `pdf_merge`
4. **Code → Audit** : `gen_code` → `standardize_file` → `gaialyzer`
5. **Réseau → Supervision** : `wifi_status` → `intrusions` → `notify` → `diagnose`
6. **3D → Rendu** : `generate` (3d) → `illustrate` (vision)
7. **Sauvegarde → Vérif** : `verify_backup` → `vault_query`
8. **Rêve → Synthèse** : `dream_cycle` → `append` (creatif)

## 5. Vérification ad-hoc (pre-merge)

Script `hermes-verify-*` (supprimé après run) a validé :
- `supervisor.py` importe OK ; `/api/devices`, `/api/camera/status` présents ;
  doublon `/video_feed` retiré ; `/api/faces` géré par le router.
- `core/function_calling.py` : parse 2 appels, exécution réelle via registry OK.
- `core/routers/faces.py` : `_get_face_engine()` ne plante plus (`supervisor=None`).
- Parser MJPEG : 2 frames extraites depuis buffer avec bytes résiduels avant SOI.

## 6. TODO restant (post-merge)

- [ ] P3 MàJ README / CHANGELOG (faire)
- [ ] P3 VM Nobara 44 : maj + déps Python + `os.py` (tâche #13 todolist)
- [ ] Nemotron Ultra local : relecture/optimisation code source (reporté fin)
- [ ] Tester EXE Bureau (double-clic) côté user
