# Familles d'outils Gaia — ToolRegistry

Regroupement réel généré par scan du code (`kernel/tool.py` → `get_tool_registry()`).
Le registre introspecte **294 symboles** dont ~156 de bruit (classes stdlib
importées : `Path`, `Any`, `Dict`, `List`, `Optional`, `dataclass`, `field`,
`asdict`, `Union`, `Tuple`, `Type`, `TypeVar`, `Enum`, `Character`, `Location`,
`WorldEvent`, `WorldState`, `Mesh`, `Callable`, `as_completed`, `GaiaMCPClient`
dupliqué…).

**Outils actionnables réels ≈ 138**, regroupés ici en **12 familles métier**
(fusion des micro-catégories `sense`/`deploy`/`world`/`fleet`/`llm`/`presence`
dans leurs familles logiques). Source de vérité : `REGISTRE.md` + scan live.

---

## 1. Vision & Présence (≈33)
Détection caméra, reconnaissance faciale, présence CSI/RuView, rendu image.
`camera_status`, `list_cameras`, `scan`, `face_recognize`, `mcp_face_recognize`,
`consolidate_from_frame`, `list_archive`, `PresenceTracker`, `presence_real`,
`presence_sim`*, `ruview_presence`*, `ruview_claim_check`*, `claim_check`,
`node_monitor`*, `onboard`*, `recommended_threshold`, `is_recommended_applied`,
`SceneAnalysis`, `VideoSummary`, `VisionDetection`, `VisionEngine`, `backup`,
`flash_firmware`, `inject_extension`, `run_extension`, `illustrate`,
`generate`(vision), `list_images`, `set_custom_output_dir`,
`register_default_contracts`, `snapshot`(archive).
> *`ruview_*`/`presence_sim`/`onboard`/`node_monitor` = famille **Sense** (présence WiFi/CSI).

## 2. Réseau & Cluster (≈24)
Wi-Fi, Bluetooth, maillage, intrusions, nœuds RJ45.
`wifi_connect`, `wifi_disconnect`, `wifi_networks`, `wifi_scan`, `wifi_status`,
`bt_connect`, `bt_disconnect`, `bt_pair`, `bt_scan`, `bt_status`, `bt_sync`,
`bluetooth_devices`, `bluetooth_backend`, `connected_devices`, `identify_device`,
`mark_known`, `intrusions`, `intrusion_event`, `entry_event`, `exit_event`,
`Mesh`, `load_nodes`, `notify`, `recover_bt_action`, `recover_wifi_connect`.

## 3. Agent & Autonomie (≈22)
Boucle agentique, évaluation, agenda, Autopilot, Orca/fleet.
`get_agent_loop`, `start_autonomy_thread`, `stop_autonomy_thread`, `GaiaAgentLoop`,
`AgentCoordinator`, `AutoEvaluator`, `mcp_evaluate_answer`, `evaluate_answer`,
`JudgeResult`, `DevilResult`, `EvaluationResult`, `Observation`, `Plan`, `Action`,
`TokenBudget`, `agenda_add`, `agenda_dedup`, `agenda_del`, `agenda_due_now`,
`agenda_list`, `agenda_toggle`, `agenda_update`, `spawn_fleet`*, `orca_spawn`*,
`fleet_status`*.
> *`spawn_fleet`/`orca_spawn`/`fleet_status` = famille **Fleet** (Orca).

## 4. Code & Review (≈31)
Génération, standardisation, audit, Code Review Graph.
`gen_code`, `exchange_code`, `start`, `poll`, `chat_on`, `scaffold_module`,
`standardize_file`, `standardize_project`, `GaiaStandardizer`,
`StandardizationResult`, `Violation`, `review_code`, `review_file`,
`apply_fixed_code`, `scan_py`, `get_review_context`, `get_minimal_context`,
`crg_build`, `crg_impact`, `build_or_update`, `get_impact_radius`, `gaialyzer`,
`tool`, `router_dispatch`.

## 5. Documents & PDF (≈7)
`pdf_extract_text`, `pdf_info`, `pdf_merge`, `pdf_ocr`, `pdf_secure`,
`pdf_split`, `pdf_to_images`.

## 6. Audio & Voix (≈5)
`speak`, `ask_agent`, `build_greeting`, `apply_feedback`, `EnergyProfile`,
`list_audio_devices`.

## 7. Créatif & Rêves (≈7)
`dream_all`, `dream_cycle`, `dream_last`, `append`, `NarrativeEngine`,
`AgentState`, `choice_generate`.

## 8. Communication & Courriel (≈7)
`draft`, `confirm_send`, `delete_message`, `save_credentials`, `test_connection`,
`MIMEText`, `create_contract`(PromptContract).

## 9. Recherche & GitHub (≈20)
`search_repos`, `api_search_repos`, `clone_or_pull`, `parse_repo`, `repo_info`,
`analyze_local`, `oauth_start`, `oauth_poll`, `oauth_token`, `oauth_revoke`,
`GitHubAPI`, `GitHubOAuth`, `GitHubSync`, `mcp_rag_search`, `rag_search`,
`crawl_and_index`, `crawl_sync`, `GaiaRAG`, `extract`, `parse_json`.

## 10. 3D & STL (≈3)
`generate`(3d/CadQuery), `CircadianConfig`, `generate`(vision, doublon nom).

## 11. Déploy & World Monitor (≈6)
`openship_status`, `openship_list`, `openship_deploy`, `worldmonitor_brief`,
`brief`, `cache_status`, `list_categories`.

## 12. Système & Infra (≈28)
Config, vault, diagnostic, énergie, Ollama, kernel.
`status`, `toggle`, `diagnose`, `get_config`, `mcp_get_config`,
`update_proxy_config`, `apply_to_env`, `gaia_vault_shortcuts`, `vault_query`,
`ContextWindowManager`, `EnergyAutonomyManager`, `ProfileConfig`,
`ollama_chat`, `nodes_list`, `nodes_healthcheck`, `eventbus_history`,
`integrations_status`, `autopilot_status`, `autopilot_enqueue`,
`health`, `list_routes`, `route`, `list_devices`, `ping`, `select_backend`,
`proxy_for`, `urlparse`, `info`, `judge_prompt`.

---

## Skills & Learning (transverses)
`skills_list`, `skills_get`, `skills_match`, `skills_status` (Skills)
`find_course`, `get_volume`, `list_course_domains` (Learning)

## Legacy / doublons à nettoyer (v1.1)
- `presence_sim` vs `presence_real` — garder `presence()` (dispatch real→sim)
- `ruview_presence` doublon de `presence_real`
- `openship_list`/`openship_status` apparaissent 2× (catégories `deploy`+`project`)
- `agenda_add`/`agenda_due_now`/`agenda_list` dupliqués dans `agent`+`general`
- `GaiaMCPClient` enregistré 2× (agent + general)

> **Total utiles ≈ 138** (294 symboles - ~156 bruit stdlib).
> Les micro-catégories du registre (`sense`, `deploy`, `world`, `fleet`, `llm`,
> `presence`, `project`) sont des alias de dispatch ; regroupées ici par famille.
