# OUTILS-ET-PIPES — Gaia-Supervisor

Inventaire complet depuis `main` · **422** outils · hash `cdc441dbf995cae8`

Pour chaque outil : emplacement fichier, fonction, **pipe d'enregistrement** (scan ToolRegistry),
pipeline LLM le cas échéant, et **apps UI** qui l'appellent via `call_tool()`.

Régénérer : `python scripts/generate_outils_pipes.py`

## Pipes d'enregistrement (ToolRegistry)

| Pipe | Rôle |
|---|---|
| `scan_modules` | Auto-scan `modules/*.py` — fonctions publiques `@tool` ou exportées |
| `scan_kernel` | Stubs / outils noyau `kernel/*.py` |
| `scan_skills` | Agent skills (`modules/skills.py`) |
| `scan_gaia_manifest` | Manifest apps Gaia |
| `scan_integrations` | Alias stables Autopilot / bridges (Unreal, RuView, Openship…) |

## Pipelines LLM (modules `*_pipeline.py`)

| Module | Pipeline |
|---|---|
| `modules/dspy_pipeline.py` | DSPy (prompts structurés agent) |
| `modules/dspy_pipelines.py` | DSPy (variante pipelines) |
| `modules/instructor_pipeline.py` | Instructor (sorties typées Pydantic) |
| `modules/litellm_pipeline.py` | LiteLLM (routage multi-modèles) |
| `modules/litellm_router.py` | LiteLLM router (squelette v2) |
| `modules/outlines_pipeline.py` | Outlines (génération contrainte) |
| `modules/qdrant_index.py` | Qdrant RAG vectoriel |

## Index par catégorie

### 3d (18)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `bridge_rj45` | `modules/wifi_force_recovery.py` | `bridge_rj45` | `scan_modules` | — | — |
| `build_unified` | `modules/product_finalize.py` | `build_unified` | `scan_modules` | — | — |
| `capture_frame` | `modules/vision_3d.py` | `capture_frame` | `scan_modules` | — | — |
| `detect_objects` | `modules/vision_3d.py` | `detect_objects` | `scan_modules` | — | — |
| `generate` | `modules/gaia_3d.py` | `generate` | `scan_modules` | — | — |
| `generate_3d_points` | `modules/vision_3d.py` | `generate_3d_points` | `scan_modules` | — | — |
| `generate_from_image` | `modules/gaia_3d.py` | `generate_from_image` | `scan_modules` | — | — |
| `generate_toilet_humanhead_stl` | `modules/gaia_3d.py` | `generate_toilet_humanhead_stl` | `scan_modules` | — | — |
| `generate_tutorials` | `modules/product_finalize.py` | `generate_tutorials` | `scan_modules` | — | — |
| `get_network_status` | `modules/settings_hub.py` | `get_network_status` | `scan_modules` | — | — |
| `hf_mesh_3d` | `modules/hf_spaces_tools.py` | `hf_mesh_3d` | `scan_modules` | — | — |
| `load_nodes` | `modules/gaia_mesh.py` | `load_nodes` | `scan_modules` | — | — |
| `render_preview` | `modules/gaia_3d.py` | `render_preview` | `scan_modules` | — | — |
| `render_scene` | `modules/vision_3d.py` | `render_scene` | `scan_modules` | — | — |
| `send_ws_local` | `modules/notifications.py` | `send_ws_local` | `scan_modules` | — | — |
| `sync_presence` | `modules/mobile_sync.py` | `sync_presence` | `scan_modules` | — | — |
| `to_prompt` | `modules/image_quality.py` | `to_prompt` | `scan_modules` | — | — |
| `trimesh_info` | `modules/gaia_3d.py` | `trimesh_info` | `scan_modules` | — | — |

### agent (15)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `actions_to_messages` | `modules/gaia_trace_export.py` | `actions_to_messages` | `scan_modules` | — | — |
| `agents_md_url` | `modules/hf_spaces_bridge.py` | `agents_md_url` | `scan_modules` | — | — |
| `call_space_stub` | `modules/hf_spaces_bridge.py` | `call_space_stub` | `scan_modules` | — | — |
| `compress_for_context` | `modules/task_canvas.py` | `compress_for_context` | `scan_modules` | — | — |
| `eval_model_direct` | `modules/gaia_sim.py` | `eval_model_direct` | `scan_modules` | — | — |
| `evaluate` | `modules/alerts.py` | `evaluate` | `scan_modules` | — | — |
| `evaluate_answer` | `modules/mcp_server.py` | `evaluate_answer` | `scan_modules` | — | — |
| `evaluate_perplexity` | `modules/lora_finetune.py` | `evaluate_perplexity` | `scan_modules` | — | — |
| `export_cycle_result` | `modules/gaia_trace_export.py` | `export_cycle_result` | `scan_modules` | — | — |
| `fetch_agents_md` | `modules/hf_spaces_bridge.py` | `fetch_agents_md` | `scan_modules` | — | — |
| `get_agent_loop` | `modules/agent_loop.py` | `get_agent_loop` | `scan_modules` | — | — |
| `mcp_evaluate_answer` | `modules/mcp_client.py` | `mcp_evaluate_answer` | `scan_modules` | — | — |
| `spawn_fleet` | `modules/orca_orchestrator.py` | `spawn_fleet` | `scan_modules` | — | fleet |
| `start_autonomy_thread` | `modules/agent_loop.py` | `start_autonomy_thread` | `scan_modules` | — | — |
| `stop_autonomy_thread` | `modules/agent_loop.py` | `stop_autonomy_thread` | `scan_modules` | — | — |

### archive (12)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `create_backup` | `modules/backup_mobile.py` | `create_backup` | `scan_modules` | — | — |
| `create_snapshot` | `modules/personal_tracker.py` | `create_snapshot` | `scan_modules` | — | — |
| `decrypt_bytes` | `modules/backup_encryption.py` | `decrypt_bytes` | `scan_modules` | — | — |
| `decrypt_file` | `modules/backup_encryption.py` | `decrypt_file` | `scan_modules` | — | — |
| `derive_key` | `modules/backup_encryption.py` | `derive_key` | `scan_modules` | — | — |
| `encrypt_bytes` | `modules/backup_encryption.py` | `encrypt_bytes` | `scan_modules` | — | — |
| `encrypt_dir` | `modules/backup_encryption.py` | `encrypt_dir` | `scan_modules` | — | — |
| `encrypt_file` | `modules/backup_encryption.py` | `encrypt_file` | `scan_modules` | — | — |
| `list_backups` | `modules/backup_mobile.py` | `list_backups` | `scan_modules` | — | — |
| `restore_backup` | `modules/backup_mobile.py` | `restore_backup` | `scan_modules` | — | — |
| `status` | `modules/backup_encryption.py` | `status` | `scan_modules` | — | — |
| `verify_backup` | `modules/backup_integrity.py` | `verify_backup` | `scan_modules` | — | — |

### audio (7)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `apply_feedback` | `modules/voice_engine.py` | `apply_feedback` | `scan_modules` | — | — |
| `converse` | `modules/voice_assistant.py` | `converse` | `scan_modules` | — | — |
| `hf_transcribe` | `modules/hf_spaces_tools.py` | `hf_transcribe` | `scan_modules` | — | voice |
| `hf_tts` | `modules/hf_spaces_tools.py` | `hf_tts` | `scan_modules` | — | — |
| `speak` | `modules/voice_engine.py` | `speak` | `scan_modules` | — | voice |
| `synthesize` | `modules/voice_assistant.py` | `synthesize` | `scan_modules` | — | — |
| `transcribe` | `modules/voice_assistant.py` | `transcribe` | `scan_modules` | — | — |

### audit (1)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `gaialyzer` | `kernel/audit.py` | `gaialyzer` | `scan_kernel` | — | — |

### code (24)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `apply_fixed_code` | `modules/code_reviewer.py` | `apply_fixed_code` | `scan_modules` | — | — |
| `build_or_update` | `modules/code_review_graph_bridge.py` | `build_or_update` | `scan_modules` | — | codegraph |
| `chat_on` | `modules/litellm_pipeline.py` | `chat_on` | `scan_modules` | LiteLLM (routage multi-modèles) | — |
| `code_review_graph_bridge__status` | `modules/code_review_graph_bridge.py` | `status` | `scan_modules` | — | — |
| `crg_build` | `modules/code_review_graph_bridge.py` | `modules.code_review_graph_bridge::build_or_update()` | `scan_integrations` | — | — |
| `crg_impact` | `modules/code_review_graph_bridge.py` | `modules.code_review_graph_bridge::get_impact_radius()` | `scan_integrations` | — | — |
| `gen_code` | `modules/gaia_coder.py` | `gen_code` | `scan_modules` | — | — |
| `generate_qr_png` | `modules/oauth_qr.py` | `generate_qr_png` | `scan_modules` | — | — |
| `get_impact_radius` | `modules/code_review_graph_bridge.py` | `get_impact_radius` | `scan_modules` | — | codegraph |
| `get_minimal_context` | `modules/code_review_graph_bridge.py` | `get_minimal_context` | `scan_modules` | — | codegraph |
| `get_review_context` | `modules/code_review_graph_bridge.py` | `get_review_context` | `scan_modules` | — | codegraph |
| `handle` | `modules/public_api_v2.py` | `handle` | `scan_modules` | — | — |
| `hermes_review_unreal` | `modules/unreal_bridge.py` | `modules.unreal_bridge::hermes_review_unreal()` | `scan_integrations` | — | studio3d |
| `hermes_review_unreal_mcp` | `modules/mcp_server.py` | `hermes_review_unreal_mcp` | `scan_modules` | — | — |
| `loop_engineering_v2` | `modules/autonomy_suite.py` | `loop_engineering_v2` | `scan_modules` | — | — |
| `ollama_chat_safe` | `modules/orca_orchestrator.py` | `ollama_chat_safe` | `scan_modules` | — | — |
| `request_device_code` | `modules/oauth_qr.py` | `request_device_code` | `scan_modules` | — | — |
| `review_code` | `modules/code_reviewer.py` | `review_code` | `scan_modules` | — | — |
| `review_file` | `modules/code_reviewer.py` | `review_file` | `scan_modules` | — | — |
| `scaffold_module` | `kernel/scaffolder.py` | `scaffold_module` | `scan_kernel` | — | — |
| `scan_py` | `modules/code_review_supervisor.py` | `scan_py` | `scan_modules` | — | — |
| `specialized_agent` | `modules/autonomy_suite.py` | `specialized_agent` | `scan_modules` | — | — |
| `standardize_file` | `modules/gaia_standardizer.py` | `standardize_file` | `scan_modules` | — | — |
| `standardize_project` | `modules/gaia_standardizer.py` | `standardize_project` | `scan_modules` | — | — |

### communication (30)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `anonymize_text` | `modules/gaia_trace_export.py` | `anonymize_text` | `scan_modules` | — | — |
| `build_send_payload` | `modules/oauth_graph.py` | `build_send_payload` | `scan_modules` | — | — |
| `confirm_send` | `modules/email_client.py` | `confirm_send` | `scan_modules` | — | — |
| `draft` | `modules/email_client.py` | `draft` | `scan_modules` | — | mail |
| `encrypt` | `modules/email_client.py` | `encrypt` | `scan_modules` | — | — |
| `extract_draft_id` | `modules/email_client.py` | `extract_draft_id` | `scan_modules` | — | — |
| `forward_message` | `modules/oauth_graph.py` | `forward_message` | `scan_modules` | — | — |
| `get_message` | `modules/email_client.py` | `get_message` | `scan_modules` | — | mail |
| `list_attachments` | `modules/oauth_graph.py` | `list_attachments` | `scan_modules` | — | — |
| `list_folders` | `modules/oauth_graph.py` | `list_folders` | `scan_modules` | — | — |
| `list_graph_drafts` | `modules/oauth_graph.py` | `list_graph_drafts` | `scan_modules` | — | — |
| `list_messages` | `modules/oauth_graph.py` | `list_messages` | `scan_modules` | — | mail |
| `mark_read` | `modules/oauth_graph.py` | `mark_read` | `scan_modules` | — | mail |
| `memory_layers` | `modules/task_canvas.py` | `memory_layers` | `scan_modules` | — | — |
| `oauth_graph__delete_message` | `modules/oauth_graph.py` | `delete_message` | `scan_modules` | — | — |
| `oauth_graph__get_message` | `modules/oauth_graph.py` | `get_message` | `scan_modules` | — | — |
| `oauth_poll` | `modules/github.py` | `oauth_poll` | `scan_modules` | — | — |
| `oauth_revoke` | `modules/github.py` | `oauth_revoke` | `scan_modules` | — | mail |
| `oauth_start` | `modules/github.py` | `oauth_start` | `scan_modules` | — | — |
| `oauth_token` | `modules/github.py` | `oauth_token` | `scan_modules` | — | — |
| `poll_token` | `modules/oauth_qr.py` | `poll_token` | `scan_modules` | — | — |
| `profile` | `modules/oauth_graph.py` | `profile` | `scan_modules` | — | — |
| `reply_message` | `modules/oauth_graph.py` | `reply_message` | `scan_modules` | — | — |
| `save_credentials` | `modules/email_client.py` | `save_credentials` | `scan_modules` | — | mail |
| `send_draft` | `modules/oauth_graph.py` | `send_draft` | `scan_modules` | — | — |
| `send_mail` | `modules/oauth_graph.py` | `send_mail` | `scan_modules` | — | — |
| `sim_user_journey` | `modules/gaia_sim.py` | `sim_user_journey` | `scan_modules` | — | — |
| `sync_graph_drafts_to_local` | `modules/oauth_graph.py` | `sync_graph_drafts_to_local` | `scan_modules` | — | — |
| `test_connection` | `modules/email_client.py` | `test_connection` | `scan_modules` | — | mail |
| `unread_count` | `modules/oauth_graph.py` | `unread_count` | `scan_modules` | — | — |

### creatif (4)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `dream_all` | `modules/gaia_dreams.py` | `dream_all` | `scan_modules` | — | dreams |
| `dream_cycle` | `modules/gaia_dreams.py` | `dream_cycle` | `scan_modules` | — | dreams |
| `dream_last` | `modules/gaia_dreams.py` | `dream_last` | `scan_modules` | — | dreams |
| `export_agent_state` | `modules/gaia_trace_export.py` | `export_agent_state` | `scan_modules` | — | — |

### deploy (3)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `openship_deploy__openship_deploy` | `modules/openship_deploy.py` | `modules.openship_deploy (alias)` | `scan_integrations` | — | — |
| `openship_deploy__openship_list` | `modules/openship_deploy.py` | `modules.openship_deploy (alias)` | `scan_integrations` | — | — |
| `openship_deploy__openship_status` | `modules/openship_deploy.py` | `modules.openship_deploy (alias)` | `scan_integrations` | — | — |

### documents (8)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `ingest_markitdown` | `modules/markitdown_ingest.py` | `ingest_markitdown` | `scan_modules` | — | — |
| `pdf_extract_text` | `modules/pdf_tools.py` | `pdf_extract_text` | `scan_modules` | — | — |
| `pdf_info` | `modules/pdf_tools.py` | `pdf_info` | `scan_modules` | — | — |
| `pdf_merge` | `modules/pdf_tools.py` | `pdf_merge` | `scan_modules` | — | — |
| `pdf_ocr` | `modules/pdf_tools.py` | `pdf_ocr` | `scan_modules` | — | — |
| `pdf_secure` | `modules/pdf_tools.py` | `pdf_secure` | `scan_modules` | — | — |
| `pdf_split` | `modules/pdf_tools.py` | `pdf_split` | `scan_modules` | — | — |
| `pdf_to_images` | `modules/pdf_tools.py` | `pdf_to_images` | `scan_modules` | — | — |

### fleet (1)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `orca_spawn` | `modules/orca_orchestrator.py` | `modules.orca_orchestrator::spawn_fleet()` | `scan_integrations` | — | — |

### general (154)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `answer` | `modules/home_model.py` | `answer` | `scan_modules` | — | — |
| `api_gateway` | `modules/product_suite.py` | `api_gateway` | `scan_modules` | — | — |
| `apply_to_env` | `modules/proxy_manager.py` | `apply_to_env` | `scan_modules` | — | — |
| `asdict_dotted` | `modules/self_tuning.py` | `asdict_dotted` | `scan_modules` | — | — |
| `available` | `modules/markitdown_ingest.py` | `available` | `scan_modules` | — | — |
| `available_models` | `modules/multi_llm_orchestrator.py` | `available_models` | `scan_modules` | — | — |
| `behavioral_companion` | `modules/autonomy_suite.py` | `behavioral_companion` | `scan_modules` | — | — |
| `bilan` | `modules/release_v300.py` | `bilan` | `scan_modules` | — | — |
| `bootstrap_fewshot` | `modules/dspy_pipeline.py` | `bootstrap_fewshot` | `scan_modules` | DSPy (prompts structurés agent) | — |
| `brief` | `modules/worldmonitor_feed.py` | `brief` | `scan_modules` | — | — |
| `build_native_app` | `modules/product_finalize.py` | `build_native_app` | `scan_modules` | — | — |
| `build_pwa` | `modules/product_suite.py` | `build_pwa` | `scan_modules` | — | — |
| `build_version` | `modules/product_suite.py` | `build_version` | `scan_modules` | — | — |
| `cache_status` | `modules/worldmonitor_feed.py` | `cache_status` | `scan_modules` | — | — |
| `calendar_events` | `modules/sync_agenda.py` | `calendar_events` | `scan_modules` | — | — |
| `chat` | `modules/litellm_pipeline.py` | `chat` | `scan_modules` | LiteLLM (routage multi-modèles) | — |
| `check_ollama` | `modules/personal_tracker.py` | `check_ollama` | `scan_modules` | — | — |
| `choice_generate` | `modules/outlines_pipeline.py` | `choice_generate` | `scan_modules` | Outlines (génération contrainte) | — |
| `claim_check` | `modules/ruview_bridge.py` | `claim_check` | `scan_modules` | — | — |
| `complete` | `modules/litellm_pipeline.py` | `complete` | `scan_modules` | LiteLLM (routage multi-modèles) | — |
| `contacts` | `modules/sync_agenda.py` | `contacts` | `scan_modules` | — | — |
| `crawl_and_index` | `modules/crawl4ai_store.py` | `crawl_and_index` | `scan_modules` | — | — |
| `crawl_sync` | `modules/crawl4ai_store.py` | `crawl_sync` | `scan_modules` | — | — |
| `create_contract` | `modules/prompt_contract.py` | `create_contract` | `scan_modules` | — | — |
| `dashboard_html` | `modules/web_monitor.py` | `dashboard_html` | `scan_modules` | — | — |
| `delete` | `modules/files.py` | `delete` | `scan_modules` | — | — |
| `describe_space` | `modules/hf_spaces_bridge.py` | `describe_space` | `scan_modules` | — | — |
| `docs_query` | `modules/rag_docs.py` | `docs_query` | `scan_modules` | — | files, knowledge |
| `export_cycle_to_file` | `modules/gaia_trace_export.py` | `export_cycle_to_file` | `scan_modules` | — | — |
| `extract` | `modules/instructor_pipeline.py` | `extract` | `scan_modules` | Instructor (sorties typées Pydantic) | — |
| `feedback_lora` | `modules/autonomy_suite.py` | `feedback_lora` | `scan_modules` | — | — |
| `flash_firmware` | `modules/usb_programmer.py` | `flash_firmware` | `scan_modules` | — | connection_hub |
| `fleet_status` | `modules/orca_orchestrator.py` | `fleet_status` | `scan_modules` | — | fleet |
| `force_unpair` | `modules/ble_scan.py` | `force_unpair` | `scan_modules` | — | — |
| `gaia_offload__status` | `modules/gaia_offload.py` | `status` | `scan_modules` | — | — |
| `gaia_os_stack` | `modules/hf_spaces_tools.py` | `gaia_os_stack` | `scan_modules` | — | health |
| `generate_docs` | `modules/product_suite.py` | `generate_docs` | `scan_modules` | — | — |
| `generate_release_doc` | `modules/release_v300.py` | `generate_release_doc` | `scan_modules` | — | — |
| `generate_report` | `modules/family_report.py` | `generate_report` | `scan_modules` | — | — |
| `generate_response` | `modules/mcp_server.py` | `generate_response` | `scan_modules` | — | — |
| `get_blocked_features` | `modules/dashboard_families.py` | `get_blocked_features` | `scan_modules` | — | — |
| `get_families` | `modules/dashboard_families.py` | `get_families` | `scan_modules` | — | — |
| `get_families_summary` | `modules/registry_v300.py` | `get_families_summary` | `scan_modules` | — | — |
| `get_lm` | `modules/dspy_pipeline.py` | `get_lm` | `scan_modules` | DSPy (prompts structurés agent) | — |
| `get_mcp_client` | `modules/mcp_client.py` | `get_mcp_client` | `scan_modules` | — | — |
| `get_memory` | `modules/episodic_memory.py` | `get_memory` | `scan_modules` | — | — |
| `get_registry` | `modules/registry_v300.py` | `get_registry` | `scan_modules` | — | — |
| `get_security_status` | `modules/settings_hub.py` | `get_security_status` | `scan_modules` | — | — |
| `get_signature` | `modules/dspy_pipeline.py` | `get_signature` | `scan_modules` | DSPy (prompts structurés agent) | — |
| `get_telemetry_endpoints` | `modules/telemetry.py` | `get_telemetry_endpoints` | `scan_modules` | — | — |
| `get_tuner` | `modules/self_tuning.py` | `get_tuner` | `scan_modules` | — | — |
| `get_ui_settings` | `modules/settings_hub.py` | `get_ui_settings` | `scan_modules` | — | — |
| `health` | `modules/omniroute_local.py` | `health` | `scan_modules` | — | — |
| `hermes_unreal_workflow` | `modules/unreal_bridge.py` | `modules.unreal_bridge::hermes_unreal_workflow()` | `scan_integrations` | — | — |
| `hf_trace_donate` | `modules/hf_spaces_tools.py` | `hf_trace_donate` | `scan_modules` | — | — |
| `home_model__generate` | `modules/home_model.py` | `generate` | `scan_modules` | — | — |
| `index_docs` | `modules/rag_docs.py` | `index_docs` | `scan_modules` | — | files, knowledge |
| `index_sources` | `modules/rag_docs.py` | `index_sources` | `scan_modules` | — | — |
| `info` | `modules/mcp_server.py` | `info` | `scan_modules` | — | — |
| `ingest_capture` | `modules/rag_docs.py` | `ingest_capture` | `scan_modules` | — | — |
| `is_gaia_path` | `modules/api_security.py` | `is_gaia_path` | `scan_modules` | — | — |
| `judge_prompt` | `modules/mcp_server.py` | `judge_prompt` | `scan_modules` | — | — |
| `kiosk_mode` | `modules/product_finalize.py` | `kiosk_mode` | `scan_modules` | — | — |
| `launch_app` | `modules/dashboard_families.py` | `launch_app` | `scan_modules` | — | — |
| `list_categories` | `modules/worldmonitor_feed.py` | `list_categories` | `scan_modules` | — | — |
| `list_recommended` | `modules/hf_spaces_bridge.py` | `list_recommended` | `scan_modules` | — | — |
| `list_routes` | `modules/omniroute_local.py` | `list_routes` | `scan_modules` | — | — |
| `list_usb` | `modules/usb_programmer.py` | `list_usb` | `scan_modules` | — | — |
| `load` | `modules/home_model.py` | `load` | `scan_modules` | — | — |
| `load_ref` | `modules/task_canvas.py` | `load_ref` | `scan_modules` | — | — |
| `load_session_state` | `modules/personal_tracker.py` | `load_session_state` | `scan_modules` | — | — |
| `mcp_generate_response` | `modules/mcp_client.py` | `mcp_generate_response` | `scan_modules` | — | — |
| `mcp_sse_url` | `modules/hf_spaces_bridge.py` | `mcp_sse_url` | `scan_modules` | — | — |
| `message_line` | `modules/gaia_trace_export.py` | `message_line` | `scan_modules` | — | — |
| `month_grid` | `modules/calendar_store.py` | `month_grid` | `scan_modules` | — | — |
| `node_monitor` | `modules/ruview_bridge.py` | `node_monitor` | `scan_modules` | — | — |
| `offload_result` | `modules/task_canvas.py` | `offload_result` | `scan_modules` | — | — |
| `onboard` | `modules/ruview_bridge.py` | `onboard` | `scan_modules` | — | — |
| `openship_deploy__status` | `modules/openship_deploy.py` | `status` | `scan_modules` | — | — |
| `orca_orchestrator__status` | `modules/orca_orchestrator.py` | `status` | `scan_modules` | — | — |
| `orchestrator_status` | `modules/multi_llm_orchestrator.py` | `orchestrator_status` | `scan_modules` | — | — |
| `overview` | `modules/smart_agenda.py` | `overview` | `scan_modules` | — | — |
| `pair_device` | `modules/ble_scan.py` | `pair_device` | `scan_modules` | — | — |
| `pair_usb` | `modules/usb_programmer.py` | `pair_usb` | `scan_modules` | — | — |
| `patch_litellm` | `modules/instructor_pipeline.py` | `patch_litellm` | `scan_modules` | Instructor (sorties typées Pydantic) | — |
| `pentest` | `modules/security_suite.py` | `pentest` | `scan_modules` | — | — |
| `product_suite__release_v3` | `modules/product_suite.py` | `release_v3` | `scan_modules` | — | — |
| `proxy_for` | `modules/proxy_manager.py` | `proxy_for` | `scan_modules` | — | — |
| `proxy_manager__status` | `modules/proxy_manager.py` | `status` | `scan_modules` | — | — |
| `pull_events` | `modules/google_calendar.py` | `pull_events` | `scan_modules` | — | — |
| `push_event` | `modules/google_calendar.py` | `push_event` | `scan_modules` | — | — |
| `query_episodes` | `modules/episodic_memory.py` | `query_episodes` | `scan_modules` | — | — |
| `read` | `modules/markitdown_ingest.py` | `read` | `scan_modules` | — | — |
| `record_action` | `modules/task_canvas.py` | `record_action` | `scan_modules` | — | — |
| `record_episode` | `modules/episodic_memory.py` | `record_episode` | `scan_modules` | — | — |
| `recovery_offline` | `modules/security_suite.py` | `recovery_offline` | `scan_modules` | — | — |
| `release_notes` | `modules/release_v300.py` | `release_notes` | `scan_modules` | — | — |
| `release_v3` | `modules/product_finalize.py` | `release_v3` | `scan_modules` | — | — |
| `release_v300__get_families_summary` | `modules/release_v300.py` | `release_v300__get_families_summary` | `scan_modules` | — | — |
| `release_v300__get_registry` | `modules/release_v300.py` | `release_v300__get_registry` | `scan_modules` | — | — |
| `reset_memory` | `modules/episodic_memory.py` | `reset_memory` | `scan_modules` | — | — |
| `reset_tuner` | `modules/self_tuning.py` | `reset_tuner` | `scan_modules` | — | — |
| `resolve_gaia_file` | `modules/api_security.py` | `resolve_gaia_file` | `scan_modules` | — | — |
| `restore_session` | `modules/personal_tracker.py` | `restore_session` | `scan_modules` | — | — |
| `rgpd_export` | `modules/security_suite.py` | `rgpd_export` | `scan_modules` | — | — |
| `roadmap` | `modules/release_v300.py` | `roadmap` | `scan_modules` | — | — |
| `route` | `modules/omniroute_local.py` | `route` | `scan_modules` | — | — |
| `route_nl` | `modules/outlines_pipeline.py` | `route_nl` | `scan_modules` | Outlines (génération contrainte) | — |
| `route_query` | `modules/multi_llm_orchestrator.py` | `route_query` | `scan_modules` | — | — |
| `run_autonomy` | `modules/autonomy_suite.py` | `run_autonomy` | `scan_modules` | — | — |
| `run_isolated` | `modules/sandbox.py` | `run_isolated` | `scan_modules` | — | — |
| `run_security_suite` | `modules/security_suite.py` | `run_security_suite` | `scan_modules` | — | — |
| `ruview_bridge__status` | `modules/ruview_bridge.py` | `status` | `scan_modules` | — | — |
| `sandbox__status` | `modules/sandbox.py` | `status` | `scan_modules` | — | — |
| `sandbox_verify` | `modules/security_suite.py` | `sandbox_verify` | `scan_modules` | — | — |
| `save_session_state` | `modules/personal_tracker.py` | `save_session_state` | `scan_modules` | — | — |
| `select_backend` | `modules/gaia_offload.py` | `select_backend` | `scan_modules` | — | — |
| `self_tuning__setup` | `modules/self_tuning.py` | `setup` | `scan_modules` | — | — |
| `session_header` | `modules/gaia_trace_export.py` | `session_header` | `scan_modules` | — | — |
| `setup` | `modules/episodic_memory.py` | `setup` | `scan_modules` | — | — |
| `stack_for_app` | `modules/hf_spaces_tools.py` | `stack_for_app` | `scan_modules` | — | — |
| `start` | `modules/mobile_gateway.py` | `start` | `scan_modules` | — | — |
| `start_boot_splash` | `modules/boot_splash.py` | `start_boot_splash` | `scan_modules` | — | — |
| `structured_generate` | `modules/outlines_pipeline.py` | `structured_generate` | `scan_modules` | Outlines (génération contrainte) | — |
| `suggest` | `modules/self_tuning.py` | `suggest` | `scan_modules` | — | — |
| `suggest_slot` | `modules/smart_agenda.py` | `suggest_slot` | `scan_modules` | — | — |
| `supported_extensions` | `modules/markitdown_ingest.py` | `supported_extensions` | `scan_modules` | — | — |
| `sync_account` | `modules/settings_hub.py` | `sync_account` | `scan_modules` | — | — |
| `sync_all` | `modules/mobile_sync.py` | `sync_all` | `scan_modules` | — | — |
| `sync_documents` | `modules/mobile_sync.py` | `sync_documents` | `scan_modules` | — | — |
| `sync_metadata` | `modules/account_sync.py` | `sync_metadata` | `scan_modules` | — | — |
| `to_markdown` | `modules/family_report.py` | `to_markdown` | `scan_modules` | — | — |
| `to_mermaid` | `modules/task_canvas.py` | `to_mermaid` | `scan_modules` | — | — |
| `train` | `modules/lora_finetune.py` | `train` | `scan_modules` | — | — |
| `tune` | `modules/self_tuning.py` | `tune` | `scan_modules` | — | — |
| `unreal_build` | `modules/unreal_bridge.py` | `unreal_build` | `scan_modules` | — | studio3d |
| `unreal_editor_command` | `modules/unreal_bridge.py` | `unreal_editor_command` | `scan_modules` | — | — |
| `unreal_generate_cpp` | `modules/unreal_bridge.py` | `modules.unreal_bridge::unreal_generate_cpp()` | `scan_integrations` | — | studio3d |
| `unreal_generate_cpp_mcp` | `modules/mcp_server.py` | `unreal_generate_cpp_mcp` | `scan_modules` | — | — |
| `unreal_import_asset` | `modules/unreal_bridge.py` | `modules.unreal_bridge::unreal_import_asset()` | `scan_integrations` | — | — |
| `unreal_list_assets` | `modules/unreal_bridge.py` | `modules.unreal_bridge::unreal_list_assets()` | `scan_integrations` | — | — |
| `unreal_list_source` | `modules/unreal_bridge.py` | `modules.unreal_bridge::unreal_list_source()` | `scan_integrations` | — | studio3d |
| `unreal_read_source` | `modules/unreal_bridge.py` | `modules.unreal_bridge::unreal_read_source()` | `scan_integrations` | — | — |
| `unreal_remote_call` | `modules/unreal_bridge.py` | `modules.unreal_bridge::unreal_remote_call()` | `scan_integrations` | — | — |
| `unreal_remote_status` | `modules/unreal_bridge.py` | `modules.unreal_bridge::unreal_remote_status()` | `scan_integrations` | — | — |
| `unreal_spawn_actor` | `modules/unreal_bridge.py` | `modules.unreal_bridge::unreal_spawn_actor()` | `scan_integrations` | — | — |
| `unreal_status` | `modules/unreal_bridge.py` | `modules.unreal_bridge::unreal_status()` | `scan_integrations` | — | studio3d |
| `unreal_status_mcp` | `modules/mcp_server.py` | `unreal_status_mcp` | `scan_modules` | — | — |
| `unreal_write_source` | `modules/unreal_bridge.py` | `modules.unreal_bridge::unreal_write_source()` | `scan_integrations` | — | — |
| `upsert` | `modules/qdrant_index.py` | `upsert` | `scan_modules` | Qdrant RAG vectoriel | — |
| `upsert_from_google` | `modules/calendar_store.py` | `upsert_from_google` | `scan_modules` | — | — |
| `vault_rotate` | `modules/security_suite.py` | `vault_rotate` | `scan_modules` | — | — |
| `worldmonitor_feed__status` | `modules/worldmonitor_feed.py` | `status` | `scan_modules` | — | — |
| `write_trace_jsonl` | `modules/gaia_trace_export.py` | `write_trace_jsonl` | `scan_modules` | — | — |

### learning (3)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `find_course` | `modules/learning_resources.py` | `find_course` | `scan_modules` | — | — |
| `get_volume` | `modules/learning_resources.py` | `get_volume` | `scan_modules` | — | — |
| `list_course_domains` | `modules/learning_resources.py` | `list_course_domains` | `scan_modules` | — | — |

### llm (1)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `omniroute` | `modules/omniroute_local.py` | `modules.omniroute_local::route()` | `scan_integrations` | — | — |

### presence (2)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `presence` | `modules/ruview_bridge.py` | `presence` | `scan_modules` | — | — |
| `presence_real` | `modules/ruview_bridge.py` | `presence_real` | `scan_modules` | — | — |

### project (4)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `openship_list` | `modules/openship_deploy.py` | `modules.openship_deploy::openship_list()` | `scan_integrations` | — | deploy |
| `openship_status` | `modules/openship_deploy.py` | `modules.openship_deploy::openship_status()` | `scan_integrations` | — | deploy |
| `predictive_planner` | `modules/autonomy_suite.py` | `predictive_planner` | `scan_modules` | — | — |
| `unreal_project_info` | `modules/unreal_bridge.py` | `modules.unreal_bridge::unreal_project_info()` | `scan_integrations` | — | — |

### recherche (9)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `api_search_repos` | `modules/github.py` | `api_search_repos` | `scan_modules` | — | — |
| `clone_or_pull` | `modules/github_search.py` | `clone_or_pull` | `scan_modules` | — | — |
| `mcp_rag_search` | `modules/mcp_client.py` | `mcp_rag_search` | `scan_modules` | — | — |
| `parse_repo` | `modules/github_search.py` | `parse_repo` | `scan_modules` | — | — |
| `rag_search` | `modules/mcp_server.py` | `rag_search` | `scan_modules` | — | — |
| `repo_info` | `modules/github_search.py` | `repo_info` | `scan_modules` | — | github |
| `search` | `modules/qdrant_index.py` | `search` | `scan_modules` | Qdrant RAG vectoriel | — |
| `search_messages` | `modules/oauth_graph.py` | `search_messages` | `scan_modules` | — | mail |
| `search_repos` | `modules/github_search.py` | `search_repos` | `scan_modules` | — | github |

### reseau (36)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `bluetooth_backend` | `modules/bluetooth_devices.py` | `bluetooth_backend` | `scan_modules` | — | — |
| `bluetooth_devices` | `modules/bluetooth_devices.py` | `bluetooth_devices` | `scan_modules` | — | — |
| `bt_connect` | `modules/bluetooth_devices.py` | `bt_connect` | `scan_modules` | — | connection_hub |
| `bt_disconnect` | `modules/bluetooth_devices.py` | `bt_disconnect` | `scan_modules` | — | — |
| `bt_pair` | `modules/bluetooth_devices.py` | `bt_pair` | `scan_modules` | — | connection_hub |
| `bt_scan` | `modules/bluetooth_devices.py` | `bt_scan` | `scan_modules` | — | — |
| `bt_status` | `modules/bluetooth_devices.py` | `bt_status` | `scan_modules` | — | — |
| `bt_sync` | `modules/bluetooth_devices.py` | `bt_sync` | `scan_modules` | — | connection_hub |
| `connected_devices` | `modules/network_devices.py` | `connected_devices` | `scan_modules` | — | — |
| `enable_disable_adapter` | `modules/ble_scan.py` | `enable_disable_adapter` | `scan_modules` | — | — |
| `entry_event` | `modules/gaia_notify.py` | `entry_event` | `scan_modules` | — | — |
| `exit_event` | `modules/gaia_notify.py` | `exit_event` | `scan_modules` | — | — |
| `flush_dns` | `modules/wifi_force_recovery.py` | `flush_dns` | `scan_modules` | — | — |
| `identify_device` | `modules/network_devices.py` | `identify_device` | `scan_modules` | — | — |
| `intrusion_event` | `modules/gaia_notify.py` | `intrusion_event` | `scan_modules` | — | — |
| `intrusions` | `modules/network_devices.py` | `intrusions` | `scan_modules` | — | — |
| `is_mounted` | `modules/mount_smb.py` | `is_mounted` | `scan_modules` | — | — |
| `is_safe_smb_path` | `modules/mount_smb.py` | `is_safe_smb_path` | `scan_modules` | — | — |
| `mail_unread_event` | `modules/gaia_notify.py` | `mail_unread_event` | `scan_modules` | — | — |
| `mark_known` | `modules/network_devices.py` | `mark_known` | `scan_modules` | — | — |
| `mount_share` | `modules/mount_smb.py` | `mount_share` | `scan_modules` | — | — |
| `mount_smb` | `modules/usb_programmer.py` | `mount_smb` | `scan_modules` | — | — |
| `mount_smb__status` | `modules/mount_smb.py` | `status` | `scan_modules` | — | — |
| `notifications__notify` | `modules/notifications.py` | `notify` | `scan_modules` | — | — |
| `notify` | `modules/gaia_notify.py` | `notify` | `scan_modules` | — | — |
| `recover_bt_action` | `modules/network_force_recovery.py` | `recover_bt_action` | `scan_modules` | — | — |
| `recover_wifi_connect` | `modules/network_force_recovery.py` | `recover_wifi_connect` | `scan_modules` | — | — |
| `reset_tcpip` | `modules/wifi_force_recovery.py` | `reset_tcpip` | `scan_modules` | — | — |
| `scan_ble` | `modules/ble_scan.py` | `scan_ble` | `scan_modules` | — | — |
| `scan_smb_shares` | `modules/mount_smb.py` | `scan_smb_shares` | `scan_modules` | — | — |
| `unmount_share` | `modules/mount_smb.py` | `unmount_share` | `scan_modules` | — | — |
| `wifi_connect` | `modules/network_devices.py` | `wifi_connect` | `scan_modules` | — | connection_hub |
| `wifi_disconnect` | `modules/network_devices.py` | `wifi_disconnect` | `scan_modules` | — | — |
| `wifi_networks` | `modules/network_devices.py` | `wifi_networks` | `scan_modules` | — | — |
| `wifi_scan` | `modules/network_devices.py` | `wifi_scan` | `scan_modules` | — | — |
| `wifi_status` | `modules/network_devices.py` | `wifi_status` | `scan_modules` | — | — |

### router (1)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `router_dispatch` | `kernel/router.py` | `router_dispatch` | `scan_kernel` | — | — |

### sense (2)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `ruview_claim_check` | `modules/ruview_bridge.py` | `modules.ruview_bridge::claim_check()` | `scan_integrations` | — | — |
| `ruview_presence` | `modules/ruview_bridge.py` | `modules.ruview_bridge::presence()` | `scan_integrations` | — | — |

### skills (5)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `skills_get` | `modules/skills.py` | `skills_get` | `scan_skills` | — | skills |
| `skills_list` | `modules/skills.py` | `skills_list` | `scan_skills` | — | skills |
| `skills_match` | `modules/skills.py` | `skills_match` | `scan_skills` | — | skills |
| `skills_registry_status` | `modules/skills.py` | `skills_registry_status` | `scan_skills` | — | — |
| `skills_status` | `modules/skills.py` | `skills_status` | `scan_skills` | — | — |

### system (24)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `audit_export` | `modules/security_suite.py` | `audit_export` | `scan_modules` | — | — |
| `autopilot_enqueue` | `core/autopilot.py` | `core.autopilot::enqueue_goal()` | `scan_integrations` | — | — |
| `autopilot_status` | `core/autopilot.py` | `core.autopilot::status()` | `scan_integrations` | — | — |
| `delete_message` | `modules/email_client.py` | `delete_message` | `scan_modules` | — | mail |
| `diagnose` | `modules/hardware_diag.py` | `diagnose` | `scan_modules` | — | health |
| `eventbus_history` | `kernel/eventbus.py` | `eventbus_history` | `scan_kernel` | — | — |
| `gaia_apps_manifest_status` | `kernel/gaia_apps_manifest (manifest)` | `gaia_apps_manifest_status` | `scan_gaia_manifest` | — | — |
| `gaia_reorg_audit` | `kernel/gaia_apps_manifest (manifest)` | `gaia_reorg_audit` | `scan_gaia_manifest` | — | — |
| `gaia_vault_shortcuts` | `modules/files.py` | `gaia_vault_shortcuts` | `scan_modules` | — | — |
| `get_accounts` | `modules/settings_hub.py` | `get_accounts` | `scan_modules` | — | — |
| `get_config` | `modules/mcp_server.py` | `get_config` | `scan_modules` | — | — |
| `integrations_status` | `core/integrations_registry.py` | `core.integrations_registry::status()` | `scan_integrations` | — | — |
| `is_configured` | `modules/oauth_qr.py` | `is_configured` | `scan_modules` | — | — |
| `list_profiles` | `modules/multi_llm_orchestrator.py` | `list_profiles` | `scan_modules` | — | — |
| `load_filters` | `modules/gaia_trace_export.py` | `load_filters` | `scan_modules` | — | — |
| `mcp_get_config` | `modules/mcp_client.py` | `mcp_get_config` | `scan_modules` | — | — |
| `nodes_healthcheck` | `kernel/node.py` | `nodes_healthcheck` | `scan_kernel` | — | — |
| `nodes_list` | `kernel/node.py` | `nodes_list` | `scan_kernel` | — | — |
| `openship_deploy` | `modules/openship_deploy.py` | `modules.openship_deploy::openship_deploy()` | `scan_integrations` | — | deploy |
| `send_ntfy` | `modules/notifications.py` | `send_ntfy` | `scan_modules` | — | — |
| `set_dns` | `modules/wifi_force_recovery.py` | `set_dns` | `scan_modules` | — | — |
| `sync` | `modules/sync_agenda.py` | `sync` | `scan_modules` | — | — |
| `update_proxy_config` | `modules/proxy_manager.py` | `update_proxy_config` | `scan_modules` | — | — |
| `vault_query` | `kernel/vault.py` | `vault_query` | `scan_kernel` | — | — |

### unreal (13)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `unreal_bridge__hermes_review_unreal` | `modules/unreal_bridge.py` | `modules.unreal_bridge (alias)` | `scan_integrations` | — | — |
| `unreal_bridge__hermes_unreal_workflow` | `modules/unreal_bridge.py` | `modules.unreal_bridge (alias)` | `scan_integrations` | — | — |
| `unreal_bridge__unreal_generate_cpp` | `modules/unreal_bridge.py` | `modules.unreal_bridge (alias)` | `scan_integrations` | — | — |
| `unreal_bridge__unreal_import_asset` | `modules/unreal_bridge.py` | `modules.unreal_bridge (alias)` | `scan_integrations` | — | — |
| `unreal_bridge__unreal_list_assets` | `modules/unreal_bridge.py` | `modules.unreal_bridge (alias)` | `scan_integrations` | — | — |
| `unreal_bridge__unreal_list_source` | `modules/unreal_bridge.py` | `modules.unreal_bridge (alias)` | `scan_integrations` | — | — |
| `unreal_bridge__unreal_project_info` | `modules/unreal_bridge.py` | `modules.unreal_bridge (alias)` | `scan_integrations` | — | — |
| `unreal_bridge__unreal_read_source` | `modules/unreal_bridge.py` | `modules.unreal_bridge (alias)` | `scan_integrations` | — | — |
| `unreal_bridge__unreal_remote_call` | `modules/unreal_bridge.py` | `modules.unreal_bridge (alias)` | `scan_integrations` | — | — |
| `unreal_bridge__unreal_remote_status` | `modules/unreal_bridge.py` | `modules.unreal_bridge (alias)` | `scan_integrations` | — | — |
| `unreal_bridge__unreal_spawn_actor` | `modules/unreal_bridge.py` | `modules.unreal_bridge (alias)` | `scan_integrations` | — | — |
| `unreal_bridge__unreal_status` | `modules/unreal_bridge.py` | `modules.unreal_bridge (alias)` | `scan_integrations` | — | — |
| `unreal_bridge__unreal_write_source` | `modules/unreal_bridge.py` | `modules.unreal_bridge (alias)` | `scan_integrations` | — | — |

### vision (44)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `analyze_local` | `modules/github_search.py` | `analyze_local` | `scan_modules` | — | — |
| `apply_perf` | `modules/image_perf.py` | `apply_perf` | `scan_modules` | — | — |
| `apply_preset` | `modules/image_quality.py` | `apply_preset` | `scan_modules` | — | — |
| `apply_slicing` | `modules/image_perf.py` | `apply_slicing` | `scan_modules` | — | — |
| `backup` | `modules/backup_integrity.py` | `backup` | `scan_modules` | — | — |
| `compile_pipe` | `modules/image_perf.py` | `compile_pipe` | `scan_modules` | — | — |
| `detect_changes` | `modules/usb_watch.py` | `detect_changes` | `scan_modules` | — | — |
| `diagnose_wifi` | `modules/wifi_force_recovery.py` | `diagnose_wifi` | `scan_modules` | — | — |
| `enrich_prompt` | `modules/image_quality.py` | `enrich_prompt` | `scan_modules` | — | — |
| `face_recognize` | `modules/mcp_server.py` | `face_recognize` | `scan_modules` | — | — |
| `force_reconnect` | `modules/wifi_force_recovery.py` | `force_reconnect` | `scan_modules` | — | — |
| `get_events` | `modules/frigate_bridge.py` | `get_events` | `scan_modules` | — | — |
| `hf_image_edit` | `modules/hf_spaces_tools.py` | `hf_image_edit` | `scan_modules` | — | dreams |
| `hf_image_edit_fast` | `modules/hf_spaces_tools.py` | `hf_image_edit_fast` | `scan_modules` | — | — |
| `hf_image_gen` | `modules/hf_spaces_tools.py` | `hf_image_gen` | `scan_modules` | — | dreams |
| `hf_image_upscale` | `modules/hf_spaces_tools.py` | `hf_image_upscale` | `scan_modules` | — | — |
| `hf_ocr` | `modules/hf_spaces_tools.py` | `hf_ocr` | `scan_modules` | — | files |
| `hf_scene_describe` | `modules/hf_spaces_tools.py` | `hf_scene_describe` | `scan_modules` | — | vision |
| `illustrate` | `modules/gaia_dreams_image.py` | `illustrate` | `scan_modules` | — | dreams |
| `image_gen__generate` | `modules/image_gen.py` | `generate` | `scan_modules` | — | — |
| `image_perf__status` | `modules/image_perf.py` | `status` | `scan_modules` | — | — |
| `index_photos` | `modules/image_rag.py` | `index_photos` | `scan_modules` | — | — |
| `is_recommended_applied` | `modules/face_config.py` | `is_recommended_applied` | `scan_modules` | — | — |
| `latest_snapshot` | `modules/frigate_bridge.py` | `latest_snapshot` | `scan_modules` | — | — |
| `learning_resources__tool` | `modules/learning_resources.py` | `learning_resources__tool` | `scan_modules` | — | — |
| `list_cameras` | `modules/frigate_bridge.py` | `list_cameras` | `scan_modules` | — | vision |
| `list_images` | `modules/image_gen.py` | `list_images` | `scan_modules` | — | — |
| `markitdown_ingest__tool` | `modules/markitdown_ingest.py` | `tool` | `scan_modules` | — | — |
| `mcp_face_recognize` | `modules/mcp_client.py` | `mcp_face_recognize` | `scan_modules` | — | — |
| `pdf_tools__tool` | `modules/pdf_tools.py` | `pdf_tools__tool` | `scan_modules` | — | — |
| `presence_sim` | `modules/ruview_bridge.py` | `presence_sim` | `scan_modules` | — | — |
| `preview_payload` | `modules/oauth_graph.py` | `preview_payload` | `scan_modules` | — | — |
| `probe_backend` | `modules/image_perf.py` | `probe_backend` | `scan_modules` | — | — |
| `publish_detections` | `modules/frigate_bridge.py` | `publish_detections` | `scan_modules` | — | — |
| `query` | `modules/image_rag.py` | `query` | `scan_modules` | — | — |
| `rag_docs__query` | `modules/rag_docs.py` | `query` | `scan_modules` | — | — |
| `recommended_threshold` | `modules/face_config.py` | `recommended_threshold` | `scan_modules` | — | vision |
| `register_default_contracts` | `modules/prompt_contract.py` | `register_default_contracts` | `scan_modules` | — | — |
| `rgpd_erase` | `modules/security_suite.py` | `rgpd_erase` | `scan_modules` | — | — |
| `scan` | `modules/usb_watch.py` | `scan` | `scan_modules` | — | connection_hub |
| `set_custom_output_dir` | `modules/image_gen.py` | `set_custom_output_dir` | `scan_modules` | — | — |
| `tool` | `modules/code_reviewer.py` | `tool` | `scan_modules` | — | — |
| `variante_seed` | `modules/image_quality.py` | `variante_seed` | `scan_modules` | — | — |
| `vision_analyze_image` | `modules/vision_engine.py` | `vision_analyze_image` | `scan_modules` | — | — |

### world (1)

| Outil | Fichier | Fonction | Pipe | Pipeline LLM | Apps UI |
|---|---|---|---|---|---|
| `worldmonitor_brief` | `modules/worldmonitor_feed.py` | `modules.worldmonitor_feed::brief()` | `scan_integrations` | — | — |

## Détail par module (fichier source)

### `modules/unreal_bridge.py` (28 outils)

- **`hermes_review_unreal`** — Revue C++ UE via portail Hermes (cloud superviseur).
  - Pipe: `scan_integrations` · Tags: — · Apps: studio3d
- **`hermes_unreal_workflow`** — Pipeline complet : génère → revue Hermes → (optionnel) écriture source.
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_bridge__hermes_review_unreal`** — Hermes revue C++ Unreal
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_bridge__hermes_unreal_workflow`** — Hermes workflow Unreal complet
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_bridge__unreal_generate_cpp`** — Unreal générer C++ (Ollama)
  - Pipe: `scan_integrations` · Tags: ollama · Apps: aucune
- **`unreal_bridge__unreal_import_asset`** — Unreal importe asset (RC)
  - Pipe: `scan_integrations` · Tags: setter · Apps: aucune
- **`unreal_bridge__unreal_list_assets`** — Unreal liste assets (RC)
  - Pipe: `scan_integrations` · Tags: list, getter, setter · Apps: aucune
- **`unreal_bridge__unreal_list_source`** — Unreal lister sources C++
  - Pipe: `scan_integrations` · Tags: list · Apps: aucune
- **`unreal_bridge__unreal_project_info`** — Unreal info .uproject
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_bridge__unreal_read_source`** — Unreal lire source
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_bridge__unreal_remote_call`** — Unreal Remote Control call
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_bridge__unreal_remote_status`** — Unreal Remote Control healthcheck
  - Pipe: `scan_integrations` · Tags: getter · Apps: aucune
- **`unreal_bridge__unreal_spawn_actor`** — Unreal spawn actor (RC)
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_bridge__unreal_status`** — Unreal statut projet + Remote Control
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_bridge__unreal_write_source`** — Unreal écrire source (Trust=0)
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_build`** — Compile le projet via UnrealBuildTool (UBT).
  - Pipe: `scan_modules` · Tags: — · Apps: studio3d
- **`unreal_editor_command`** — Exécute une commande console UE via Remote Control.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`unreal_generate_cpp`** — Génère du C++ UE via Ollama (étape locale du workflow Hermes).
  - Pipe: `scan_integrations` · Tags: ollama · Apps: studio3d
- **`unreal_import_asset`** — Importe un asset (FBX/GLTF/texture) via Remote Control Web API.
  - Pipe: `scan_integrations` · Tags: setter · Apps: aucune
- **`unreal_list_assets`** — Liste les assets d'un dossier blueprint (/Game/...).
  - Pipe: `scan_integrations` · Tags: list, getter, setter · Apps: aucune
- **`unreal_list_source`** — Liste les sources C++ du module (Source/).
  - Pipe: `scan_integrations` · Tags: list · Apps: studio3d
- **`unreal_project_info`** — Lit le .uproject (modules, version moteur).
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_read_source`** — Lit un fichier source sous Source/ (lecture seule, Trust=0 safe).
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_remote_call`** — Appelle une fonction UObject via Remote Control Web API (éditeur ouvert).
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_remote_status`** — Healthcheck du Remote Control Web API (V56).
  - Pipe: `scan_integrations` · Tags: getter · Apps: aucune
- **`unreal_spawn_actor`** — Fait apparaître un actor C++ existant via Remote Control (V54).
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_status`** — État du pont Unreal (projet, Remote Control, moteur).
  - Pipe: `scan_integrations` · Tags: — · Apps: studio3d
- **`unreal_write_source`** — Écrit un fichier source — mutatif, confirm=True requis (Trust=0).
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune

### `modules/oauth_graph.py` (17 outils)

- **`build_send_payload`** — Construit le JSON sendMail Graph.
  - Pipe: `scan_modules` · Tags: messaging, microsoft_graph · Apps: aucune
- **`forward_message`** — Transfère un message (Trust=0).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`list_attachments`** — Liste les pièces jointes d'un message.
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`list_folders`** — Dossiers Graph supportés (v1.1.1).
  - Pipe: `scan_modules` · Tags: list, microsoft_graph · Apps: aucune
- **`list_graph_drafts`** — Brouillons sur le serveur Graph.
  - Pipe: `scan_modules` · Tags: list, microsoft_graph · Apps: aucune
- **`list_messages`** — Liste les messages d'un dossier Graph (lecture seule).
  - Pipe: `scan_modules` · Tags: list, microsoft_graph · Apps: mail
- **`mark_read`** — Marque un message lu / non lu (PATCH).
  - Pipe: `scan_modules` · Tags: — · Apps: mail
- **`oauth_graph__delete_message`** — Supprime un message Graph (Trust=0 : jeton obligatoire).
  - Pipe: `scan_modules` · Tags: microsoft_graph · Apps: aucune
- **`oauth_graph__get_message`** — Détail d'un message (corps inclus).
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`preview_payload`** — Retourne le payload Graph sans envoi (aperçu debug).
  - Pipe: `scan_modules` · Tags: microsoft_graph · Apps: aucune
- **`profile`** — Profil du compte Microsoft connecté.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`reply_message`** — Répond à un message (Trust=0).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`search_messages`** — Recherche OData $search dans la boîte.
  - Pipe: `scan_modules` · Tags: — · Apps: mail
- **`send_draft`** — Envoie un brouillon local via Microsoft Graph.
  - Pipe: `scan_modules` · Tags: messaging, microsoft_graph · Apps: aucune
- **`send_mail`** — Envoie un courriel via Microsoft Graph (Trust=0 : jeton obligatoire).
  - Pipe: `scan_modules` · Tags: messaging, microsoft_graph · Apps: aucune
- **`sync_graph_drafts_to_local`** — Synchronise les brouillons Graph vers _DRAFTS locaux (miroir lecture).
  - Pipe: `scan_modules` · Tags: microsoft_graph · Apps: aucune
- **`unread_count`** — Nombre de messages non lus dans un dossier.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/hf_spaces_tools.py` (12 outils)

- **`gaia_os_stack`** — Matrice 21 apps : statut local + Spaces complémentaires.
  - Pipe: `scan_modules` · Tags: — · Apps: health
- **`hf_image_edit`** — Édition image cloud (app Rêves · Omni-Image-Editor).
  - Pipe: `scan_modules` · Tags: — · Apps: dreams
- **`hf_image_edit_fast`** — Édition image rapide fallback (FireRed).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`hf_image_gen`** — Génération image cloud (app Rêves).
  - Pipe: `scan_modules` · Tags: — · Apps: dreams
- **`hf_image_upscale`** — Upscale / watermark removal (app Rêves · Omni-Image-Editor).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`hf_mesh_3d`** — Image → mesh 3D (app 3D · TRELLIS.2).
  - Pipe: `scan_modules` · Tags: mesh · Apps: aucune
- **`hf_ocr`** — OCR PDF/image → texte (app Fichiers · M8).
  - Pipe: `scan_modules` · Tags: ocr, pdf · Apps: files
- **`hf_scene_describe`** — Description scène / VQA (app Vision · Mage-VL).
  - Pipe: `scan_modules` · Tags: — · Apps: vision
- **`hf_trace_donate`** — Lien export traces Gaia → trace-commons.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`hf_transcribe`** — STT fallback (app Voix).
  - Pipe: `scan_modules` · Tags: stt · Apps: voice
- **`hf_tts`** — TTS fallback (app Voix).
  - Pipe: `scan_modules` · Tags: tts · Apps: aucune
- **`stack_for_app`** — Détail fonctionnel d'une app.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/mcp_server.py` (10 outils)

- **`evaluate_answer`** — Évaluateur M14 (Juge/Avocat/Évaluateur).
  - Pipe: `scan_modules` · Tags: evaluation · Apps: aucune
- **`face_recognize`** — Reconnaissance faciale via face_engine.
  - Pipe: `scan_modules` · Tags: face · Apps: aucune
- **`generate_response`** — Génération LLM lourde sur Puissance (4070 Ti).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`get_config`** — Accès config gaia_common partagée.
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`hermes_review_unreal_mcp`** — Revue C++ Unreal via portail Hermes.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`info`** — Statut MCP server (contrat gaia_common).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`judge_prompt`** — Prompt contractuel pour Juge M14.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`rag_search`** — Recherche RAG centralisée (memory_store).
  - Pipe: `scan_modules` · Tags: rag · Apps: aucune
- **`unreal_generate_cpp_mcp`** — Génère du C++ UE5 via Ollama (workflow Hermes).
  - Pipe: `scan_modules` · Tags: ollama · Apps: aucune
- **`unreal_status_mcp`** — Statut pont Unreal Engine (projet + Remote Control).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/gaia_trace_export.py` (9 outils)

- **`actions_to_messages`** — Convertit l'historique agent_loop en lignes STS.
  - Pipe: `scan_modules` · Tags: agent · Apps: aucune
- **`anonymize_text`** — Retire secrets, emails, chemins Gaia et IPs cluster.
  - Pipe: `scan_modules` · Tags: email · Apps: aucune
- **`export_agent_state`** — Exporte AgentState (session_id + action_history).
  - Pipe: `scan_modules` · Tags: agent · Apps: aucune
- **`export_cycle_result`** — Exporte le retour de agent_loop.run_cycle() ou tick().
  - Pipe: `scan_modules` · Tags: agent · Apps: aucune
- **`export_cycle_to_file`** — Export fichier prêt pour revue locale ou upload HF.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`load_filters`** — Charge config/agent_trace_filters.json.
  - Pipe: `scan_modules` · Tags: agent · Apps: aucune
- **`message_line`** — Une ligne message STS-Format.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`session_header`** — Ligne d'en-tête STS-Format.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`write_trace_jsonl`** — Écrit un fichier JSONL STS-Format.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/network_devices.py` (9 outils)

- **`connected_devices`** — Appareils reellement connectes au LAN (IP + MAC + nom si resolu).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`identify_device`** — Interroge un appareil (IP): hostname + MAC + fabricant (OUI local).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`intrusions`** — Compare les appareils connectes a la whitelist.
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`mark_known`** — Ajoute un MAC a la whitelist de confiance (action user uniquement).
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`wifi_connect`** — Connecte au SSID. En SIM, persiste l'etat; sous Windows utilise netsh.
  - Pipe: `scan_modules` · Tags: wifi · Apps: connection_hub
- **`wifi_disconnect`** — Deconnecte la carte Wi-Fi.
  - Pipe: `scan_modules` · Tags: wifi · Apps: aucune
- **`wifi_networks`** — Compat: retourne le meme contrat normalise que wifi_scan().
  - Pipe: `scan_modules` · Tags: scanner, wifi · Apps: aucune
- **`wifi_scan`** — Liste les réseaux Wi-Fi visibles.
  - Pipe: `scan_modules` · Tags: list, scanner, wifi · Apps: aucune
- **`wifi_status`** — Etat de la connexion Wi-Fi active (SSID, signal, etat).
  - Pipe: `scan_modules` · Tags: wifi · Apps: aucune

### `modules/ruview_bridge.py` (9 outils)

- **`claim_check`** — Lint text for untagged / overstated sensing accuracy claims.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`node_monitor`** — Assert CSI flowing — real backend checks serial, sim reports none.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`onboard`** — Pick RuView onboarding path (docker-demo\|repo-build\|live-esp32).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`presence`** — Présence CSI réelle (ESP32). SIM seulement si GAIA_ALLOW_SIM=1.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`presence_real`** — Présence réelle depuis ESP32 CSI. Erreur honnête si pas de matériel.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`presence_sim`** — Simulate coarse WiFi presence for a room (not camera).
  - Pipe: `scan_modules` · Tags: camera, wifi · Apps: aucune
- **`ruview_bridge__status`** — RuView bridge status.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`ruview_claim_check`** — RuView claim-check
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`ruview_presence`** — RuView présence CSI
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune

### `modules/bluetooth_devices.py` (8 outils)

- **`bluetooth_backend`** — Retourne le backend Bluetooth actif ('sim' ou 'windows').
  - Pipe: `scan_modules` · Tags: bluetooth · Apps: aucune
- **`bluetooth_devices`** — Expose les périphériques avec addr/pair/connect/sync.
  - Pipe: `scan_modules` · Tags: bluetooth · Apps: aucune
- **`bt_connect`** — Connecter un appareil Bluetooth. force=True contourne avec avertissement.
  - Pipe: `scan_modules` · Tags: bluetooth · Apps: connection_hub
- **`bt_disconnect`** — Déconnecter un (ou tous les) appareil(s) Bluetooth. force=True avec avertissement.
  - Pipe: `scan_modules` · Tags: bluetooth · Apps: aucune
- **`bt_pair`** — Appaire un appareil Bluetooth. force=True contourne avec avertissement.
  - Pipe: `scan_modules` · Tags: bluetooth · Apps: connection_hub
- **`bt_scan`** — Scan Bluetooth : liste les appareils visibles (Windows réel).
  - Pipe: `scan_modules` · Tags: list, scanner, bluetooth · Apps: aucune
- **`bt_status`** — État Bluetooth : powered, connected, paired_count, backend.
  - Pipe: `scan_modules` · Tags: bluetooth · Apps: aucune
- **`bt_sync`** — Synchronise un appareil Bluetooth appairé. force=True avec avertissement.
  - Pipe: `scan_modules` · Tags: bluetooth · Apps: connection_hub

### `modules/email_client.py` (8 outils)

- **`confirm_send`** — EXECUTE l'envoi (apres validation humaine uniquement).
  - Pipe: `scan_modules` · Tags: messaging · Apps: aucune
- **`delete_message`** — Suppression — Graph ou IMAP selon config (Trust=0).
  - Pipe: `scan_modules` · Tags: microsoft_graph · Apps: mail
- **`draft`** — Prepare un brouillon. Stocke en memoire (pas d'envoi). Retourne draft_id.
  - Pipe: `scan_modules` · Tags: — · Apps: mail
- **`encrypt`** — Alias public pour stockage OAuth (oauth_qr).
  - Pipe: `scan_modules` · Tags: security, oauth · Apps: aucune
- **`extract_draft_id`** — Extrait draft_id depuis réponse draft (top-level ou nested result).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`get_message`** — Détail message — Graph si connecté, sinon non disponible en IMAP v1.0.
  - Pipe: `scan_modules` · Tags: getter, microsoft_graph · Apps: mail
- **`save_credentials`** — Teste puis stocke (chiffre) les identifiants. JAMAIS en clair.
  - Pipe: `scan_modules` · Tags: — · Apps: mail
- **`test_connection`** — Teste la connexion IMAP Gmail. Retourne {ok, error?}.
  - Pipe: `scan_modules` · Tags: — · Apps: mail

### `modules/pdf_tools.py` (8 outils)

- **`pdf_extract_text`** — Extrait le texte d'un PDF (via PyMuPDF/fitz).
  - Pipe: `scan_modules` · Tags: list, pdf · Apps: aucune
- **`pdf_info`** — Métadonnées et info d'un PDF.
  - Pipe: `scan_modules` · Tags: security, pdf · Apps: aucune
- **`pdf_merge`** — Fusionne plusieurs PDF en un seul.
  - Pipe: `scan_modules` · Tags: list, pdf · Apps: aucune
- **`pdf_ocr`** — OCR sur PDF (images scannées) via pymupdf + tesseract (marker-pdf fallback).
  - Pipe: `scan_modules` · Tags: ocr, scanner, pdf · Apps: aucune
- **`pdf_secure`** — Chiffre/protege un PDF (mots de passe + permissions).
  - Pipe: `scan_modules` · Tags: security, pdf · Apps: aucune
- **`pdf_split`** — Split un PDF en fichiers séparés.
  - Pipe: `scan_modules` · Tags: list, pdf · Apps: aucune
- **`pdf_to_images`** — Convertit pages PDF en images (PNG/JPG).
  - Pipe: `scan_modules` · Tags: list, pdf · Apps: aucune
- **`pdf_tools__tool`** — Décorateur pour enregistrer une fonction comme outil Gaia.
  - Pipe: `scan_modules` · Tags: ocr, scanner, pdf · Apps: aucune

### `modules/security_suite.py` (8 outils)

- **`audit_export`** — Exporte le journal immuable (V198).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`pentest`** — Lance un pentest automatisé (V184).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`recovery_offline`** — Vérifie le mode dégradé offline (V193).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`rgpd_erase`** — Efface les données d'un utilisateur (RGPD droit à l'oubli).
  - Pipe: `scan_modules` · Tags: face · Apps: aucune
- **`rgpd_export`** — Exporte toutes les données d'un utilisateur (RGPD art. 20).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`run_security_suite`** — Exécute la suite sécurité complète.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`sandbox_verify`** — Vérifie la signature d'un plugin (V197).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`vault_rotate`** — Rotation automatique d'un secret (vault local).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/backup_encryption.py` (7 outils)

- **`decrypt_bytes`** — Déchiffre (salt+iv+ct) -> octets originaux. None si échec.
  - Pipe: `scan_modules` · Tags: security · Apps: aucune
- **`decrypt_file`** — Déchiffre un .enc -> fichier original. Retourne chemin ou None.
  - Pipe: `scan_modules` · Tags: security · Apps: aucune
- **`derive_key`** — Dérive une clé 32 octets depuis un secret utilisateur.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`encrypt_bytes`** — Chiffre des octets -> ciphertext (salt+iv+ct). None si pas de clé/erreur.
  - Pipe: `scan_modules` · Tags: security · Apps: aucune
- **`encrypt_dir`** — Chiffre récursivement un dossier, préserve l'arborescence.
  - Pipe: `scan_modules` · Tags: security · Apps: aucune
- **`encrypt_file`** — Chiffre un fichier -> `dst` (.enc). Retourne le chemin dst ou None.
  - Pipe: `scan_modules` · Tags: security · Apps: aucune
- **`status`** — État du module — offline-safe, jamais d'exposé au cloud.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/code_review_graph_bridge.py` (7 outils)

- **`build_or_update`** — Build or update structural code graph (inventory réel des .py).
  - Pipe: `scan_modules` · Tags: microsoft_graph · Apps: codegraph
- **`code_review_graph_bridge__status`** — CRG bridge status.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`crg_build`** — Code Review Graph build
  - Pipe: `scan_integrations` · Tags: microsoft_graph · Apps: aucune
- **`crg_impact`** — Code Review Graph impact
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`get_impact_radius`** — Blast radius of changed files (SIM heuristic by directory).
  - Pipe: `scan_modules` · Tags: getter · Apps: codegraph
- **`get_minimal_context`** — Ultra-compact context (~100 tokens).
  - Pipe: `scan_modules` · Tags: getter · Apps: codegraph
- **`get_review_context`** — Compact review context for agent.
  - Pipe: `scan_modules` · Tags: getter, agent · Apps: codegraph

### `modules/openship_deploy.py` (7 outils)

- **`openship_deploy`** — Deploy réel SSH/rsync si configuré. SIM uniquement si GAIA_ALLOW_SIM=1.
  - Pipe: `scan_integrations` · Tags: ssh · Apps: deploy
- **`openship_deploy__openship_deploy`** — Openship deploy SIM (Autopilot)
  - Pipe: `scan_integrations` · Tags: ssh · Apps: aucune
- **`openship_deploy__openship_list`** — Openship lister projets
  - Pipe: `scan_integrations` · Tags: list · Apps: aucune
- **`openship_deploy__openship_status`** — Openship status projet
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`openship_deploy__status`** — Openship bridge status.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`openship_list`** — List Openship projects (SIM).
  - Pipe: `scan_integrations` · Tags: list · Apps: deploy
- **`openship_status`** — Status of one project.
  - Pipe: `scan_integrations` · Tags: — · Apps: deploy

### `modules/autonomy_suite.py` (6 outils)

- **`behavioral_companion`** — Compagnon qui s'adapte à l'état utilisateur (V243).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`feedback_lora`** — Auto-entraînement LoRA depuis feedback (V244).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`loop_engineering_v2`** — Boucle agentique avec RTOC (Red-Green-Refactor-Observation) + anti-stagnation.
  - Pipe: `scan_modules` · Tags: agent · Apps: aucune
- **`predictive_planner`** — Planifie des tâches basées sur les habitudes (ML offline sklearn/torch).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`run_autonomy`** — Exécute une boucle d'autonomie complète.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`specialized_agent`** — Agent spécialisé offline (code/debug via qwen2.5-coder, V245).
  - Pipe: `scan_modules` · Tags: agent · Apps: aucune

### `modules/hf_spaces_bridge.py` (6 outils)

- **`agents_md_url`** — URL agents.md d'un Space Gradio.
  - Pipe: `scan_modules` · Tags: agent · Apps: aucune
- **`call_space_stub`** — Placeholder — implémentation v2.1 : parser agents.md + gradio_api/call.
  - Pipe: `scan_modules` · Tags: agent · Apps: aucune
- **`describe_space`** — Métadonnées locales + URLs d'appel (sans requête réseau si disabled).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`fetch_agents_md`** — Télécharge agents.md (opt-in cloud).
  - Pipe: `scan_modules` · Tags: agent · Apps: aucune
- **`list_recommended`** — Liste les Spaces filtrés pour Gaia.
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`mcp_sse_url`** — URL MCP SSE typique d'un Space (convention HF).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/mcp_client.py` (6 outils)

- **`get_mcp_client`** — Singleton thread-safe pour le client MCP.
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`mcp_evaluate_answer`** — Auto-évaluation via MCP.
  - Pipe: `scan_modules` · Tags: evaluation · Apps: aucune
- **`mcp_face_recognize`** — Reconnaissance faciale via MCP.
  - Pipe: `scan_modules` · Tags: face · Apps: aucune
- **`mcp_generate_response`** — Génération LLM via MCP.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`mcp_get_config`** — Récupère une config via MCP resource.
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`mcp_rag_search`** — Recherche RAG via MCP (fallback local si dispo).
  - Pipe: `scan_modules` · Tags: rag · Apps: aucune

### `modules/mount_smb.py` (6 outils)

- **`is_mounted`** — True si `target` (share UNC ou lettre) est monté (`net use`).
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`is_safe_smb_path`** — Bloque le path traversal (../) pour un chemin SMB (Trust=0).
  - Pipe: `scan_modules` · Tags: smb · Apps: aucune
- **`mount_share`** — Monte un partage SMB (`net use`). Mot de passe via prompt/coffre-fort —
  - Pipe: `scan_modules` · Tags: smb · Apps: aucune
- **`mount_smb__status`** — État du mapping SMB — offline-safe, jamais d'exposé au cloud.
  - Pipe: `scan_modules` · Tags: smb · Apps: aucune
- **`scan_smb_shares`** — Liste les partages SMB d'un hôte (`net view \\host`). Graceful offline.
  - Pipe: `scan_modules` · Tags: list, scanner, smb · Apps: aucune
- **`unmount_share`** — Démonte un partage/montage (`net use <target> /delete`). Graceful.
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune

### `modules/release_v300.py` (6 outils)

- **`bilan`** — Bilan global.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`generate_release_doc`** — Génère le document de release Markdown.
  - Pipe: `scan_modules` · Tags: markdown · Apps: aucune
- **`release_notes`** — Notes de release v3.0.0-opal.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`release_v300__get_families_summary`** — Compte les modules par famille.
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`release_v300__get_registry`** — Retourne le registre complet groupé par famille.
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`roadmap`** — Roadmap V200→V300.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/self_tuning.py` (6 outils)

- **`asdict_dotted`** — Convertit TuningRecord → dict (compat asdict).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`get_tuner`** — Singleton SelfTuner.
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`reset_tuner`** — Arrête + supprime le singleton (test).
  - Pipe: `scan_modules` · Tags: setter · Apps: aucune
- **`self_tuning__setup`** — Initialise le tuner — appelé par kernel/boot.py.
  - Pipe: `scan_modules` · Tags: setter · Apps: aucune
- **`suggest`** — API module — suggère de nouveaux params (sans appliquer).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`tune`** — API module — tune un paramètre.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/task_canvas.py` (6 outils)

- **`compress_for_context`** — Résumé injectable dans le prompt agent (carte + métadonnées).
  - Pipe: `scan_modules` · Tags: agent · Apps: aucune
- **`load_ref`** — Drill-down : charge la preuve brute offloadée.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`memory_layers`** — Cartographie L0–L3 Gaia (long terme — complète memory_store v2.2).
  - Pipe: `scan_modules` · Tags: microsoft_graph · Apps: aucune
- **`offload_result`** — Écrit la sortie brute dans refs/ et retourne le chemin relatif.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`record_action`** — Enregistre une action dans le canvas ; offload si volumineuse.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`to_mermaid`** — Génère un flowchart Mermaid compact à partir du canvas.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/wifi_force_recovery.py` (6 outils)

- **`bridge_rj45`** — Active le pont RJ45 entre PC (10.0.0.1) et Mini-PC (10.0.0.2) — Gaia mesh direct.
  - Pipe: `scan_modules` · Tags: mesh · Apps: aucune
- **`diagnose_wifi`** — Diagnostique l'état du réseau : interfaces, passerelle, ping.
  - Pipe: `scan_modules` · Tags: face, wifi · Apps: aucune
- **`flush_dns`** — Flush le cache DNS.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`force_reconnect`** — Déconnecte/reconnecte une interface réseau.
  - Pipe: `scan_modules` · Tags: face · Apps: aucune
- **`reset_tcpip`** — Reset la pile TCP/IP Windows (nécessite admin).
  - Pipe: `scan_modules` · Tags: setter · Apps: aucune
- **`set_dns`** — Configure une passerelle/DNS statique (nécessite admin sous Windows).
  - Pipe: `scan_modules` · Tags: setter · Apps: aucune

### `modules/episodic_memory.py` (5 outils)

- **`get_memory`** — Singleton EpisodicMemory.
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`query_episodes`** — API module — recherche RAG épisodique.
  - Pipe: `scan_modules` · Tags: rag · Apps: aucune
- **`record_episode`** — API module — enregistre un épisode.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`reset_memory`** — Arrête + supprime le singleton (test).
  - Pipe: `scan_modules` · Tags: setter · Apps: aucune
- **`setup`** — Initialise la mémoire épisodique — appelé par kernel/boot.py.
  - Pipe: `scan_modules` · Tags: setter · Apps: aucune

### `modules/gaia_3d.py` (5 outils)

- **`generate`** — Genere une piece 3D a partir d'un prompt texte. Retourne dict NORME.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`generate_from_image`** — Pipeline capteur → 3D (Volume 58).
  - Pipe: `scan_modules` · Tags: mesh, stl, trimesh · Apps: aucune
- **`generate_toilet_humanhead_stl`** — STL de la ToiletWithHumanHead (Volume 55).
  - Pipe: `scan_modules` · Tags: face, stl · Apps: aucune
- **`render_preview`** — Rendu d'apercu STL -> PNG (trimesh + matplotlib Agg, sans OpenGL).
  - Pipe: `scan_modules` · Tags: mesh, stl, render, trimesh · Apps: aucune
- **`trimesh_info`** — Info un mesh STL (volume, tris, watertight) — exécuté en dehors du daemon.
  - Pipe: `scan_modules` · Tags: mesh, stl, trimesh · Apps: aucune

### `modules/gaia_notify.py` (5 outils)

- **`entry_event`** — Notification entree (identification visage).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`exit_event`** — Notification sortie.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`intrusion_event`** — Notification intrusion reseau.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`mail_unread_event`** — Notification nouveaux courriels non lus (Microsoft Graph).
  - Pipe: `scan_modules` · Tags: microsoft_graph · Apps: aucune
- **`notify`** — Envoie une notif push vers l'iPhone via ntfy. Degrade silencieusement.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/github.py` (5 outils)

- **`api_search_repos`** — Recherche repos (nécessite token). NORME: gc.ok/gc.err.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`oauth_poll`** — Poll OAuth GitHub. NORME: gc.ok/gc.err.
  - Pipe: `scan_modules` · Tags: oauth, github · Apps: aucune
- **`oauth_revoke`** — Révoque token local. NORME: gc.ok/gc.err.
  - Pipe: `scan_modules` · Tags: oauth · Apps: mail
- **`oauth_start`** — Démarre OAuth GitHub device flow (QR). NORME: gc.ok/gc.err.
  - Pipe: `scan_modules` · Tags: oauth, github · Apps: aucune
- **`oauth_token`** — Retourne access_token ou None. NORME: str\|None.
  - Pipe: `scan_modules` · Tags: oauth · Apps: aucune

### `modules/github_search.py` (5 outils)

- **`analyze_local`** — Analyse legere d'un repo clonne: liste fichiers, deps detectees,
  - Pipe: `scan_modules` · Tags: detection, list · Apps: aucune
- **`clone_or_pull`** — Clone (ou pull) un repo localement. Trust=0: url validee par regex
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`parse_repo`** — Valide un lien GitHub et retourne (owner, repo) ou None.
  - Pipe: `scan_modules` · Tags: github · Apps: aucune
- **`repo_info`** — Metadonnees d'un repo (sans clone).
  - Pipe: `scan_modules` · Tags: — · Apps: github
- **`search_repos`** — Recherche publique de repos GitHub. Retourne liste de dicts ou
  - Pipe: `scan_modules` · Tags: list, github · Apps: github

### `modules/image_perf.py` (5 outils)

- **`apply_perf`** — Applique tous les leviers de perf au pipe. Point d'entrée unique.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`apply_slicing`** — Active/désactive l'attention slicing selon la VRAM disponible.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`compile_pipe`** — Applique torch.compile à l'UNet du pipe selon la politique configurée.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`image_perf__status`** — Dernier état d'accélération appliqué (pour l'UI et le bench).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`probe_backend`** — Sonde RÉELLEMENT un backend torch.compile (compile + exécute un mini-réseau).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/markitdown_ingest.py` (5 outils)

- **`available`** — True si markitdown est installé (import gracieux, mis en cache).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`ingest_markitdown`** — Convertit un document local (DOCX, PPTX, XLSX, HTML, RTF, EPUB, MSG...)
  - Pipe: `scan_modules` · Tags: markdown, docx · Apps: aucune
- **`markitdown_ingest__tool`** — Décorateur pour enregistrer une fonction comme outil Gaia.
  - Pipe: `scan_modules` · Tags: ocr, scanner, pdf · Apps: aucune
- **`read`** — Convertit un fichier en texte via markitdown. None si échec/indisponible.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`supported_extensions`** — Extensions que ce backend sait convertir (hors pdf/txt/md déjà natifs).
  - Pipe: `scan_modules` · Tags: pdf · Apps: aucune

### `modules/orca_orchestrator.py` (5 outils)

- **`fleet_status`** — List recent fleet runs.
  - Pipe: `scan_modules` · Tags: list · Apps: fleet
- **`ollama_chat_safe`** — Point d'entrée UNIQUE vers Ollama (Volume 21).
  - Pipe: `scan_modules` · Tags: ollama · Apps: aucune
- **`orca_orchestrator__status`** — Orca orchestrator status.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`orca_spawn`** — Orca fleet spawn (Autopilot)
  - Pipe: `scan_integrations` · Tags: agent, ollama · Apps: aucune
- **`spawn_fleet`** — Spawn parallel goals via agents locaux / Ollama (Autopilot loop only).
  - Pipe: `scan_modules` · Tags: agent, ollama · Apps: fleet

### `modules/personal_tracker.py` (5 outils)

- **`check_ollama`** — Vérifie que Ollama est accessible et retourne son état.
  - Pipe: `scan_modules` · Tags: ollama · Apps: aucune
- **`create_snapshot`** — Crée un snapshot de la session pour reprise automatique.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`load_session_state`** — Charge l'état de la session sauvegardée (si existe).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`restore_session`** — Tente de restaurer la dernière session sauvegardée.
  - Pipe: `scan_modules` · Tags: backup · Apps: aucune
- **`save_session_state`** — Sauvegarde l'état de la session dans session_state.json.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/product_finalize.py` (5 outils)

- **`build_native_app`** — Build l'app mobile native (wrapper PWA → APK/IPA).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`build_unified`** — Build unifié (desktop .exe + mobile + Mesh node).
  - Pipe: `scan_modules` · Tags: mesh · Apps: aucune
- **`generate_tutorials`** — Génère les tutos déploiement Mesh + sécurité (Mini-PC).
  - Pipe: `scan_modules` · Tags: mesh · Apps: aucune
- **`kiosk_mode`** — Active/désactive le mode kiosque (Trust=0 : UI publique limitée).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`release_v3`** — Prépare la release v3.0.0-opal finale.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/product_suite.py` (5 outils)

- **`api_gateway`** — Status API Gateway (V194 + V201).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`build_pwa`** — Génère la PWA unifiée (HTML/JS offline).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`build_version`** — Build versionné (V296).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`generate_docs`** — Génère la documentation utilisateur (V233).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`product_suite__release_v3`** — Prépare la release v3.0.0-opal.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/rag_docs.py` (5 outils)

- **`docs_query`** — Retourne les 'top_k' chunks les plus pertinents pour 'q'.
  - Pipe: `scan_modules` · Tags: qdrant, ollama · Apps: files, knowledge
- **`index_docs`** — Indexe tous les documents de 'docs_dir' (defaut : gc.path('docs')).
  - Pipe: `scan_modules` · Tags: — · Apps: files, knowledge
- **`index_sources`** — V121 (RAG multi-sources) : indexe plusieurs répertoires et fusionne.
  - Pipe: `scan_modules` · Tags: list, rag · Apps: aucune
- **`ingest_capture`** — V122 (RAG capture temps-réel) : indexe UN fichier capturé à la volée.
  - Pipe: `scan_modules` · Tags: pdf, docx, rag, ollama · Apps: aucune
- **`rag_docs__query`** — Alias rétrocompat — préférer docs_query (évite collision image_rag.query).
  - Pipe: `scan_modules` · Tags: rag · Apps: aucune

### `modules/settings_hub.py` (5 outils)

- **`get_accounts`** — Liste les comptes configurés (sans secret).
  - Pipe: `scan_modules` · Tags: list, getter · Apps: aucune
- **`get_network_status`** — Statut réseau Mesh (nodes + scan).
  - Pipe: `scan_modules` · Tags: getter, scanner, mesh · Apps: aucune
- **`get_security_status`** — Statut sécurité (2FA, Trust Guard).
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`get_ui_settings`** — Paramètres UI (thème, langue).
  - Pipe: `scan_modules` · Tags: getter, setter · Apps: aucune
- **`sync_account`** — Synchronise un compte (agenda/contacts via V225/V227).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/skills.py` (5 outils)

- **`skills_get`** — Charger une skill SKILL.md par nom
  - Pipe: `scan_skills` · Tags: getter, skill · Apps: skills
- **`skills_list`** — Lister les skills Agent Skills / legacy
  - Pipe: `scan_skills` · Tags: list, skill · Apps: skills
- **`skills_match`** — Matcher une intention vers des skills (description)
  - Pipe: `scan_skills` · Tags: skill, agent · Apps: skills
- **`skills_registry_status`** — Registre skills Gaia natif
  - Pipe: `scan_skills` · Tags: skill · Apps: aucune
- **`skills_status`** — Statut du catalogue skills local
  - Pipe: `scan_skills` · Tags: skill · Apps: aucune

### `modules/worldmonitor_feed.py` (5 outils)

- **`brief`** — Return an intelligence brief (real RSS if backend=real, else SIM cache).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`cache_status`** — List cached brief files.
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`list_categories`** — List available brief categories.
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`worldmonitor_brief`** — WorldMonitor brief SIM
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`worldmonitor_feed__status`** — WorldMonitor feed status.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/ble_scan.py` (4 outils)

- **`enable_disable_adapter`** — Active/désactive l'adaptateur Bluetooth.
  - Pipe: `scan_modules` · Tags: bluetooth · Apps: aucune
- **`force_unpair`** — Retire un appairage BLE (Trust=0 : confirmation requise).
  - Pipe: `scan_modules` · Tags: rag · Apps: aucune
- **`pair_device`** — Appaire un device BLE (Trust=0 : confirmation requise).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`scan_ble`** — Découvre les périphériques BLE à portée.
  - Pipe: `scan_modules` · Tags: scanner, bluetooth · Apps: aucune

### `modules/code_reviewer.py` (4 outils)

- **`apply_fixed_code`** — Applique le code corrige sur disque (ecriture directe).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`review_code`** — Relit et corrige un fichier source du projet via le correcteur configure.
  - Pipe: `scan_modules` · Tags: router · Apps: aucune
- **`review_file`** — Relit et corrige un fichier source via le modele configure (mode reflexion haut).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`tool`** — Décorateur pour enregistrer une fonction comme outil Gaia.
  - Pipe: `scan_modules` · Tags: ocr, scanner, pdf · Apps: aucune

### `modules/frigate_bridge.py` (4 outils)

- **`get_events`** — Derniers événements de détection Frigate (/api/events).
  - Pipe: `scan_modules` · Tags: frigate, getter · Apps: aucune
- **`latest_snapshot`** — Récupère la dernière frame d'une caméra (snapshot PNG).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`list_cameras`** — Liste les caméras déclarées dans Frigate (/api/config).
  - Pipe: `scan_modules` · Tags: camera, frigate, list · Apps: vision
- **`publish_detections`** — Récupère les détections Frigate et les publie sur creations_bus.
  - Pipe: `scan_modules` · Tags: frigate, detection · Apps: aucune

### `modules/image_quality.py` (4 outils)

- **`apply_preset`** — Retourne (steps, guidance) effectifs selon le preset demandé.
  - Pipe: `scan_modules` · Tags: setter · Apps: aucune
- **`enrich_prompt`** — Enrichit un prompt court via le LLM local (Ollama). Gracieux.
  - Pipe: `scan_modules` · Tags: ollama · Apps: aucune
- **`to_prompt`** — Assemble le prompt final (positif + neg) consommé par image_gen.generate().
  - Pipe: `scan_modules` · Tags: setter, render, ollama · Apps: aucune
- **`variante_seed`** — Retourne un nouveau seed pour une variante (même prompt, seed différent).
  - Pipe: `scan_modules` · Tags: setter · Apps: aucune

### `modules/learning_resources.py` (4 outils)

- **`find_course`** — Trouve des cours CS en video gratuits (MIT/Harvard/Stanford/Berkeley/CMU...).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`get_volume`** — Retourne une feuille de route d'apprentissage (volume 1-5) avec cours reel.
  - Pipe: `scan_modules` · Tags: list, getter · Apps: aucune
- **`learning_resources__tool`** — Décorateur pour enregistrer une fonction comme outil Gaia.
  - Pipe: `scan_modules` · Tags: ocr, scanner, pdf · Apps: aucune
- **`list_course_domains`** — Liste les 26 domaines disponibles dans le catalogue de cours video CS.
  - Pipe: `scan_modules` · Tags: list · Apps: aucune

### `modules/multi_llm_orchestrator.py` (4 outils)

- **`available_models`** — Liste les modèles disponibles sur chaque nœud (cache 15s).
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`list_profiles`** — Liste les profils de complexité configurables.
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`orchestrator_status`** — Retourne l'état du réseau de modèles.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`route_query`** — Point d'entrée unique pour Gaia : route une query vers le bon modèle.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/oauth_qr.py` (4 outils)

- **`generate_qr_png`** — Génère un QR code PNG (Trust=0 : local, aucune donnée envoyée).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`is_configured`** — Trust=0 : vérifie si un client_id est configuré pour le provider.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`poll_token`** — Interroge le token endpoint (Trust=0 : token chiffré via gaia_secrets).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`request_device_code`** — Demande un device-code au provider OAuth2.
  - Pipe: `scan_modules` · Tags: oauth · Apps: aucune

### `modules/omniroute_local.py` (4 outils)

- **`health`** — Gateway health (local only).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`list_routes`** — List offline routes (no cloud providers).
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`omniroute`** — OmniRoute local route
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`route`** — Route a chat prompt via proxy_manager / gaia_common (offline).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/proxy_manager.py` (4 outils)

- **`apply_to_env`** — Retourne un dict d'env (http_proxy/https_proxy) à fusionner pour `url`.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`proxy_for`** — Retourne l'URL du proxy à utiliser pour `url`, ou None (direct).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`proxy_manager__status`** — État courant de la gestion proxy.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`update_proxy_config`** — Met à jour la config proxy à la volée (runtime).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/usb_programmer.py` (4 outils)

- **`flash_firmware`** — Flashe un microcontrôleur (Trust=0 : confirmation requise).
  - Pipe: `scan_modules` · Tags: — · Apps: connection_hub
- **`list_usb`** — Liste les périphériques USB connectés.
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`mount_smb`** — Monte un partage SMB (Trust=0 : secret via gaia_secrets, jamais en clair).
  - Pipe: `scan_modules` · Tags: smb · Apps: aucune
- **`pair_usb`** — Appaire un périphérique USB (HID/serial).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/vision_3d.py` (4 outils)

- **`capture_frame`** — Capture une frame (Frigate RTSP :8554/usb ou webcam 0).
  - Pipe: `scan_modules` · Tags: frigate, camera · Apps: aucune
- **`detect_objects`** — Détecte objets/visages dans la frame (simulé ou réel via vision_engine).
  - Pipe: `scan_modules` · Tags: detection · Apps: aucune
- **`generate_3d_points`** — Convertit les bbox 2D en points 3D (projection simplifiée).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`render_scene`** — Rend la scène 3D complète (capture + détection + points 3D).
  - Pipe: `scan_modules` · Tags: render · Apps: aucune

### `modules/agent_loop.py` (3 outils)

- **`get_agent_loop`** — Retourne l'instance active de la boucle d'agent, ou en crée une nouvelle si nécessaire.
  - Pipe: `scan_modules` · Tags: getter, agent · Apps: aucune
- **`start_autonomy_thread`** — Démarre le thread de boucle d'autonomie en arrière-plan.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`stop_autonomy_thread`** — Arrête le thread d'autonomie.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/backup_mobile.py` (3 outils)

- **`create_backup`** — Crée un backup chiffré des données mobiles.
  - Pipe: `scan_modules` · Tags: backup · Apps: aucune
- **`list_backups`** — Liste les backups disponibles.
  - Pipe: `scan_modules` · Tags: list, backup · Apps: aucune
- **`restore_backup`** — Restaure un backup (déchiffre). Trust=0 : vérifie le hash.
  - Pipe: `scan_modules` · Tags: backup · Apps: aucune

### `modules/dashboard_families.py` (3 outils)

- **`get_blocked_features`** — Liste les fonctionnalités bloquantes (annotations GA-IA).
  - Pipe: `scan_modules` · Tags: list, getter · Apps: aucune
- **`get_families`** — Retourne la structure des familles (pour l'UI).
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`launch_app`** — Lance une app par famille (Trust=0 : import dynamique + appel status).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/dspy_pipeline.py` (3 outils) — *DSPy (prompts structurés agent)*

- **`bootstrap_fewshot`** — BootstrapFewShot (DSPy 2.x) sur données LOCALES uniquement.
  - Pipe: `scan_modules` · Tags: list, setter · Apps: aucune
- **`get_lm`** — Retourne un dspy.LM pointant sur Ollama local (lazy, singleton).
  - Pipe: `scan_modules` · Tags: getter, ollama · Apps: aucune
- **`get_signature`** — Retourne la Signature DSPy v2 (lazy : dspy requis seulement ici).
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune

### `modules/gaia_dreams.py` (3 outils)

- **`dream_all`** — Historique des reves (plus recents d'abord).
  - Pipe: `scan_modules` · Tags: dream · Apps: dreams
- **`dream_cycle`** — Genere un reve de Gaia a partir de ses souvenirs. Retourne le dict reve.
  - Pipe: `scan_modules` · Tags: dream · Apps: dreams
- **`dream_last`** — Retourne le dernier reve (ou None).
  - Pipe: `scan_modules` · Tags: dream · Apps: dreams

### `modules/home_model.py` (3 outils)

- **`answer`** — Réponse courte en français, ton Gaia (prompt entraînement V131).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`home_model__generate`** — Génère du texte avec le modèle maison. Charge au premier appel.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`load`** — Charge le modèle fusionné (base + adaptateur LoRA). Idempotent.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/image_gen.py` (3 outils)

- **`image_gen__generate`** — Genere une image depuis un prompt libre. Supporte txt2img ET img2img.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`list_images`** — Liste les images generees (plus recentes d'abord).
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`set_custom_output_dir`** — Définit un dossier de sortie personnalisé pour les images générées.
  - Pipe: `scan_modules` · Tags: setter · Apps: aucune

### `modules/litellm_pipeline.py` (3 outils) — *LiteLLM (routage multi-modèles)*

- **`chat`** — Chat unifié via LiteLLM (Ollama local). Fallback ollama_chat.
  - Pipe: `scan_modules` · Tags: ollama · Apps: aucune
- **`chat_on`** — Route la requête vers l'Ollama du nœud cible (IP via node registry).
  - Pipe: `scan_modules` · Tags: qdrant, ollama · Apps: aucune
- **`complete`** — Helper rapide prompt->reponse.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/mobile_sync.py` (3 outils)

- **`sync_all`** — Synchronise présence + documents + agenda/contacts (V225).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`sync_documents`** — Synchro delta des documents mobiles (vers GAIA_BASE/mobile).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`sync_presence`** — Détecte la présence de l'iPhone sur le Mesh (via ntfy ou ping).
  - Pipe: `scan_modules` · Tags: mesh · Apps: aucune

### `modules/notifications.py` (3 outils)

- **`notifications__notify`** — Notifie via tous les canaux disponibles (ntfy + WS locale + log).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`send_ntfy`** — Envoie une notification ntfy.sh (si topic configuré).
  - Pipe: `scan_modules` · Tags: messaging · Apps: aucune
- **`send_ws_local`** — Envoie une notification WebSocket locale (Mesh 10.0.0.x).
  - Pipe: `scan_modules` · Tags: messaging, mesh · Apps: aucune

### `modules/outlines_pipeline.py` (3 outils) — *Outlines (génération contrainte)*

- **`choice_generate`** — Force la sortie à l'une des `choices` (classification contrainte).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`route_nl`** — Route du langage naturel vers une app Gaia (structuré via Outlines).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`structured_generate`** — Génère un objet JSON strictement conforme au `schema` (Outlines).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/sync_agenda.py` (3 outils)

- **`calendar_events`** — Récupère les événements du calendrier (Outlook COM → PowerShell fallback).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`contacts`** — Récupère les contacts (Outlook COM → Windows .contact fallback).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`sync`** — Synchronise agenda + contacts + audit (Trust=0 : local only).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/voice_assistant.py` (3 outils)

- **`converse`** — Conversation vocale : route vers Gaia (multi_llm_orchestrator V201).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`synthesize`** — Synthétise du texte en audio (TTS local).
  - Pipe: `scan_modules` · Tags: tts · Apps: aucune
- **`transcribe`** — Transcrit un fichier audio en texte (STT local).
  - Pipe: `scan_modules` · Tags: stt · Apps: aucune

### `core/autopilot.py` (2 outils)

- **`autopilot_enqueue`** — Enqueue goal Autopilot
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`autopilot_status`** — Statut Autopilot
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune

### `kernel/gaia_apps_manifest (manifest)` (2 outils)

- **`gaia_apps_manifest_status`** — Manifest unifié 21 apps — alignement registry/stack HF
  - Pipe: `scan_gaia_manifest` · Tags: — · Apps: aucune
- **`gaia_reorg_audit`** — Audit réorg agents — manifest + ponts agent_loop
  - Pipe: `scan_gaia_manifest` · Tags: agent · Apps: aucune

### `kernel/node.py` (2 outils)

- **`nodes_healthcheck`** — Vérifier la santé des nœuds
  - Pipe: `scan_kernel` · Tags: — · Apps: aucune
- **`nodes_list`** — Lister les nœuds du cluster
  - Pipe: `scan_kernel` · Tags: list · Apps: aucune

### `modules/api_security.py` (2 outils)

- **`is_gaia_path`** — True si 'path' (deja resolu) reste sous GAIA_ROOT.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`resolve_gaia_file`** — Retourne le chemin absolu securise sous gc.cfg("base", str(gc.GAIA_BASE)"), ou None si blocage.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/backup_integrity.py` (2 outils)

- **`backup`** — Sauvegarde une liste de dossiers sources vers `dest` avec manifest.
  - Pipe: `scan_modules` · Tags: face, list, backup · Apps: aucune
- **`verify_backup`** — Vérifie l'intégrité d'une sauvegarde en recalculant les hash SHA256.
  - Pipe: `scan_modules` · Tags: backup · Apps: aucune

### `modules/calendar_store.py` (2 outils)

- **`month_grid`** — Grille 6×7 pour affichage calendrier (lundi = première colonne).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`upsert_from_google`** — Fusionne un événement Google Calendar dans le stockage local.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/crawl4ai_store.py` (2 outils)

- **`crawl_and_index`** — Crawl une liste d'URLs et indexe le contenu dans Qdrant.
  - Pipe: `scan_modules` · Tags: list, qdrant · Apps: aucune
- **`crawl_sync`** — Version synchrone (asyncio.run) pour usage hors boucle event.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/face_config.py` (2 outils)

- **`is_recommended_applied`** — True si le seuil utilise dans face_engine correspond a la recommandation.
  - Pipe: `scan_modules` · Tags: face · Apps: aucune
- **`recommended_threshold`** — Retourne le seuil de similarite recommande (0.60, valide par T12).
  - Pipe: `scan_modules` · Tags: — · Apps: vision

### `modules/family_report.py` (2 outils)

- **`generate_report`** — Génère le rapport complet par famille.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`to_markdown`** — Convertit le rapport en Markdown (tableau complet).
  - Pipe: `scan_modules` · Tags: markdown · Apps: aucune

### `modules/files.py` (2 outils)

- **`delete`** — Supprime un fichier/dossier (relatif a gc.cfg('base')). Retourne le succès.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`gaia_vault_shortcuts`** — Raccourcis vers les dossiers Gaia-Vault (résolus via config, pas en dur).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/gaia_offload.py` (2 outils)

- **`gaia_offload__status`** — État des backends Ollama découverts via le registry (NORME).
  - Pipe: `scan_modules` · Tags: ollama · Apps: aucune
- **`select_backend`** — Retourne l'URL Ollama du nœud choisi, ou None si aucun Ollama en ligne.
  - Pipe: `scan_modules` · Tags: ollama · Apps: aucune

### `modules/gaia_sim.py` (2 outils)

- **`eval_model_direct`** — Appel Ollama direct (controle du modele) pour comparer la fiabilite.
  - Pipe: `scan_modules` · Tags: evaluation, ollama · Apps: aucune
- **`sim_user_journey`** — Simule un parcours : agenda add/del, reseau scan, chat, email, oauth.
  - Pipe: `scan_modules` · Tags: scanner, oauth, email · Apps: aucune

### `modules/gaia_standardizer.py` (2 outils)

- **`standardize_file`** — Standardise un fichier Python.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`standardize_project`** — Standardise tout le projet.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/google_calendar.py` (2 outils)

- **`pull_events`** — Télécharge les événements Google et les fusionne localement.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`push_event`** — Crée ou met à jour un événement local sur Google Calendar.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/image_rag.py` (2 outils)

- **`index_photos`** — Indexe toutes les images de 'photos_dir' via vision gemma4.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`query`** — Requete les photos dont la description matche 'q'.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/instructor_pipeline.py` (2 outils) — *Instructor (sorties typées Pydantic)*

- **`extract`** — Extrait un objet typé (Pydantic/dataclass) depuis `prompt` via Instructor.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`patch_litellm`** — Patche litellm.global_httpx_client pour activer Instructor globalement.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/lora_finetune.py` (2 outils)

- **`evaluate_perplexity`** — Perplexité moyenne sur un jeu de textes (critère V131 : ↓ vs base).
  - Pipe: `scan_modules` · Tags: evaluation · Apps: aucune
- **`train`** — Pipeline LoRA complet. Retourne {ok, ppl_base, ppl_lora, delta, path}.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/network_force_recovery.py` (2 outils)

- **`recover_bt_action`** — Tente de réparer un échec BT forcé (pair/connect/sync/disconnect).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`recover_wifi_connect`** — Tente de réparer un échec wifi_connect(force=True).
  - Pipe: `scan_modules` · Tags: wifi · Apps: aucune

### `modules/prompt_contract.py` (2 outils)

- **`create_contract`** — Factory pour créer un contrat.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`register_default_contracts`** — Enregistre les contrats par défaut (Juge, Avocat, Évaluateur, Vision, RAG, Créatif).
  - Pipe: `scan_modules` · Tags: rag · Apps: aucune

### `modules/qdrant_index.py` (2 outils) — *Qdrant RAG vectoriel*

- **`search`** — Recherche sémantique dans Qdrant.
  - Pipe: `scan_modules` · Tags: rag, qdrant · Apps: aucune
- **`upsert`** — Pousse des chunks (avec embeddings) dans Qdrant.
  - Pipe: `scan_modules` · Tags: qdrant · Apps: aucune

### `modules/registry_v300.py` (2 outils)

- **`get_families_summary`** — Compte les modules par famille.
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`get_registry`** — Retourne le registre complet groupé par famille.
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune

### `modules/sandbox.py` (2 outils)

- **`run_isolated`** — Exécute `args` (liste, PAS une chaîne shell) dans le jail.
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`sandbox__status`** — État du sandbox — offline-safe.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/smart_agenda.py` (2 outils)

- **`overview`** — Etat intelligent de l'agenda : prochain RDV, conflits, dus.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`suggest_slot`** — Ajoute + renvoie l'overview. Reutilise M4.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/usb_watch.py` (2 outils)

- **`detect_changes`** — Compare un etat precedent avec le scan actuel (sur instance_id PnP).
  - Pipe: `scan_modules` · Tags: detection, scanner · Apps: aucune
- **`scan`** — Scan complet : cameras PnP + cameras ouvertes (devices.py).
  - Pipe: `scan_modules` · Tags: camera, scanner · Apps: connection_hub

### `modules/voice_engine.py` (2 outils)

- **`apply_feedback`** — Ajuste la voix selon un retour utilisateur. Retourne un message ou None.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`speak`** — Lit le texte a voix haute via Piper (offline, module Python).
  - Pipe: `scan_modules` · Tags: — · Apps: voice

### `core/integrations_registry.py` (1 outils)

- **`integrations_status`** — Statut des 10 intégrations
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune

### `kernel/audit.py` (1 outils)

- **`gaialyzer`** — Auditer la structure du projet (9 invariants)
  - Pipe: `scan_kernel` · Tags: — · Apps: aucune

### `kernel/eventbus.py` (1 outils)

- **`eventbus_history`** — Consulter l'historique des événements
  - Pipe: `scan_kernel` · Tags: — · Apps: aucune

### `kernel/router.py` (1 outils)

- **`router_dispatch`** — Dispatcher une intention vers la bonne route
  - Pipe: `scan_kernel` · Tags: router · Apps: aucune

### `kernel/scaffolder.py` (1 outils)

- **`scaffold_module`** — Créer un nouveau module depuis un template
  - Pipe: `scan_kernel` · Tags: — · Apps: aucune

### `kernel/vault.py` (1 outils)

- **`vault_query`** — Interroger le vault de connaissance
  - Pipe: `scan_kernel` · Tags: — · Apps: aucune

### `modules/account_sync.py` (1 outils)

- **`sync_metadata`** — Déclenche une sync métadonnées (état comptes + pull calendrier si Google).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/alerts.py` (1 outils)

- **`evaluate`** — Evalue les regles actives. Retourne la liste des nouvelles alertes creees.
  - Pipe: `scan_modules` · Tags: list, evaluation · Apps: aucune

### `modules/boot_splash.py` (1 outils)

- **`start_boot_splash`** — Démarre le splash dans un process enfant Qt autonome.
  - Pipe: `scan_modules` · Tags: setter · Apps: aucune

### `modules/code_review_supervisor.py` (1 outils)

- **`scan_py`** — Liste tous les .py du projet (hors excludes).
  - Pipe: `scan_modules` · Tags: list, scanner · Apps: aucune

### `modules/gaia_coder.py` (1 outils)

- **`gen_code`** — Genere du code Python. Si validate=True, verifie la compilation.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/gaia_dreams_image.py` (1 outils)

- **`illustrate`** — Genere une image illustrant le texte (reve). Retourne dict NORME.
  - Pipe: `scan_modules` · Tags: — · Apps: dreams

### `modules/gaia_mesh.py` (1 outils)

- **`load_nodes`** — Charge la liste des noeuds depuis nodes.json (local ou cle).
  - Pipe: `scan_modules` · Tags: list · Apps: aucune

### `modules/hardware_diag.py` (1 outils)

- **`diagnose`** — Renvoie un diagnostic matériel complet sous forme de dict.
  - Pipe: `scan_modules` · Tags: — · Apps: health

### `modules/mobile_gateway.py` (1 outils)

- **`start`** — Démarre la passerelle mobile (idempotent). Retourne {ok, port, url}.
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/public_api_v2.py` (1 outils)

- **`handle`** — Route une requête API v2. Retourne (status_code, body_json).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/telemetry.py` (1 outils)

- **`get_telemetry_endpoints`** — Ajoute les endpoints /api/telemetry/* à l'app FastAPI.
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune

### `modules/vision_engine.py` (1 outils)

- **`vision_analyze_image`** — Pipeline visuel image -> analyse (Volume 62).
  - Pipe: `scan_modules` · Tags: ollama · Apps: aucune

### `modules/web_monitor.py` (1 outils)

- **`dashboard_html`** — Page HTML autonome (JS inline, aucune dépendance externe).
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

## Notes

- **Apps UI** : panneaux PyQt6 dans `apps/*/panel.py` utilisant `BaseAppPanel.call_tool()`.
- **Alias** : `scan_integrations` expose un nom stable (ex. `unreal_status`) vers `modules.unreal_bridge.unreal_status`.
- Outils sans app dédiée restent accessibles via Terminal (`apps/terminal`) ou le chat Ga-ia.
- Aligner le registre : `python tools/export_registry.py` puis régénérer ce document.
