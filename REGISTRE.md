# REGISTRE Gaia-Supervisor

Inventaire des outils (ToolRegistry) — généré automatiquement.
Source : `kernel/tool.py` · `2026-08-15T02:31:42.277379+00:00` · **509** outils.

## Catégories

| Catégorie | Nombre |
|---|---:|
| general | 175 |
| vision | 56 |
| agent | 36 |
| reseau | 36 |
| communication | 33 |
| code | 28 |
| system | 28 |
| 3d | 20 |
| archive | 17 |
| audio | 13 |
| unreal | 13 |
| creatif | 10 |
| recherche | 9 |
| documents | 8 |
| presence | 5 |
| skills | 5 |
| project | 4 |
| deploy | 3 |
| learning | 3 |
| sense | 2 |
| audit | 1 |
| fleet | 1 |
| llm | 1 |
| router | 1 |
| world | 1 |

## Outils par catégorie

### 3d (20)

CircadianConfig, Mesh, bridge_rj45, build_unified, capture_frame, detect_objects, generate, generate_3d_points, generate_from_image, generate_toilet_humanhead_stl, generate_tutorials, get_network_status, hf_mesh_3d, load_nodes, render_preview, render_scene, send_ws_local, sync_presence, to_prompt, trimesh_info

### agent (36)

Action, AgentCoordinator, AgentParams, AutoEvaluator, DevilResult, EvaluationResult, GaiaAgentLoop, GaiaMCPClient, JudgeResult, Observation, Plan, SelfTuner, TokenBudget, actions_to_messages, agenda_add, agenda_dedup, agenda_del, agenda_due_now, agenda_list, agenda_toggle, agenda_update, agents_md_url, call_space_stub, compress_for_context, eval_model_direct, evaluate, evaluate_answer, evaluate_perplexity, export_cycle_result, fetch_agents_md, get_agent_loop, log_presence, mcp_evaluate_answer, spawn_fleet, start_autonomy_thread, stop_autonomy_thread

### archive (17)

BackupManager, SupervisorState, create_backup, create_snapshot, decrypt_bytes, decrypt_file, derive_key, encrypt_bytes, encrypt_dir, encrypt_file, list_backups, list_snapshots, restore_backup, snapshot, status, verify_backup, verify_snapshot

### audio (13)

EnergyProfile, apply_feedback, ask_agent, build_greeting, converse, hf_transcribe, hf_tts, list_audio_devices, speak, speak_greeting, synthesize, transcribe, tts_say

### audit (1)

gaialyzer

### code (28)

GaiaStandardizer, MultiLLMOrchestrator, StandardizationResult, Violation, apply_fixed_code, build_or_update, chat_on, code_review_graph_bridge__status, crg_build, crg_impact, gen_code, generate_qr_png, get_impact_radius, get_minimal_context, get_review_context, handle, hermes_review_unreal, hermes_review_unreal_mcp, loop_engineering_v2, ollama_chat_safe, request_device_code, review_code, review_file, scaffold_module, scan_py, specialized_agent, standardize_file, standardize_project

### communication (33)

GitHubAPI, GitHubOAuth, GitHubSync, anonymize_text, build_send_payload, confirm_send, draft, encrypt, extract_draft_id, forward_message, get_message, list_attachments, list_folders, list_graph_drafts, list_messages, mark_read, memory_layers, oauth_graph__delete_message, oauth_graph__get_message, oauth_poll, oauth_revoke, oauth_start, oauth_token, poll_token, profile, reply_message, save_credentials, send_draft, send_mail, sim_user_journey, sync_graph_drafts_to_local, test_connection, unread_count

### creatif (10)

AgentState, NarrativeEngine, append, dream_all, dream_cycle, dream_last, export_agent_state, generate_dream, history, people

### deploy (3)

openship_deploy__openship_deploy, openship_deploy__openship_list, openship_deploy__openship_status

### documents (8)

ingest_markitdown, pdf_extract_text, pdf_info, pdf_merge, pdf_ocr, pdf_secure, pdf_split, pdf_to_images

### fleet (1)

orca_spawn

### general (175)

Character, CreationsBus, Episode, EpisodicMemory, GaiaRAG, Location, ProfileManager, PromptContract, PromptContractManager, SplashHandle, TaskCanvasState, TaskNode, TelemetryCollector, TelemetryEvent, TuningRecord, WorldEvent, WorldState, answer, api_gateway, apply_to_env, asdict_dotted, available, available_models, behavioral_companion, bilan, bootstrap_fewshot, brief, build_native_app, build_pwa, build_version, cache_status, calendar_events, chat, check_ollama, choice_generate, claim_check, complete, contacts, crawl_and_index, crawl_sync, create_contract, dashboard_html, delete, describe_space, export_cycle_to_file, extract, feedback_lora, flash_firmware, fleet_status, force_unpair, gaia_offload__status, gaia_os_stack, generate_docs, generate_release_doc, generate_report, generate_response, get_blocked_features, get_families, get_families_summary, get_lm, get_mcp_client, get_memory, get_registry, get_security_status, get_signature, get_telemetry_endpoints, get_tuner, get_ui_settings, health, hermes_unreal_workflow, hf_trace_donate, home_model__generate, index_docs, index_sources, info, ingest_capture, is_gaia_path, judge_prompt, kiosk_mode, launch_app, list_all, list_categories, list_devices, list_dshow_names, list_recommended, list_routes, list_usb, load, load_ref, load_session_state, mcp_client__GaiaMCPClient, mcp_generate_response, mcp_sse_url, message_line, month_grid, node_monitor, offload_result, onboard, openship_deploy__status, orca_orchestrator__status, orchestrator_status, overview, pair_device, pair_usb, patch_litellm, pentest, product_suite__release_v3, proxy_for, proxy_manager__status, pull_events, push_event, query_episodes, rag_docs__query, read, record_action, record_episode, recovery_offline, release_notes, release_v3, release_v300__get_families_summary, release_v300__get_registry, reset_memory, reset_tuner, resolve_gaia_file, restore_session, rgpd_export, roadmap, route, route_nl, route_query, run_autonomy, run_isolated, run_security_suite, ruview_bridge__status, sandbox__status, sandbox_verify, save_session_state, select_backend, self_tuning__setup, session_header, setup, stack_for_app, start, start_boot_splash, structured_generate, suggest, suggest_slot, supported_extensions, sync_account, sync_all, sync_documents, sync_metadata, to_markdown, to_mermaid, train, tune, unreal_build, unreal_editor_command, unreal_generate_cpp, unreal_generate_cpp_mcp, unreal_import_asset, unreal_list_assets, unreal_list_source, unreal_read_source, unreal_remote_call, unreal_remote_status, unreal_spawn_actor, unreal_status, unreal_status_mcp, unreal_write_source, upsert, upsert_from_google, vault_rotate, worldmonitor_feed__status, write_trace_jsonl

### learning (3)

find_course, get_volume, list_course_domains

### llm (1)

omniroute

### presence (5)

get_status, on_absence, on_presence, presence, presence_real

### project (4)

openship_list, openship_status, predictive_planner, unreal_project_info

### recherche (9)

api_search_repos, clone_or_pull, mcp_rag_search, parse_repo, rag_search, repo_info, search, search_messages, search_repos

### reseau (36)

bluetooth_backend, bluetooth_devices, bt_connect, bt_disconnect, bt_pair, bt_scan, bt_status, bt_sync, connected_devices, enable_disable_adapter, entry_event, exit_event, flush_dns, identify_device, intrusion_event, intrusions, is_mounted, is_safe_smb_path, mail_unread_event, mark_known, mount_share, mount_smb, mount_smb__status, notifications__notify, notify, recover_bt_action, recover_wifi_connect, reset_tcpip, scan_ble, scan_smb_shares, unmount_share, wifi_connect, wifi_disconnect, wifi_networks, wifi_scan, wifi_status

### router (1)

router_dispatch

### sense (2)

ruview_claim_check, ruview_presence

### skills (5)

skills_get, skills_list, skills_match, skills_registry_status, skills_status

### system (28)

ContextWindowManager, EnergyAutonomyManager, ProfileConfig, audit_export, autopilot_enqueue, autopilot_status, delete_message, diagnose, eventbus_history, gaia_apps_manifest_status, gaia_reorg_audit, gaia_vault_shortcuts, get_accounts, get_config, integrations_status, is_configured, list_profiles, load_filters, mcp_get_config, nodes_healthcheck, nodes_list, openship_deploy, send_ntfy, set_dns, sync, toggle, update_proxy_config, vault_query

### unreal (13)

unreal_bridge__hermes_review_unreal, unreal_bridge__hermes_unreal_workflow, unreal_bridge__unreal_generate_cpp, unreal_bridge__unreal_import_asset, unreal_bridge__unreal_list_assets, unreal_bridge__unreal_list_source, unreal_bridge__unreal_project_info, unreal_bridge__unreal_read_source, unreal_bridge__unreal_remote_call, unreal_bridge__unreal_remote_status, unreal_bridge__unreal_spawn_actor, unreal_bridge__unreal_status, unreal_bridge__unreal_write_source

### vision (56)

FrigateDaemon, PresenceTracker, SceneAnalysis, VideoSummary, VisionDetection, VisionEngine, analyze_local, apply_perf, apply_preset, apply_slicing, backup, compile_pipe, consolidate_from_frame, detect, detect_changes, diagnose_wifi, enrich_prompt, face_recognize, force_reconnect, frigate_bridge__list_cameras, get_events, hf_image_edit, hf_image_edit_fast, hf_image_gen, hf_image_upscale, hf_ocr, hf_scene_describe, illustrate, image_gen__generate, image_perf__status, index_photos, is_recommended_applied, latest_snapshot, learning_resources__tool, list_archive, list_cameras, list_images, markitdown_ingest__tool, mcp_face_recognize, pdf_tools__tool, presence_sim, preview_payload, probe_backend, publish_detections, quality, query, recommended_threshold, register_default_contracts, rgpd_erase, scan, scan_loop, set_custom_output_dir, tool, variante_seed, verify, vision_analyze_image

### world (1)

worldmonitor_brief

## Notes

- `docs_query` : recherche RAG documents (`modules/rag_docs.py`).
- `query` (image_rag) : recherche images — nom distinct pour éviter collision.
- Régénérer : `python tools/export_registry.py`.
