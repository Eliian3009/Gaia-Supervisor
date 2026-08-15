# OUTILS-ET-PIPES — Gaia-Supervisor

Inventaire complet depuis `main` · **461** outils · hash `df7f969bc2701285`

Pour chaque outil : **direction du flux**, **entrée**, **sortie**, emplacement, pipe d'enregistrement,
pipeline LLM le cas échéant, et apps UI qui l'appellent via `call_tool()`.

Régénérer : `python scripts/generate_outils_pipes.py`

## Schéma global du pipe runtime

```mermaid
flowchart LR
  subgraph entree [Entrée]
    A[App PyQt6 / Chat / Terminal]
    K["call_tool(nom, **kwargs)"]
  end
  subgraph noyau [ToolRegistry]
    R[get / call]
    P{Pipe}
  end
  subgraph execution [Exécution]
    M["modules/*.py :: fn(**kwargs)"]
    AL[scan_integrations alias]
  end
  subgraph sortie [Sortie]
    O["{ok: bool, result?, error?}"]
    U[UI preview / statusBar]
  end
  A --> K --> R --> P
  P -->|scan_modules| M
  P -->|scan_integrations| AL --> M
  M --> O --> U
```

**Convention sortie** : toute réponse UI passe par `{ok: true, result: …}` ou `{ok: false, error: …}`
(norme `CONVENTIONS.md`, méthode `Tool.call()` dans `kernel/tool.py`).

## Pipes d'enregistrement (boot → registre)

| Pipe | Direction | Entrée du pipe | Sortie du pipe |
|---|---|---|---|
| `scan_modules` | boot → `modules/*.py` → registre | fonctions publiques `@tool` / exportées | entrée `Tool` dans `_tools` |
| `scan_kernel` | boot → `kernel/*.py` → registre | stubs noyau déclarés | entrée `Tool` (catégorie kernel) |
| `scan_skills` | boot → `modules/skills.py` → registre | skills agent | entrée `Tool` (catégorie skills) |
| `scan_gaia_manifest` | boot → manifest → registre | apps manifest | entrée `Tool` (catégorie system) |
| `scan_integrations` | boot → alias → module cible → registre | nom alias (`unreal_status`…) | pointe vers `modules.*::fn` |

## Pipelines LLM — direction entrée → sortie

| Module | Pipeline | Entrée | Sortie |
|---|---|---|---|
| `modules/dspy_pipeline.py` | DSPy (prompts structurés agent) | prompt · contexte agent | réponse structurée DSPy |
| `modules/dspy_pipelines.py` | DSPy (variante pipelines) | prompt · module DSPy | réponse pipeline |
| `modules/instructor_pipeline.py` | Instructor (sorties typées Pydantic) | prompt · schema Pydantic | objet typé validé |
| `modules/litellm_pipeline.py` | LiteLLM (routage multi-modèles) | messages[] · prompt · model? | texte LLM (str) |
| `modules/litellm_router.py` | LiteLLM router (squelette v2) | route_key · messages | backend LLM sélectionné |
| `modules/outlines_pipeline.py` | Outlines (génération contrainte) | prompt · grammaire JSON/regex | texte contraint |
| `modules/qdrant_index.py` | Qdrant RAG vectoriel | query str · limit | vecteurs + scores |

## Index par catégorie

### 3d (18)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `bridge_rj45` | `Terminal/Chat` → ToolRegistry → `bridge_rj45(`pc_ip`?, `minipc_ip`?)` → UI | `pc_ip`?, `minipc_ip`? | `{ok: bool, result?: any, error?: str}` | `modules/wifi_force_recovery.py` | `scan_modules` | — |
| `build_unified` | `Terminal/Chat` → ToolRegistry → `build_unified(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/product_finalize.py` | `scan_modules` | — |
| `capture_frame` | `Terminal/Chat` → ToolRegistry → `capture_frame(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/vision_3d.py` | `scan_modules` | — |
| `detect_objects` | `Terminal/Chat` → ToolRegistry → `detect_objects(`frame_id`?)` → UI | `frame_id`? | `{ok: bool, result?: any, error?: str}` | `modules/vision_3d.py` | `scan_modules` | — |
| `generate` | `Terminal/Chat` → ToolRegistry → `generate(`prompt`:string, `name`?, `model`?)` → UI | `prompt`:string, `name`?, `model`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_3d.py` | `scan_modules` | — |
| `generate_3d_points` | `Terminal/Chat` → ToolRegistry → `generate_3d_points(`objects`:object)` → UI | `objects`:object | `{ok: bool, result?: any, error?: str}` | `modules/vision_3d.py` | `scan_modules` | — |
| `generate_from_image` | `Terminal/Chat` → ToolRegistry → `generate_from_image(`image_path`:string, `name`?, `use_midas…)` → UI | `image_path`:string, `name`?, `use_midas`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_3d.py` | `scan_modules` | — |
| `generate_toilet_humanhead_stl` | `Terminal/Chat` → ToolRegistry → `generate_toilet_humanhead_stl(`name`?)` → UI | `name`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_3d.py` | `scan_modules` | — |
| `generate_tutorials` | `Terminal/Chat` → ToolRegistry → `generate_tutorials(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/product_finalize.py` | `scan_modules` | — |
| `get_network_status` | `Terminal/Chat` → ToolRegistry → `get_network_status(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/settings_hub.py` | `scan_modules` | — |
| `hf_mesh_3d` | `Terminal/Chat` → ToolRegistry → `hf_mesh_3d(`kwargs`:string, `image_path`?)` → UI | `kwargs`:string, `image_path`? | `{ok: bool, result?: any, error?: str}` | `modules/hf_spaces_tools.py` | `scan_modules` | — |
| `load_nodes` | `Terminal/Chat` → ToolRegistry → `load_nodes(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/gaia_mesh.py` | `scan_modules` | — |
| `render_preview` | `Terminal/Chat` → ToolRegistry → `render_preview(`stl_path`:string, `out_png`?)` → UI | `stl_path`:string, `out_png`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_3d.py` | `scan_modules` | — |
| `render_scene` | `Terminal/Chat` → ToolRegistry → `render_scene(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/vision_3d.py` | `scan_modules` | — |
| `send_ws_local` | `Terminal/Chat` → ToolRegistry → `send_ws_local(`target_ip`:string, `port`:integer, `pay…)` → UI | `target_ip`:string, `port`:integer, `payload`:object | `{ok: bool, result?: any, error?: str}` | `modules/notifications.py` | `scan_modules` | — |
| `sync_presence` | `Terminal/Chat` → ToolRegistry → `sync_presence(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/mobile_sync.py` | `scan_modules` | — |
| `to_prompt` | `Terminal/Chat` → ToolRegistry → `to_prompt(`text`:string, `preset`?, `enrich`?, `ne…)` → UI | `text`:string, `preset`?, `enrich`?, `neg`?, `seed`? | `{ok: bool, result?: any, error?: str}` | `modules/image_quality.py` | `scan_modules` | — |
| `trimesh_info` | `Terminal/Chat` → ToolRegistry → `trimesh_info(`stl_path`:string)` → UI | `stl_path`:string | `{ok: bool, result?: any, error?: str}` | `modules/gaia_3d.py` | `scan_modules` | — |

### agent (23)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `actions_to_messages` | `Terminal/Chat` → ToolRegistry → `actions_to_messages(`actions`:string, `goal`?, `reasoning`?,…)` → UI | `actions`:string, `goal`?, `reasoning`?, `model`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_trace_export.py` | `scan_modules` | — |
| `agenda_add` | `Terminal/Chat` → ToolRegistry → `agenda_add(`texte`:string, `heure`?, `categorie`?, …)` → UI | `texte`:string, `heure`?, `categorie`?, `priorite`?, `rappel`? | `{ok: bool, result?: any, error?: str}` | `modules/daily_agent.py` | `scan_modules` | — |
| `agenda_dedup` | `Terminal/Chat` → ToolRegistry → `agenda_dedup(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/daily_agent.py` | `scan_modules` | — |
| `agenda_del` | `Terminal/Chat` → ToolRegistry → `agenda_del(`item_id`:string)` → UI | `item_id`:string | `{ok: bool, result?: any, error?: str}` | `modules/daily_agent.py` | `scan_modules` | — |
| `agenda_due_now` | `Terminal/Chat` → ToolRegistry → `agenda_due_now(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/daily_agent.py` | `scan_modules` | — |
| `agenda_list` | `Terminal/Chat` → ToolRegistry → `agenda_list(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/daily_agent.py` | `scan_modules` | — |
| `agenda_toggle` | `Terminal/Chat` → ToolRegistry → `agenda_toggle(`item_id`:string)` → UI | `item_id`:string | `{ok: bool, result?: any, error?: str}` | `modules/daily_agent.py` | `scan_modules` | — |
| `agenda_update` | `Terminal/Chat` → ToolRegistry → `agenda_update(`item_id`:string, `texte`?, `heure`?, `c…)` → UI | `item_id`:string, `texte`?, `heure`?, `categorie`?, `priorite`? | `{ok: bool, result?: any, error?: str}` | `modules/daily_agent.py` | `scan_modules` | — |
| `agents_md_url` | `Terminal/Chat` → ToolRegistry → `agents_md_url(`space_id`:string)` → UI | `space_id`:string | `{ok: bool, result?: any, error?: str}` | `modules/hf_spaces_bridge.py` | `scan_modules` | — |
| `call_space_stub` | `Terminal/Chat` → ToolRegistry → `call_space_stub(`space_id`:string, `kwargs`:string, `end…)` → UI | `space_id`:string, `kwargs`:string, `endpoint`? | `{ok: bool, result?: any, error?: str}` | `modules/hf_spaces_bridge.py` | `scan_modules` | — |
| `compress_for_context` | `Terminal/Chat` → ToolRegistry → `compress_for_context(`session_id`:string)` → UI | `session_id`:string | `{ok: bool, result?: any, error?: str}` | `modules/task_canvas.py` | `scan_modules` | — |
| `eval_model_direct` | `Terminal/Chat` → ToolRegistry → `eval_model_direct(`model`:string, `protocol`:string, `time…)` → UI | `model`:string, `protocol`:string, `timeout`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_sim.py` | `scan_modules` | — |
| `evaluate` | `Terminal/Chat` → ToolRegistry → `evaluate(`presence_events`?, `last_recognition`?,…)` → UI | `presence_events`?, `last_recognition`?, `usb_added`? | `{ok: bool, result?: any, error?: str}` | `modules/alerts.py` | `scan_modules` | — |
| `evaluate_answer` | `Terminal/Chat` → ToolRegistry → `evaluate_answer(`question`:string, `answer`:string)` → UI | `question`:string, `answer`:string | `{ok: bool, result?: any, error?: str}` | `modules/mcp_server.py` | `scan_modules` | — |
| `evaluate_perplexity` | `Terminal/Chat` → ToolRegistry → `evaluate_perplexity(`model`:string, `tokenizer`:string, `tex…)` → UI | `model`:string, `tokenizer`:string, `texts`:object, `device`:string | `{ok: bool, result?: any, error?: str}` | `modules/lora_finetune.py` | `scan_modules` | — |
| `export_cycle_result` | `Terminal/Chat` → ToolRegistry → `export_cycle_result(`result`:object, `session_id`?, `model`?)` → UI | `result`:object, `session_id`?, `model`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_trace_export.py` | `scan_modules` | — |
| `fetch_agents_md` | `Terminal/Chat` → ToolRegistry → `fetch_agents_md(`space_id`:string, `timeout`?)` → UI | `space_id`:string, `timeout`? | `{ok: bool, result?: any, error?: str}` | `modules/hf_spaces_bridge.py` | `scan_modules` | — |
| `get_agent_loop` | `Terminal/Chat` → ToolRegistry → `get_agent_loop(`role`?, `mcp_url`?)` → UI | `role`?, `mcp_url`? | `{ok: bool, result?: any, error?: str}` | `modules/agent_loop.py` | `scan_modules` | — |
| `log_presence` | `Terminal/Chat` → ToolRegistry → `log_presence(`name`:string, `event`:string, `ts`?)` → UI | `name`:string, `event`:string, `ts`? | `{ok: bool, result?: any, error?: str}` | `modules/daily_agent.py` | `scan_modules` | — |
| `mcp_evaluate_answer` | `Terminal/Chat` → ToolRegistry → `mcp_evaluate_answer(`question`:string, `answer`:string)` → UI | `question`:string, `answer`:string | `{ok: bool, result?: any, error?: str}` | `modules/mcp_client.py` | `scan_modules` | — |
| `spawn_fleet` | `apps/fleet` → ToolRegistry → `spawn_fleet(`goals`?, `max_workers`?)` → UI | `goals`?, `max_workers`? | `{ok: bool, result?: any, error?: str}` | `modules/orca_orchestrator.py` | `scan_modules` | fleet |
| `start_autonomy_thread` | `Terminal/Chat` → ToolRegistry → `start_autonomy_thread(`role`?, `mcp_url`?)` → UI | `role`?, `mcp_url`? | `{ok: bool, result?: any, error?: str}` | `modules/agent_loop.py` | `scan_modules` | — |
| `stop_autonomy_thread` | `Terminal/Chat` → ToolRegistry → `stop_autonomy_thread(`join_timeout`?)` → UI | `join_timeout`? | `{ok: bool, result?: any, error?: str}` | `modules/agent_loop.py` | `scan_modules` | — |

### archive (15)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `create_backup` | `Terminal/Chat` → ToolRegistry → `create_backup(`snapshot`:object)` → UI | `snapshot`:object | `{ok: bool, result?: any, error?: str}` | `modules/backup_mobile.py` | `scan_modules` | — |
| `create_snapshot` | `Terminal/Chat` → ToolRegistry → `create_snapshot(`context_preview`?, `notes`?)` → UI | `context_preview`?, `notes`? | `{ok: bool, result?: any, error?: str}` | `modules/personal_tracker.py` | `scan_modules` | — |
| `decrypt_bytes` | `Terminal/Chat` → ToolRegistry → `decrypt_bytes(`blob`:string, `key`?)` → UI | `blob`:string, `key`? | `{ok: bool, result?: any, error?: str}` | `modules/backup_encryption.py` | `scan_modules` | — |
| `decrypt_file` | `Terminal/Chat` → ToolRegistry → `decrypt_file(`src`:string, `dst`?, `key`?)` → UI | `src`:string, `dst`?, `key`? | `{ok: bool, result?: any, error?: str}` | `modules/backup_encryption.py` | `scan_modules` | — |
| `derive_key` | `Terminal/Chat` → ToolRegistry → `derive_key(`secret`:string, `salt`?, `iterations`?)` → UI | `secret`:string, `salt`?, `iterations`? | `{ok: bool, result?: any, error?: str}` | `modules/backup_encryption.py` | `scan_modules` | — |
| `encrypt_bytes` | `Terminal/Chat` → ToolRegistry → `encrypt_bytes(`data`:string, `key`?)` → UI | `data`:string, `key`? | `{ok: bool, result?: any, error?: str}` | `modules/backup_encryption.py` | `scan_modules` | — |
| `encrypt_dir` | `Terminal/Chat` → ToolRegistry → `encrypt_dir(`src_dir`:string, `dst_dir`?, `key`?)` → UI | `src_dir`:string, `dst_dir`?, `key`? | `{ok: bool, result?: any, error?: str}` | `modules/backup_encryption.py` | `scan_modules` | — |
| `encrypt_file` | `Terminal/Chat` → ToolRegistry → `encrypt_file(`src`:string, `dst`?, `key`?)` → UI | `src`:string, `dst`?, `key`? | `{ok: bool, result?: any, error?: str}` | `modules/backup_encryption.py` | `scan_modules` | — |
| `list_backups` | `Terminal/Chat` → ToolRegistry → `list_backups(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/backup_mobile.py` | `scan_modules` | — |
| `list_snapshots` | `apps/files` → ToolRegistry → `list_snapshots(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/archive_manager.py` | `scan_modules` | files |
| `restore_backup` | `Terminal/Chat` → ToolRegistry → `restore_backup(`name`:string)` → UI | `name`:string | `{ok: bool, result?: any, error?: str}` | `modules/backup_mobile.py` | `scan_modules` | — |
| `snapshot` | `Terminal/Chat` → ToolRegistry → `snapshot(`tag`?)` → UI | `tag`? | `{ok: bool, result?: any, error?: str}` | `modules/archive_manager.py` | `scan_modules` | — |
| `status` | `Terminal/Chat` → ToolRegistry → `status(`key`?)` → UI | `key`? | `{ok: bool, result?: any, error?: str}` | `modules/backup_encryption.py` | `scan_modules` | — |
| `verify_backup` | `Terminal/Chat` → ToolRegistry → `verify_backup(`dest`:string)` → UI | `dest`:string | `{ok: bool, result?: any, error?: str}` | `modules/backup_integrity.py` | `scan_modules` | — |
| `verify_snapshot` | `Terminal/Chat` → ToolRegistry → `verify_snapshot(`name`:string)` → UI | `name`:string | `{ok: bool, result?: any, error?: str}` | `modules/archive_manager.py` | `scan_modules` | — |

### audio (11)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `apply_feedback` | `Terminal/Chat` → ToolRegistry → `apply_feedback(`text`:string)` → UI | `text`:string | `{ok: bool, result?: any, error?: str}` | `modules/voice_engine.py` | `scan_modules` | — |
| `ask_agent` | `Terminal/Chat` → ToolRegistry → `ask_agent(`consigne`:string)` → UI | `consigne`:string | `{ok: bool, result?: any, error?: str}` | `modules/daily_agent.py` | `scan_modules` | — |
| `build_greeting` | `Terminal/Chat` → ToolRegistry → `build_greeting(`identity`?, `known`?, `hour`?)` → UI | `identity`?, `known`?, `hour`? | `{ok: bool, result?: any, error?: str}` | `modules/contextual_voice.py` | `scan_modules` | — |
| `converse` | `Terminal/Chat` → ToolRegistry → `converse(`text`:string)` → UI | `text`:string | `{ok: bool, result?: any, error?: str}` | `modules/voice_assistant.py` | `scan_modules` | — |
| `hf_transcribe` | `apps/voice` → ToolRegistry → `hf_transcribe(`kwargs`:string, `audio_path`?)` → UI | `kwargs`:string, `audio_path`? | `{ok: bool, result?: any, error?: str}` | `modules/hf_spaces_tools.py` | `scan_modules` | voice |
| `hf_tts` | `Terminal/Chat` → ToolRegistry → `hf_tts(`kwargs`:string, `text`?)` → UI | `kwargs`:string, `text`? | `{ok: bool, result?: any, error?: str}` | `modules/hf_spaces_tools.py` | `scan_modules` | — |
| `speak` | `apps/voice` → ToolRegistry → `speak(`text`:string)` → UI | `text`:string | `{ok: bool, result?: any, error?: str}` | `modules/voice_engine.py` | `scan_modules` | voice |
| `speak_greeting` | `Terminal/Chat` → ToolRegistry → `speak_greeting(`identity`?, `known`?, `hour`?)` → UI | `identity`?, `known`?, `hour`? | `{ok: bool, result?: any, error?: str}` | `modules/contextual_voice.py` | `scan_modules` | — |
| `synthesize` | `Terminal/Chat` → ToolRegistry → `synthesize(`text`:string, `out_path`?)` → UI | `text`:string, `out_path`? | `{ok: bool, result?: any, error?: str}` | `modules/voice_assistant.py` | `scan_modules` | — |
| `transcribe` | `Terminal/Chat` → ToolRegistry → `transcribe(`audio_path`:string)` → UI | `audio_path`:string | `{ok: bool, result?: any, error?: str}` | `modules/voice_assistant.py` | `scan_modules` | — |
| `tts_say` | `Terminal/Chat` → ToolRegistry → `tts_say(`text`:string)` → UI | `text`:string | `{ok: bool, result?: any, error?: str}` | `modules/daily_agent.py` | `scan_modules` | — |

### audit (1)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `gaialyzer` | `Terminal/Chat` → ToolRegistry → `gaialyzer(`kwargs`:string)` → UI | `kwargs`:string | `{ok: bool, result?: any, error?: str}` | `kernel/audit.py` | `scan_kernel` | — |

### code (24)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `apply_fixed_code` | `Terminal/Chat` → ToolRegistry → `apply_fixed_code(`path`:string, `fixed_code`:string)` → UI | `path`:string, `fixed_code`:string | `{ok: bool, result?: any, error?: str}` | `modules/code_reviewer.py` | `scan_modules` | — |
| `build_or_update` | `apps/codegraph` → ToolRegistry → `build_or_update(`path`?)` → UI | `path`? | `{ok: bool, result?: any, error?: str}` | `modules/code_review_graph_bridge.py` | `scan_modules` | codegraph |
| `chat_on` | `Terminal/Chat` → ToolRegistry → `chat_on(`node_name`:string, `messages`:object, `…)` → UI | `node_name`:string, `messages`:object, `kwargs`:string, `model`? | `{ok: bool, result?: any, error?: str}` | `modules/litellm_pipeline.py` | `scan_modules` | — |
| `code_review_graph_bridge__status` | `Terminal/Chat` → ToolRegistry → `code_review_graph_bridge__status(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/code_review_graph_bridge.py` | `scan_modules` | — |
| `crg_build` | `Autopilot/Chat` → ToolRegistry → `crg_build` → `modules.code_review_graph_bridge::build_or_update()` → UI | `path`? | `{ok: bool, result?: any, error?: str}` | `modules/code_review_graph_bridge.py` | `scan_integrations` | — |
| `crg_impact` | `Autopilot/Chat` → ToolRegistry → `crg_impact` → `modules.code_review_graph_bridge::get_impact_radius()` → UI | `files`? | `{ok: bool, result?: any, error?: str}` | `modules/code_review_graph_bridge.py` | `scan_integrations` | — |
| `gen_code` | `Terminal/Chat` → ToolRegistry → `gen_code(`prompt`:string, `model`?, `validate`?, …)` → UI | `prompt`:string, `model`?, `validate`?, `timeout`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_coder.py` | `scan_modules` | — |
| `generate_qr_png` | `Terminal/Chat` → ToolRegistry → `generate_qr_png(`user_code`:string, `verification_url`:s…)` → UI | `user_code`:string, `verification_url`:string, `out_path`? | `{ok: bool, result?: any, error?: str}` | `modules/oauth_qr.py` | `scan_modules` | — |
| `get_impact_radius` | `apps/codegraph` → ToolRegistry → `get_impact_radius(`files`?)` → UI | `files`? | `{ok: bool, result?: any, error?: str}` | `modules/code_review_graph_bridge.py` | `scan_modules` | codegraph |
| `get_minimal_context` | `apps/codegraph` → ToolRegistry → `get_minimal_context(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/code_review_graph_bridge.py` | `scan_modules` | codegraph |
| `get_review_context` | `apps/codegraph` → ToolRegistry → `get_review_context(`files`?)` → UI | `files`? | `{ok: bool, result?: any, error?: str}` | `modules/code_review_graph_bridge.py` | `scan_modules` | codegraph |
| `handle` | `Terminal/Chat` → ToolRegistry → `handle(`path`:string, `method`?, `params`?)` → UI | `path`:string, `method`?, `params`? | `{ok: bool, result?: any, error?: str}` | `modules/public_api_v2.py` | `scan_modules` | — |
| `hermes_review_unreal` | `apps/studio3d` → ToolRegistry → `hermes_review_unreal` → `modules.unreal_bridge::hermes_review_unreal()` → UI | `code`:string, `context`? | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | studio3d |
| `hermes_review_unreal_mcp` | `Terminal/Chat` → ToolRegistry → `hermes_review_unreal_mcp(`code`:string, `context`?)` → UI | `code`:string, `context`? | `{ok: bool, result?: any, error?: str}` | `modules/mcp_server.py` | `scan_modules` | — |
| `loop_engineering_v2` | `Terminal/Chat` → ToolRegistry → `loop_engineering_v2(`task`:string, `max_iter`?)` → UI | `task`:string, `max_iter`? | `{ok: bool, result?: any, error?: str}` | `modules/autonomy_suite.py` | `scan_modules` | — |
| `ollama_chat_safe` | `Terminal/Chat` → ToolRegistry → `ollama_chat_safe(`goal`:string, `messages`?, `model`?, `t…)` → UI | `goal`:string, `messages`?, `model`?, `timeout`?, `max_retries`? | `{ok: bool, result?: any, error?: str}` | `modules/orca_orchestrator.py` | `scan_modules` | — |
| `request_device_code` | `Terminal/Chat` → ToolRegistry → `request_device_code(`provider`:string)` → UI | `provider`:string | `{ok: bool, result?: any, error?: str}` | `modules/oauth_qr.py` | `scan_modules` | — |
| `review_code` | `Terminal/Chat` → ToolRegistry → `review_code(`path`:string, `model`?)` → UI | `path`:string, `model`? | `{ok: bool, result?: any, error?: str}` | `modules/code_reviewer.py` | `scan_modules` | — |
| `review_file` | `Terminal/Chat` → ToolRegistry → `review_file(`path`:string, `model`?, `max_lines`?, `…)` → UI | `path`:string, `model`?, `max_lines`?, `extra_prompt`? | `{ok: bool, result?: any, error?: str}` | `modules/code_reviewer.py` | `scan_modules` | — |
| `scaffold_module` | `Terminal/Chat` → ToolRegistry → `scaffold_module(`kwargs`:string)` → UI | `kwargs`:string | `{ok: bool, result?: any, error?: str}` | `kernel/scaffolder.py` | `scan_kernel` | — |
| `scan_py` | `Terminal/Chat` → ToolRegistry → `scan_py(`root`:string)` → UI | `root`:string | `{ok: bool, result?: any, error?: str}` | `modules/code_review_supervisor.py` | `scan_modules` | — |
| `specialized_agent` | `Terminal/Chat` → ToolRegistry → `specialized_agent(`goal`:string)` → UI | `goal`:string | `{ok: bool, result?: any, error?: str}` | `modules/autonomy_suite.py` | `scan_modules` | — |
| `standardize_file` | `Terminal/Chat` → ToolRegistry → `standardize_file(`filepath`:string)` → UI | `filepath`:string | `{ok: bool, result?: any, error?: str}` | `modules/gaia_standardizer.py` | `scan_modules` | — |
| `standardize_project` | `Terminal/Chat` → ToolRegistry → `standardize_project(`root`?)` → UI | `root`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_standardizer.py` | `scan_modules` | — |

### communication (30)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `anonymize_text` | `Terminal/Chat` → ToolRegistry → `anonymize_text(`text`:string, `extra_paths`?)` → UI | `text`:string, `extra_paths`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_trace_export.py` | `scan_modules` | — |
| `build_send_payload` | `Terminal/Chat` → ToolRegistry → `build_send_payload(`to`:string, `subject`:string, `body`:st…)` → UI | `to`:string, `subject`:string, `body`:string, `attachments`? | `{ok: bool, result?: any, error?: str}` | `modules/oauth_graph.py` | `scan_modules` | — |
| `confirm_send` | `Terminal/Chat` → ToolRegistry → `confirm_send(`draft_id`:string, `confirm_token`?)` → UI | `draft_id`:string, `confirm_token`? | `{ok: bool, result?: any, error?: str}` | `modules/email_client.py` | `scan_modules` | — |
| `draft` | `apps/mail` → ToolRegistry → `draft(`to`:string, `subject`:string, `body`:st…)` → UI | `to`:string, `subject`:string, `body`:string | `{ok: bool, result?: any, error?: str}` | `modules/email_client.py` | `scan_modules` | mail |
| `encrypt` | `Terminal/Chat` → ToolRegistry → `encrypt(`plain`:string)` → UI | `plain`:string | `{ok: bool, result?: any, error?: str}` | `modules/email_client.py` | `scan_modules` | — |
| `extract_draft_id` | `Terminal/Chat` → ToolRegistry → `extract_draft_id(`res`:object)` → UI | `res`:object | `{ok: bool, result?: any, error?: str}` | `modules/email_client.py` | `scan_modules` | — |
| `forward_message` | `Terminal/Chat` → ToolRegistry → `forward_message(`message_id`:string, `to`:string, `comme…)` → UI | `message_id`:string, `to`:string, `comment`?, `confirm_token`? | `{ok: bool, result?: any, error?: str}` | `modules/oauth_graph.py` | `scan_modules` | — |
| `get_message` | `apps/mail` → ToolRegistry → `get_message(`message_id`:string)` → UI | `message_id`:string | `{ok: bool, result?: any, error?: str}` | `modules/email_client.py` | `scan_modules` | mail |
| `list_attachments` | `Terminal/Chat` → ToolRegistry → `list_attachments(`message_id`:string)` → UI | `message_id`:string | `{ok: bool, result?: any, error?: str}` | `modules/oauth_graph.py` | `scan_modules` | — |
| `list_folders` | `Terminal/Chat` → ToolRegistry → `list_folders(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/oauth_graph.py` | `scan_modules` | — |
| `list_graph_drafts` | `Terminal/Chat` → ToolRegistry → `list_graph_drafts(`limit`?)` → UI | `limit`? | `{ok: bool, result?: any, error?: str}` | `modules/oauth_graph.py` | `scan_modules` | — |
| `list_messages` | `apps/mail` → ToolRegistry → `list_messages(`limit`?, `folder`?)` → UI | `limit`?, `folder`? | `{ok: bool, result?: any, error?: str}` | `modules/oauth_graph.py` | `scan_modules` | mail |
| `mark_read` | `apps/mail` → ToolRegistry → `mark_read(`message_id`:string, `is_read`?)` → UI | `message_id`:string, `is_read`? | `{ok: bool, result?: any, error?: str}` | `modules/oauth_graph.py` | `scan_modules` | mail |
| `memory_layers` | `Terminal/Chat` → ToolRegistry → `memory_layers(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/task_canvas.py` | `scan_modules` | — |
| `oauth_graph__delete_message` | `Terminal/Chat` → ToolRegistry → `oauth_graph__delete_message(`message_id`:string, `confirm_token`?, `…)` → UI | `message_id`:string, `confirm_token`?, `folder`? | `{ok: bool, result?: any, error?: str}` | `modules/oauth_graph.py` | `scan_modules` | — |
| `oauth_graph__get_message` | `Terminal/Chat` → ToolRegistry → `oauth_graph__get_message(`message_id`:string)` → UI | `message_id`:string | `{ok: bool, result?: any, error?: str}` | `modules/oauth_graph.py` | `scan_modules` | — |
| `oauth_poll` | `Terminal/Chat` → ToolRegistry → `oauth_poll(`state`:string)` → UI | `state`:string | `{ok: bool, result?: any, error?: str}` | `modules/github.py` | `scan_modules` | — |
| `oauth_revoke` | `apps/mail` → ToolRegistry → `oauth_revoke(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/github.py` | `scan_modules` | mail |
| `oauth_start` | `Terminal/Chat` → ToolRegistry → `oauth_start(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/github.py` | `scan_modules` | — |
| `oauth_token` | `Terminal/Chat` → ToolRegistry → `oauth_token(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/github.py` | `scan_modules` | — |
| `poll_token` | `Terminal/Chat` → ToolRegistry → `poll_token(`provider`:string, `device_code`:string,…)` → UI | `provider`:string, `device_code`:string, `interval`? | `{ok: bool, result?: any, error?: str}` | `modules/oauth_qr.py` | `scan_modules` | — |
| `profile` | `Terminal/Chat` → ToolRegistry → `profile(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/oauth_graph.py` | `scan_modules` | — |
| `reply_message` | `Terminal/Chat` → ToolRegistry → `reply_message(`message_id`:string, `body`:string, `con…)` → UI | `message_id`:string, `body`:string, `confirm_token`? | `{ok: bool, result?: any, error?: str}` | `modules/oauth_graph.py` | `scan_modules` | — |
| `save_credentials` | `apps/mail` → ToolRegistry → `save_credentials(`email_addr`:string, `app_password`:stri…)` → UI | `email_addr`:string, `app_password`:string | `{ok: bool, result?: any, error?: str}` | `modules/email_client.py` | `scan_modules` | mail |
| `send_draft` | `Terminal/Chat` → ToolRegistry → `send_draft(`draft_id`:string, `confirm_token`?)` → UI | `draft_id`:string, `confirm_token`? | `{ok: bool, result?: any, error?: str}` | `modules/oauth_graph.py` | `scan_modules` | — |
| `send_mail` | `Terminal/Chat` → ToolRegistry → `send_mail(`to`:string, `subject`:string, `body`:st…)` → UI | `to`:string, `subject`:string, `body`:string, `confirm_token`?, `draft_id`?, `attachments`? | `{ok: bool, result?: any, error?: str}` | `modules/oauth_graph.py` | `scan_modules` | — |
| `sim_user_journey` | `Terminal/Chat` → ToolRegistry → `sim_user_journey(`base`:string)` → UI | `base`:string | `{ok: bool, result?: any, error?: str}` | `modules/gaia_sim.py` | `scan_modules` | — |
| `sync_graph_drafts_to_local` | `Terminal/Chat` → ToolRegistry → `sync_graph_drafts_to_local(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/oauth_graph.py` | `scan_modules` | — |
| `test_connection` | `apps/mail` → ToolRegistry → `test_connection(`email_addr`:string, `app_password`:stri…)` → UI | `email_addr`:string, `app_password`:string | `{ok: bool, result?: any, error?: str}` | `modules/email_client.py` | `scan_modules` | mail |
| `unread_count` | `Terminal/Chat` → ToolRegistry → `unread_count(`folder`?)` → UI | `folder`? | `{ok: bool, result?: any, error?: str}` | `modules/oauth_graph.py` | `scan_modules` | — |

### creatif (8)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `append` | `Terminal/Chat` → ToolRegistry → `append(`who`:string, `role`:string, `text`:stri…)` → UI | `who`:string, `role`:string, `text`:string | `{ok: bool, result?: any, error?: str}` | `modules/chat_history.py` | `scan_modules` | — |
| `dream_all` | `apps/dreams` → ToolRegistry → `dream_all(`limit`?)` → UI | `limit`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_dreams.py` | `scan_modules` | dreams |
| `dream_cycle` | `apps/dreams` → ToolRegistry → `dream_cycle(`model`?, `seeds`?)` → UI | `model`?, `seeds`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_dreams.py` | `scan_modules` | dreams |
| `dream_last` | `apps/dreams` → ToolRegistry → `dream_last(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/gaia_dreams.py` | `scan_modules` | dreams |
| `export_agent_state` | `Terminal/Chat` → ToolRegistry → `export_agent_state(`state`:string, `goal`?, `model`?)` → UI | `state`:string, `goal`?, `model`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_trace_export.py` | `scan_modules` | — |
| `generate_dream` | `Terminal/Chat` → ToolRegistry → `generate_dream(`seed`?)` → UI | `seed`? | `{ok: bool, result?: any, error?: str}` | `modules/creative.py` | `scan_modules` | — |
| `history` | `Terminal/Chat` → ToolRegistry → `history(`who`:string, `limit`?)` → UI | `who`:string, `limit`? | `{ok: bool, result?: any, error?: str}` | `modules/chat_history.py` | `scan_modules` | — |
| `people` | `Terminal/Chat` → ToolRegistry → `people(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/chat_history.py` | `scan_modules` | — |

### deploy (3)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `openship_deploy__openship_deploy` | `Autopilot/Chat` → ToolRegistry → `openship_deploy__openship_deploy` → `modules.openship_deploy (alias)` → UI | `project_id`?, `note`? | `{ok: bool, result?: any, error?: str}` | `modules/openship_deploy.py` | `scan_integrations` | — |
| `openship_deploy__openship_list` | `Autopilot/Chat` → ToolRegistry → `openship_deploy__openship_list` → `modules.openship_deploy (alias)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/openship_deploy.py` | `scan_integrations` | — |
| `openship_deploy__openship_status` | `Autopilot/Chat` → ToolRegistry → `openship_deploy__openship_status` → `modules.openship_deploy (alias)` → UI | `project_id`? | `{ok: bool, result?: any, error?: str}` | `modules/openship_deploy.py` | `scan_integrations` | — |

### documents (8)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `ingest_markitdown` | `Terminal/Chat` → ToolRegistry → `ingest_markitdown(`file_path`:string, `to_markdown`?)` → UI | `file_path`:string, `to_markdown`? | `{ok: bool, result?: any, error?: str}` | `modules/markitdown_ingest.py` | `scan_modules` | — |
| `pdf_extract_text` | `Terminal/Chat` → ToolRegistry → `pdf_extract_text(`pdf_path`:string, `pages`?, `output_pat…)` → UI | `pdf_path`:string, `pages`?, `output_path`? | `{ok: bool, result?: any, error?: str}` | `modules/pdf_tools.py` | `scan_modules` | — |
| `pdf_info` | `Terminal/Chat` → ToolRegistry → `pdf_info(`pdf_path`:string)` → UI | `pdf_path`:string | `{ok: bool, result?: any, error?: str}` | `modules/pdf_tools.py` | `scan_modules` | — |
| `pdf_merge` | `Terminal/Chat` → ToolRegistry → `pdf_merge(`input_paths`:object, `output_path`:stri…)` → UI | `input_paths`:object, `output_path`:string, `bookmarks`? | `{ok: bool, result?: any, error?: str}` | `modules/pdf_tools.py` | `scan_modules` | — |
| `pdf_ocr` | `Terminal/Chat` → ToolRegistry → `pdf_ocr(`pdf_path`:string, `output_path`?, `lang…)` → UI | `pdf_path`:string, `output_path`?, `language`?, `dpi`? | `{ok: bool, result?: any, error?: str}` | `modules/pdf_tools.py` | `scan_modules` | — |
| `pdf_secure` | `Terminal/Chat` → ToolRegistry → `pdf_secure(`pdf_path`:string, `output_path`:string,…)` → UI | `pdf_path`:string, `output_path`:string, `user_password`?, `owner_password`?, `permissions`? | `{ok: bool, result?: any, error?: str}` | `modules/pdf_tools.py` | `scan_modules` | — |
| `pdf_split` | `Terminal/Chat` → ToolRegistry → `pdf_split(`pdf_path`:string, `output_dir`:string, …)` → UI | `pdf_path`:string, `output_dir`:string, `pattern`?, `ranges`? | `{ok: bool, result?: any, error?: str}` | `modules/pdf_tools.py` | `scan_modules` | — |
| `pdf_to_images` | `Terminal/Chat` → ToolRegistry → `pdf_to_images(`pdf_path`:string, `output_dir`:string, …)` → UI | `pdf_path`:string, `output_dir`:string, `dpi`?, `fmt`?, `pages`? | `{ok: bool, result?: any, error?: str}` | `modules/pdf_tools.py` | `scan_modules` | — |

### fleet (1)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `orca_spawn` | `Autopilot/Chat` → ToolRegistry → `orca_spawn` → `modules.orca_orchestrator::spawn_fleet()` → UI | `goals`?, `max_workers`? | `{ok: bool, result?: any, error?: str}` | `modules/orca_orchestrator.py` | `scan_integrations` | — |

### general (162)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `answer` | `Terminal/Chat` → ToolRegistry → `answer(`question`:string)` → UI | `question`:string | `{ok: bool, result?: any, error?: str}` | `modules/home_model.py` | `scan_modules` | — |
| `api_gateway` | `Terminal/Chat` → ToolRegistry → `api_gateway(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/product_suite.py` | `scan_modules` | — |
| `apply_to_env` | `Terminal/Chat` → ToolRegistry → `apply_to_env(`url`:string)` → UI | `url`:string | `{ok: bool, result?: any, error?: str}` | `modules/proxy_manager.py` | `scan_modules` | — |
| `asdict_dotted` | `Terminal/Chat` → ToolRegistry → `asdict_dotted(`record`:string)` → UI | `record`:string | `{ok: bool, result?: any, error?: str}` | `modules/self_tuning.py` | `scan_modules` | — |
| `available` | `Terminal/Chat` → ToolRegistry → `available(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/markitdown_ingest.py` | `scan_modules` | — |
| `available_models` | `Terminal/Chat` → ToolRegistry → `available_models(`node`?)` → UI | `node`? | `{ok: bool, result?: any, error?: str}` | `modules/multi_llm_orchestrator.py` | `scan_modules` | — |
| `behavioral_companion` | `Terminal/Chat` → ToolRegistry → `behavioral_companion(`user_state`:string)` → UI | `user_state`:string | `{ok: bool, result?: any, error?: str}` | `modules/autonomy_suite.py` | `scan_modules` | — |
| `bilan` | `Terminal/Chat` → ToolRegistry → `bilan(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/release_v300.py` | `scan_modules` | — |
| `bootstrap_fewshot` | `Terminal/Chat` → ToolRegistry → `bootstrap_fewshot(`trainset`:object, `n`?)` → UI | `trainset`:object, `n`? | `{ok: bool, result?: any, error?: str}` | `modules/dspy_pipeline.py` | `scan_modules` | — |
| `brief` | `Terminal/Chat` → ToolRegistry → `brief(`category`?, `country`?)` → UI | `category`?, `country`? | `{ok: bool, result?: any, error?: str}` | `modules/worldmonitor_feed.py` | `scan_modules` | — |
| `build_native_app` | `Terminal/Chat` → ToolRegistry → `build_native_app(`platform`:string)` → UI | `platform`:string | `{ok: bool, result?: any, error?: str}` | `modules/product_finalize.py` | `scan_modules` | — |
| `build_pwa` | `Terminal/Chat` → ToolRegistry → `build_pwa(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/product_suite.py` | `scan_modules` | — |
| `build_version` | `Terminal/Chat` → ToolRegistry → `build_version(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/product_suite.py` | `scan_modules` | — |
| `cache_status` | `Terminal/Chat` → ToolRegistry → `cache_status(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/worldmonitor_feed.py` | `scan_modules` | — |
| `calendar_events` | `Terminal/Chat` → ToolRegistry → `calendar_events(`days`?)` → UI | `days`? | `{ok: bool, result?: any, error?: str}` | `modules/sync_agenda.py` | `scan_modules` | — |
| `chat` | `Terminal/Chat` → ToolRegistry → `chat(`messages`:object, `kwargs`:string, `mod…)` → UI | `messages`:object, `kwargs`:string, `model`?, `temperature`?, `max_tokens`?, `json_mode`? | `{ok: bool, result?: any, error?: str}` | `modules/litellm_pipeline.py` | `scan_modules` | — |
| `check_ollama` | `Terminal/Chat` → ToolRegistry → `check_ollama(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/personal_tracker.py` | `scan_modules` | — |
| `choice_generate` | `Terminal/Chat` → ToolRegistry → `choice_generate(`prompt`:string, `choices`:object, `mode…)` → UI | `prompt`:string, `choices`:object, `model`? | `{ok: bool, result?: any, error?: str}` | `modules/outlines_pipeline.py` | `scan_modules` | — |
| `claim_check` | `Terminal/Chat` → ToolRegistry → `claim_check(`text`?)` → UI | `text`? | `{ok: bool, result?: any, error?: str}` | `modules/ruview_bridge.py` | `scan_modules` | — |
| `complete` | `Terminal/Chat` → ToolRegistry → `complete(`prompt`:string, `kwargs`:string, `model…)` → UI | `prompt`:string, `kwargs`:string, `model`? | `{ok: bool, result?: any, error?: str}` | `modules/litellm_pipeline.py` | `scan_modules` | — |
| `contacts` | `Terminal/Chat` → ToolRegistry → `contacts(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/sync_agenda.py` | `scan_modules` | — |
| `crash_log_path` | `Terminal/Chat` → ToolRegistry → `crash_log_path(`log_path`?)` → UI | `log_path`? | `{ok: bool, result?: any, error?: str}` | `modules/crash_guard.py` | `scan_modules` | — |
| `crawl_and_index` | `Terminal/Chat` → ToolRegistry → `crawl_and_index(`urls`:object, `collection`?, `top_k`?)` → UI | `urls`:object, `collection`?, `top_k`? | `{ok: bool, result?: any, error?: str}` | `modules/crawl4ai_store.py` | `scan_modules` | — |
| `crawl_sync` | `Terminal/Chat` → ToolRegistry → `crawl_sync(`urls`:object, `collection`?)` → UI | `urls`:object, `collection`? | `{ok: bool, result?: any, error?: str}` | `modules/crawl4ai_store.py` | `scan_modules` | — |
| `create_contract` | `Terminal/Chat` → ToolRegistry → `create_contract(`name`:string, `version`:string, `descri…)` → UI | `name`:string, `version`:string, `description`:string, `input_schema`:object, `template`:string, `output_schema`:object, `model_preference`?, `temperature`?, `max_tokens`?, `few_shot_examples`? | `{ok: bool, result?: any, error?: str}` | `modules/prompt_contract.py` | `scan_modules` | — |
| `dashboard_html` | `Terminal/Chat` → ToolRegistry → `dashboard_html(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/web_monitor.py` | `scan_modules` | — |
| `delete` | `Terminal/Chat` → ToolRegistry → `delete(`rel_path`:string)` → UI | `rel_path`:string | `{ok: bool, result?: any, error?: str}` | `modules/files.py` | `scan_modules` | — |
| `describe_space` | `Terminal/Chat` → ToolRegistry → `describe_space(`space_id`:string)` → UI | `space_id`:string | `{ok: bool, result?: any, error?: str}` | `modules/hf_spaces_bridge.py` | `scan_modules` | — |
| `docs_query` | `apps/[files,knowledge]` → ToolRegistry → `docs_query(`q`:string, `top_k`?)` → UI | `q`:string, `top_k`? | `{ok: bool, result?: any, error?: str}` | `modules/rag_docs.py` | `scan_modules` | files, knowledge |
| `export_cycle_to_file` | `Terminal/Chat` → ToolRegistry → `export_cycle_to_file(`result`:object, `out_dir`?, `session_id…)` → UI | `result`:object, `out_dir`?, `session_id`?, `model`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_trace_export.py` | `scan_modules` | — |
| `extension_status` | `Terminal/Chat` → ToolRegistry → `extension_status(`name`?)` → UI | `name`? | `{ok: bool, result?: any, error?: str}` | `modules/cam_ext.py` | `scan_modules` | — |
| `extract` | `Terminal/Chat` → ToolRegistry → `extract(`prompt`:string, `schema`:string, `model…)` → UI | `prompt`:string, `schema`:string, `model`? | `{ok: bool, result?: any, error?: str}` | `modules/instructor_pipeline.py` | `scan_modules` | — |
| `feedback_lora` | `Terminal/Chat` → ToolRegistry → `feedback_lora(`feedback`:string)` → UI | `feedback`:string | `{ok: bool, result?: any, error?: str}` | `modules/autonomy_suite.py` | `scan_modules` | — |
| `fleet_status` | `apps/fleet` → ToolRegistry → `fleet_status(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/orca_orchestrator.py` | `scan_modules` | fleet |
| `force_unpair` | `Terminal/Chat` → ToolRegistry → `force_unpair(`mac`:string)` → UI | `mac`:string | `{ok: bool, result?: any, error?: str}` | `modules/ble_scan.py` | `scan_modules` | — |
| `gaia_offload__status` | `Terminal/Chat` → ToolRegistry → `gaia_offload__status(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/gaia_offload.py` | `scan_modules` | — |
| `gaia_os_stack` | `apps/health` → ToolRegistry → `gaia_os_stack(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/hf_spaces_tools.py` | `scan_modules` | health |
| `generate_docs` | `Terminal/Chat` → ToolRegistry → `generate_docs(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/product_suite.py` | `scan_modules` | — |
| `generate_release_doc` | `Terminal/Chat` → ToolRegistry → `generate_release_doc(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/release_v300.py` | `scan_modules` | — |
| `generate_report` | `Terminal/Chat` → ToolRegistry → `generate_report(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/family_report.py` | `scan_modules` | — |
| `generate_response` | `Terminal/Chat` → ToolRegistry → `generate_response(`prompt`:string, `model`?)` → UI | `prompt`:string, `model`? | `{ok: bool, result?: any, error?: str}` | `modules/mcp_server.py` | `scan_modules` | — |
| `get_blocked_features` | `Terminal/Chat` → ToolRegistry → `get_blocked_features(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/dashboard_families.py` | `scan_modules` | — |
| `get_families` | `Terminal/Chat` → ToolRegistry → `get_families(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/dashboard_families.py` | `scan_modules` | — |
| `get_families_summary` | `Terminal/Chat` → ToolRegistry → `get_families_summary(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/registry_v300.py` | `scan_modules` | — |
| `get_lm` | `Terminal/Chat` → ToolRegistry → `get_lm(`model`?)` → UI | `model`? | `{ok: bool, result?: any, error?: str}` | `modules/dspy_pipeline.py` | `scan_modules` | — |
| `get_mcp_client` | `Terminal/Chat` → ToolRegistry → `get_mcp_client(`server_url`?)` → UI | `server_url`? | `{ok: bool, result?: any, error?: str}` | `modules/mcp_client.py` | `scan_modules` | — |
| `get_memory` | `Terminal/Chat` → ToolRegistry → `get_memory(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/episodic_memory.py` | `scan_modules` | — |
| `get_registry` | `Terminal/Chat` → ToolRegistry → `get_registry(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/registry_v300.py` | `scan_modules` | — |
| `get_security_status` | `Terminal/Chat` → ToolRegistry → `get_security_status(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/settings_hub.py` | `scan_modules` | — |
| `get_signature` | `Terminal/Chat` → ToolRegistry → `get_signature(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/dspy_pipeline.py` | `scan_modules` | — |
| `get_telemetry_endpoints` | `Terminal/Chat` → ToolRegistry → `get_telemetry_endpoints(`app`:string)` → UI | `app`:string | `{ok: bool, result?: any, error?: str}` | `modules/telemetry.py` | `scan_modules` | — |
| `get_tuner` | `Terminal/Chat` → ToolRegistry → `get_tuner(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/self_tuning.py` | `scan_modules` | — |
| `get_ui_settings` | `Terminal/Chat` → ToolRegistry → `get_ui_settings(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/settings_hub.py` | `scan_modules` | — |
| `health` | `Terminal/Chat` → ToolRegistry → `health(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/omniroute_local.py` | `scan_modules` | — |
| `hermes_unreal_workflow` | `Autopilot/Chat` → ToolRegistry → `hermes_unreal_workflow` → `modules.unreal_bridge::hermes_unreal_workflow()` → UI | `prompt`:string, `relative_path`?, `class_name`?, `auto_write`? | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |
| `hf_trace_donate` | `Terminal/Chat` → ToolRegistry → `hf_trace_donate(`kwargs`:string)` → UI | `kwargs`:string | `{ok: bool, result?: any, error?: str}` | `modules/hf_spaces_tools.py` | `scan_modules` | — |
| `home_model__generate` | `Terminal/Chat` → ToolRegistry → `home_model__generate(`prompt`:string, `max_new_tokens`?, `tem…)` → UI | `prompt`:string, `max_new_tokens`?, `temperature`? | `{ok: bool, result?: any, error?: str}` | `modules/home_model.py` | `scan_modules` | — |
| `index_docs` | `apps/[files,knowledge]` → ToolRegistry → `index_docs(`docs_dir`?)` → UI | `docs_dir`? | `{ok: bool, result?: any, error?: str}` | `modules/rag_docs.py` | `scan_modules` | files, knowledge |
| `index_sources` | `Terminal/Chat` → ToolRegistry → `index_sources(`dirs`?)` → UI | `dirs`? | `{ok: bool, result?: any, error?: str}` | `modules/rag_docs.py` | `scan_modules` | — |
| `info` | `Terminal/Chat` → ToolRegistry → `info(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/mcp_server.py` | `scan_modules` | — |
| `ingest_capture` | `Terminal/Chat` → ToolRegistry → `ingest_capture(`path`:string, `source_label`?)` → UI | `path`:string, `source_label`? | `{ok: bool, result?: any, error?: str}` | `modules/rag_docs.py` | `scan_modules` | — |
| `install_crash_guard` | `Terminal/Chat` → ToolRegistry → `install_crash_guard(`log_path`?)` → UI | `log_path`? | `{ok: bool, result?: any, error?: str}` | `modules/crash_guard.py` | `scan_modules` | — |
| `is_gaia_path` | `Terminal/Chat` → ToolRegistry → `is_gaia_path(`path`:string)` → UI | `path`:string | `{ok: bool, result?: any, error?: str}` | `modules/api_security.py` | `scan_modules` | — |
| `is_installed` | `Terminal/Chat` → ToolRegistry → `is_installed(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/crash_guard.py` | `scan_modules` | — |
| `judge_prompt` | `Terminal/Chat` → ToolRegistry → `judge_prompt(`question`:string, `answer`:string)` → UI | `question`:string, `answer`:string | `{ok: bool, result?: any, error?: str}` | `modules/mcp_server.py` | `scan_modules` | — |
| `kiosk_mode` | `Terminal/Chat` → ToolRegistry → `kiosk_mode(`enable`:boolean)` → UI | `enable`:boolean | `{ok: bool, result?: any, error?: str}` | `modules/product_finalize.py` | `scan_modules` | — |
| `launch_app` | `Terminal/Chat` → ToolRegistry → `launch_app(`family_id`:string, `app_id`:string)` → UI | `family_id`:string, `app_id`:string | `{ok: bool, result?: any, error?: str}` | `modules/dashboard_families.py` | `scan_modules` | — |
| `list_categories` | `Terminal/Chat` → ToolRegistry → `list_categories(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/worldmonitor_feed.py` | `scan_modules` | — |
| `list_devices` | `apps/home` → ToolRegistry → `list_devices(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/domotic.py` | `scan_modules` | home |
| `list_recommended` | `Terminal/Chat` → ToolRegistry → `list_recommended(`priority`?)` → UI | `priority`? | `{ok: bool, result?: any, error?: str}` | `modules/hf_spaces_bridge.py` | `scan_modules` | — |
| `list_routes` | `Terminal/Chat` → ToolRegistry → `list_routes(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/omniroute_local.py` | `scan_modules` | — |
| `list_usb` | `Terminal/Chat` → ToolRegistry → `list_usb(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/usb_programmer.py` | `scan_modules` | — |
| `load` | `Terminal/Chat` → ToolRegistry → `load(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/home_model.py` | `scan_modules` | — |
| `load_ref` | `Terminal/Chat` → ToolRegistry → `load_ref(`session_id`:string, `node_id`:string)` → UI | `session_id`:string, `node_id`:string | `{ok: bool, result?: any, error?: str}` | `modules/task_canvas.py` | `scan_modules` | — |
| `load_session_state` | `Terminal/Chat` → ToolRegistry → `load_session_state(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/personal_tracker.py` | `scan_modules` | — |
| `mcp_generate_response` | `Terminal/Chat` → ToolRegistry → `mcp_generate_response(`prompt`:string, `model`?)` → UI | `prompt`:string, `model`? | `{ok: bool, result?: any, error?: str}` | `modules/mcp_client.py` | `scan_modules` | — |
| `mcp_sse_url` | `Terminal/Chat` → ToolRegistry → `mcp_sse_url(`space_id`:string)` → UI | `space_id`:string | `{ok: bool, result?: any, error?: str}` | `modules/hf_spaces_bridge.py` | `scan_modules` | — |
| `message_line` | `Terminal/Chat` → ToolRegistry → `message_line(`role`:string, `content`:string, `tool_c…)` → UI | `role`:string, `content`:string, `tool_calls`?, `tool_call_id`?, `reasoning_content`?, `model`?, `timestamp_ms`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_trace_export.py` | `scan_modules` | — |
| `month_grid` | `Terminal/Chat` → ToolRegistry → `month_grid(`year`:integer, `month`:integer)` → UI | `year`:integer, `month`:integer | `{ok: bool, result?: any, error?: str}` | `modules/calendar_store.py` | `scan_modules` | — |
| `node_monitor` | `Terminal/Chat` → ToolRegistry → `node_monitor(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/ruview_bridge.py` | `scan_modules` | — |
| `offload_result` | `Terminal/Chat` → ToolRegistry → `offload_result(`session_id`:string, `node_id`:string, `…)` → UI | `session_id`:string, `node_id`:string, `action_name`:string, `payload`:string, `error`?, `status`? | `{ok: bool, result?: any, error?: str}` | `modules/task_canvas.py` | `scan_modules` | — |
| `onboard` | `Terminal/Chat` → ToolRegistry → `onboard(`path`?)` → UI | `path`? | `{ok: bool, result?: any, error?: str}` | `modules/ruview_bridge.py` | `scan_modules` | — |
| `openship_deploy__status` | `Terminal/Chat` → ToolRegistry → `openship_deploy__status(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/openship_deploy.py` | `scan_modules` | — |
| `orca_orchestrator__status` | `Terminal/Chat` → ToolRegistry → `orca_orchestrator__status(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/orca_orchestrator.py` | `scan_modules` | — |
| `orchestrator_status` | `Terminal/Chat` → ToolRegistry → `orchestrator_status(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/multi_llm_orchestrator.py` | `scan_modules` | — |
| `overview` | `Terminal/Chat` → ToolRegistry → `overview(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/smart_agenda.py` | `scan_modules` | — |
| `pair_device` | `Terminal/Chat` → ToolRegistry → `pair_device(`mac`:string)` → UI | `mac`:string | `{ok: bool, result?: any, error?: str}` | `modules/ble_scan.py` | `scan_modules` | — |
| `pair_usb` | `Terminal/Chat` → ToolRegistry → `pair_usb(`device`:string)` → UI | `device`:string | `{ok: bool, result?: any, error?: str}` | `modules/usb_programmer.py` | `scan_modules` | — |
| `patch_litellm` | `Terminal/Chat` → ToolRegistry → `patch_litellm(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/instructor_pipeline.py` | `scan_modules` | — |
| `pentest` | `Terminal/Chat` → ToolRegistry → `pentest(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/security_suite.py` | `scan_modules` | — |
| `product_suite__release_v3` | `Terminal/Chat` → ToolRegistry → `product_suite__release_v3(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/product_suite.py` | `scan_modules` | — |
| `proxy_for` | `Terminal/Chat` → ToolRegistry → `proxy_for(`url`:string)` → UI | `url`:string | `{ok: bool, result?: any, error?: str}` | `modules/proxy_manager.py` | `scan_modules` | — |
| `proxy_manager__status` | `Terminal/Chat` → ToolRegistry → `proxy_manager__status(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/proxy_manager.py` | `scan_modules` | — |
| `pull_events` | `Terminal/Chat` → ToolRegistry → `pull_events(`time_min`?, `time_max`?, `calendar_id`?)` → UI | `time_min`?, `time_max`?, `calendar_id`? | `{ok: bool, result?: any, error?: str}` | `modules/google_calendar.py` | `scan_modules` | — |
| `push_event` | `Terminal/Chat` → ToolRegistry → `push_event(`event_id`:string, `calendar_id`?)` → UI | `event_id`:string, `calendar_id`? | `{ok: bool, result?: any, error?: str}` | `modules/google_calendar.py` | `scan_modules` | — |
| `query_episodes` | `Terminal/Chat` → ToolRegistry → `query_episodes(`query`:string, `k`?, `event_filter`?)` → UI | `query`:string, `k`?, `event_filter`? | `{ok: bool, result?: any, error?: str}` | `modules/episodic_memory.py` | `scan_modules` | — |
| `read` | `Terminal/Chat` → ToolRegistry → `read(`path`:string)` → UI | `path`:string | `{ok: bool, result?: any, error?: str}` | `modules/markitdown_ingest.py` | `scan_modules` | — |
| `record_action` | `Terminal/Chat` → ToolRegistry → `record_action(`session_id`:string, `goal`:string, `act…)` → UI | `session_id`:string, `goal`:string, `action`:string, `node_id`? | `{ok: bool, result?: any, error?: str}` | `modules/task_canvas.py` | `scan_modules` | — |
| `record_episode` | `Terminal/Chat` → ToolRegistry → `record_episode(`event_type`:string, `payload`:object, `…)` → UI | `event_type`:string, `payload`:object, `decision`?, `outcome`? | `{ok: bool, result?: any, error?: str}` | `modules/episodic_memory.py` | `scan_modules` | — |
| `recovery_offline` | `Terminal/Chat` → ToolRegistry → `recovery_offline(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/security_suite.py` | `scan_modules` | — |
| `release_notes` | `Terminal/Chat` → ToolRegistry → `release_notes(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/release_v300.py` | `scan_modules` | — |
| `release_v3` | `Terminal/Chat` → ToolRegistry → `release_v3(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/product_finalize.py` | `scan_modules` | — |
| `release_v300__get_families_summary` | `Terminal/Chat` → ToolRegistry → `release_v300__get_families_summary(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/release_v300.py` | `scan_modules` | — |
| `release_v300__get_registry` | `Terminal/Chat` → ToolRegistry → `release_v300__get_registry(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/release_v300.py` | `scan_modules` | — |
| `reset_memory` | `Terminal/Chat` → ToolRegistry → `reset_memory(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/episodic_memory.py` | `scan_modules` | — |
| `reset_tuner` | `Terminal/Chat` → ToolRegistry → `reset_tuner(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/self_tuning.py` | `scan_modules` | — |
| `resolve_gaia_file` | `Terminal/Chat` → ToolRegistry → `resolve_gaia_file(`user_relpath`:string)` → UI | `user_relpath`:string | `{ok: bool, result?: any, error?: str}` | `modules/api_security.py` | `scan_modules` | — |
| `restore_session` | `Terminal/Chat` → ToolRegistry → `restore_session(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/personal_tracker.py` | `scan_modules` | — |
| `rgpd_export` | `Terminal/Chat` → ToolRegistry → `rgpd_export(`user_id`:string)` → UI | `user_id`:string | `{ok: bool, result?: any, error?: str}` | `modules/security_suite.py` | `scan_modules` | — |
| `roadmap` | `Terminal/Chat` → ToolRegistry → `roadmap(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/release_v300.py` | `scan_modules` | — |
| `route` | `Terminal/Chat` → ToolRegistry → `route(`prompt`?, `model`?, `strategy`?)` → UI | `prompt`?, `model`?, `strategy`? | `{ok: bool, result?: any, error?: str}` | `modules/omniroute_local.py` | `scan_modules` | — |
| `route_nl` | `Terminal/Chat` → ToolRegistry → `route_nl(`text`:string, `model`?)` → UI | `text`:string, `model`? | `{ok: bool, result?: any, error?: str}` | `modules/outlines_pipeline.py` | `scan_modules` | — |
| `route_query` | `Terminal/Chat` → ToolRegistry → `route_query(`query`:string, `intent`?, `force_tier`?…)` → UI | `query`:string, `intent`?, `force_tier`?, `force_endpoint`? | `{ok: bool, result?: any, error?: str}` | `modules/multi_llm_orchestrator.py` | `scan_modules` | — |
| `run_autonomy` | `Terminal/Chat` → ToolRegistry → `run_autonomy(`task`:string, `user_state`?)` → UI | `task`:string, `user_state`? | `{ok: bool, result?: any, error?: str}` | `modules/autonomy_suite.py` | `scan_modules` | — |
| `run_isolated` | `Terminal/Chat` → ToolRegistry → `run_isolated(`args`:object, `jail`?, `timeout`?, `env…)` → UI | `args`:object, `jail`?, `timeout`?, `env_extra`? | `{ok: bool, result?: any, error?: str}` | `modules/sandbox.py` | `scan_modules` | — |
| `run_security_suite` | `Terminal/Chat` → ToolRegistry → `run_security_suite(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/security_suite.py` | `scan_modules` | — |
| `ruview_bridge__status` | `Terminal/Chat` → ToolRegistry → `ruview_bridge__status(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/ruview_bridge.py` | `scan_modules` | — |
| `sandbox__status` | `Terminal/Chat` → ToolRegistry → `sandbox__status(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/sandbox.py` | `scan_modules` | — |
| `sandbox_verify` | `Terminal/Chat` → ToolRegistry → `sandbox_verify(`plugin_path`:string)` → UI | `plugin_path`:string | `{ok: bool, result?: any, error?: str}` | `modules/security_suite.py` | `scan_modules` | — |
| `save_session_state` | `Terminal/Chat` → ToolRegistry → `save_session_state(`state`:object)` → UI | `state`:object | `{ok: bool, result?: any, error?: str}` | `modules/personal_tracker.py` | `scan_modules` | — |
| `select_backend` | `Terminal/Chat` → ToolRegistry → `select_backend(`task`?, `complexity`?)` → UI | `task`?, `complexity`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_offload.py` | `scan_modules` | — |
| `self_tuning__setup` | `Terminal/Chat` → ToolRegistry → `self_tuning__setup(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/self_tuning.py` | `scan_modules` | — |
| `session_header` | `Terminal/Chat` → ToolRegistry → `session_header(`session_id`?, `name`?, `goal`?, `trust0…)` → UI | `session_id`?, `name`?, `goal`?, `trust0`?, `version`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_trace_export.py` | `scan_modules` | — |
| `setup` | `Terminal/Chat` → ToolRegistry → `setup(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/episodic_memory.py` | `scan_modules` | — |
| `stack_for_app` | `Terminal/Chat` → ToolRegistry → `stack_for_app(`app_id`:string)` → UI | `app_id`:string | `{ok: bool, result?: any, error?: str}` | `modules/hf_spaces_tools.py` | `scan_modules` | — |
| `start` | `Terminal/Chat` → ToolRegistry → `start(`port`?, `host`?)` → UI | `port`?, `host`? | `{ok: bool, result?: any, error?: str}` | `modules/mobile_gateway.py` | `scan_modules` | — |
| `start_boot_splash` | `Terminal/Chat` → ToolRegistry → `start_boot_splash(`title`?, `auto_close_ms`?, `control_par…)` → UI | `title`?, `auto_close_ms`?, `control_parent`? | `{ok: bool, result?: any, error?: str}` | `modules/boot_splash.py` | `scan_modules` | — |
| `stop_extension` | `Terminal/Chat` → ToolRegistry → `stop_extension(`name`:string)` → UI | `name`:string | `{ok: bool, result?: any, error?: str}` | `modules/cam_ext.py` | `scan_modules` | — |
| `structured_generate` | `Terminal/Chat` → ToolRegistry → `structured_generate(`prompt`:string, `schema`:object, `model…)` → UI | `prompt`:string, `schema`:object, `model`? | `{ok: bool, result?: any, error?: str}` | `modules/outlines_pipeline.py` | `scan_modules` | — |
| `suggest` | `Terminal/Chat` → ToolRegistry → `suggest(`agent_name`:string, `intent`:string, `c…)` → UI | `agent_name`:string, `intent`:string, `current`:number | `{ok: bool, result?: any, error?: str}` | `modules/self_tuning.py` | `scan_modules` | — |
| `suggest_slot` | `Terminal/Chat` → ToolRegistry → `suggest_slot(`texte`:string, `heure`?)` → UI | `texte`:string, `heure`? | `{ok: bool, result?: any, error?: str}` | `modules/smart_agenda.py` | `scan_modules` | — |
| `supported_extensions` | `Terminal/Chat` → ToolRegistry → `supported_extensions(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/markitdown_ingest.py` | `scan_modules` | — |
| `sync_account` | `Terminal/Chat` → ToolRegistry → `sync_account(`provider`:string)` → UI | `provider`:string | `{ok: bool, result?: any, error?: str}` | `modules/settings_hub.py` | `scan_modules` | — |
| `sync_all` | `Terminal/Chat` → ToolRegistry → `sync_all(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/mobile_sync.py` | `scan_modules` | — |
| `sync_documents` | `Terminal/Chat` → ToolRegistry → `sync_documents(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/mobile_sync.py` | `scan_modules` | — |
| `sync_metadata` | `Terminal/Chat` → ToolRegistry → `sync_metadata(`service`?)` → UI | `service`? | `{ok: bool, result?: any, error?: str}` | `modules/account_sync.py` | `scan_modules` | — |
| `to_markdown` | `Terminal/Chat` → ToolRegistry → `to_markdown(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/family_report.py` | `scan_modules` | — |
| `to_mermaid` | `Terminal/Chat` → ToolRegistry → `to_mermaid(`state`:string, `goal`?)` → UI | `state`:string, `goal`? | `{ok: bool, result?: any, error?: str}` | `modules/task_canvas.py` | `scan_modules` | — |
| `train` | `Terminal/Chat` → ToolRegistry → `train(`steps`?, `lr`?, `output_dir`?, `max_len…)` → UI | `steps`?, `lr`?, `output_dir`?, `max_len`?, `report`? | `{ok: bool, result?: any, error?: str}` | `modules/lora_finetune.py` | `scan_modules` | — |
| `tune` | `Terminal/Chat` → ToolRegistry → `tune(`agent_name`:string, `intent`:string, `p…)` → UI | `agent_name`:string, `intent`:string, `param`:string, `current_val`:number, `outcome_score`:number | `{ok: bool, result?: any, error?: str}` | `modules/self_tuning.py` | `scan_modules` | — |
| `uninstall_crash_guard` | `Terminal/Chat` → ToolRegistry → `uninstall_crash_guard(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/crash_guard.py` | `scan_modules` | — |
| `unreal_build` | `apps/studio3d` → ToolRegistry → `unreal_build(`target`?, `platform`?, `configuration`?)` → UI | `target`?, `platform`?, `configuration`? | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_modules` | studio3d |
| `unreal_editor_command` | `Terminal/Chat` → ToolRegistry → `unreal_editor_command(`command`:string)` → UI | `command`:string | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_modules` | — |
| `unreal_generate_cpp` | `apps/studio3d` → ToolRegistry → `unreal_generate_cpp` → `modules.unreal_bridge::unreal_generate_cpp()` → UI | `prompt`:string, `class_name`?, `file_kind`?, `model`? | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | studio3d |
| `unreal_generate_cpp_mcp` | `Terminal/Chat` → ToolRegistry → `unreal_generate_cpp_mcp(`prompt`:string, `class_name`?)` → UI | `prompt`:string, `class_name`? | `{ok: bool, result?: any, error?: str}` | `modules/mcp_server.py` | `scan_modules` | — |
| `unreal_import_asset` | `Autopilot/Chat` → ToolRegistry → `unreal_import_asset` → `modules.unreal_bridge::unreal_import_asset()` → UI | `local_path`:string, `destination_path`?, `replace_identical`? | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |
| `unreal_list_assets` | `Autopilot/Chat` → ToolRegistry → `unreal_list_assets` → `modules.unreal_bridge::unreal_list_assets()` → UI | `project_path`? | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |
| `unreal_list_source` | `apps/studio3d` → ToolRegistry → `unreal_list_source` → `modules.unreal_bridge::unreal_list_source()` → UI | `subdir`? | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | studio3d |
| `unreal_read_source` | `Autopilot/Chat` → ToolRegistry → `unreal_read_source` → `modules.unreal_bridge::unreal_read_source()` → UI | `relative_path`:string | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |
| `unreal_remote_call` | `Autopilot/Chat` → ToolRegistry → `unreal_remote_call` → `modules.unreal_bridge::unreal_remote_call()` → UI | `object_path`:string, `function_name`:string, `parameters`?, `generate_transaction`? | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |
| `unreal_remote_status` | `Autopilot/Chat` → ToolRegistry → `unreal_remote_status` → `modules.unreal_bridge::unreal_remote_status()` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |
| `unreal_spawn_actor` | `Autopilot/Chat` → ToolRegistry → `unreal_spawn_actor` → `modules.unreal_bridge::unreal_spawn_actor()` → UI | `actor_class`:string, `x`?, `y`?, `z`? | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |
| `unreal_status` | `apps/studio3d` → ToolRegistry → `unreal_status` → `modules.unreal_bridge::unreal_status()` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | studio3d |
| `unreal_status_mcp` | `Terminal/Chat` → ToolRegistry → `unreal_status_mcp(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/mcp_server.py` | `scan_modules` | — |
| `unreal_write_source` | `Autopilot/Chat` → ToolRegistry → `unreal_write_source` → `modules.unreal_bridge::unreal_write_source()` → UI | `relative_path`:string, `content`:string, `confirm`? | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |
| `upsert` | `Terminal/Chat` → ToolRegistry → `upsert(`chunks`:object)` → UI | `chunks`:object | `{ok: bool, result?: any, error?: str}` | `modules/qdrant_index.py` | `scan_modules` | — |
| `upsert_from_google` | `Terminal/Chat` → ToolRegistry → `upsert_from_google(`gcal_event`:object)` → UI | `gcal_event`:object | `{ok: bool, result?: any, error?: str}` | `modules/calendar_store.py` | `scan_modules` | — |
| `usb_programmer__flash_firmware` | `Terminal/Chat` → ToolRegistry → `usb_programmer__flash_firmware(`device`:string, `firmware_hex`:string)` → UI | `device`:string, `firmware_hex`:string | `{ok: bool, result?: any, error?: str}` | `modules/usb_programmer.py` | `scan_modules` | — |
| `vault_rotate` | `Terminal/Chat` → ToolRegistry → `vault_rotate(`secret_key`:string)` → UI | `secret_key`:string | `{ok: bool, result?: any, error?: str}` | `modules/security_suite.py` | `scan_modules` | — |
| `worldmonitor_feed__status` | `Terminal/Chat` → ToolRegistry → `worldmonitor_feed__status(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/worldmonitor_feed.py` | `scan_modules` | — |
| `write_crash` | `Terminal/Chat` → ToolRegistry → `write_crash(`exc_type`:string, `exc_value`:string, `…)` → UI | `exc_type`:string, `exc_value`:string, `exc_tb`:string, `origin`?, `log_path`? | `{ok: bool, result?: any, error?: str}` | `modules/crash_guard.py` | `scan_modules` | — |
| `write_trace_jsonl` | `Terminal/Chat` → ToolRegistry → `write_trace_jsonl(`path`:string, `lines`:object, `mkdir`?)` → UI | `path`:string, `lines`:object, `mkdir`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_trace_export.py` | `scan_modules` | — |

### learning (3)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `find_course` | `Terminal/Chat` → ToolRegistry → `find_course(`topic`:string, `limit`?)` → UI | `topic`:string, `limit`? | `{ok: bool, result?: any, error?: str}` | `modules/learning_resources.py` | `scan_modules` | — |
| `get_volume` | `Terminal/Chat` → ToolRegistry → `get_volume(`volume`?)` → UI | `volume`? | `{ok: bool, result?: any, error?: str}` | `modules/learning_resources.py` | `scan_modules` | — |
| `list_course_domains` | `Terminal/Chat` → ToolRegistry → `list_course_domains(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/learning_resources.py` | `scan_modules` | — |

### llm (1)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `omniroute` | `Autopilot/Chat` → ToolRegistry → `omniroute` → `modules.omniroute_local::route()` → UI | `prompt`?, `model`?, `strategy`? | `{ok: bool, result?: any, error?: str}` | `modules/omniroute_local.py` | `scan_integrations` | — |

### presence (2)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `presence` | `Terminal/Chat` → ToolRegistry → `presence(`room`?)` → UI | `room`? | `{ok: bool, result?: any, error?: str}` | `modules/ruview_bridge.py` | `scan_modules` | — |
| `presence_real` | `Terminal/Chat` → ToolRegistry → `presence_real(`room`?)` → UI | `room`? | `{ok: bool, result?: any, error?: str}` | `modules/ruview_bridge.py` | `scan_modules` | — |

### project (4)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `openship_list` | `apps/deploy` → ToolRegistry → `openship_list` → `modules.openship_deploy::openship_list()` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/openship_deploy.py` | `scan_integrations` | deploy |
| `openship_status` | `apps/deploy` → ToolRegistry → `openship_status` → `modules.openship_deploy::openship_status()` → UI | `project_id`? | `{ok: bool, result?: any, error?: str}` | `modules/openship_deploy.py` | `scan_integrations` | deploy |
| `predictive_planner` | `Terminal/Chat` → ToolRegistry → `predictive_planner(`events`:object)` → UI | `events`:object | `{ok: bool, result?: any, error?: str}` | `modules/autonomy_suite.py` | `scan_modules` | — |
| `unreal_project_info` | `Autopilot/Chat` → ToolRegistry → `unreal_project_info` → `modules.unreal_bridge::unreal_project_info()` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |

### recherche (9)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `api_search_repos` | `Terminal/Chat` → ToolRegistry → `api_search_repos(`query`:string, `limit`?)` → UI | `query`:string, `limit`? | `{ok: bool, result?: any, error?: str}` | `modules/github.py` | `scan_modules` | — |
| `clone_or_pull` | `Terminal/Chat` → ToolRegistry → `clone_or_pull(`url`:string, `dest_root`?)` → UI | `url`:string, `dest_root`? | `{ok: bool, result?: any, error?: str}` | `modules/github_search.py` | `scan_modules` | — |
| `mcp_rag_search` | `Terminal/Chat` → ToolRegistry → `mcp_rag_search(`query`:string, `k`?)` → UI | `query`:string, `k`? | `{ok: bool, result?: any, error?: str}` | `modules/mcp_client.py` | `scan_modules` | — |
| `parse_repo` | `Terminal/Chat` → ToolRegistry → `parse_repo(`url`:string)` → UI | `url`:string | `{ok: bool, result?: any, error?: str}` | `modules/github_search.py` | `scan_modules` | — |
| `rag_search` | `Terminal/Chat` → ToolRegistry → `rag_search(`query`:string, `k`?)` → UI | `query`:string, `k`? | `{ok: bool, result?: any, error?: str}` | `modules/mcp_server.py` | `scan_modules` | — |
| `repo_info` | `apps/github` → ToolRegistry → `repo_info(`owner`:string, `repo`:string)` → UI | `owner`:string, `repo`:string | `{ok: bool, result?: any, error?: str}` | `modules/github_search.py` | `scan_modules` | github |
| `search` | `Terminal/Chat` → ToolRegistry → `search(`query`:string, `limit`?, `query_vector`…)` → UI | `query`:string, `limit`?, `query_vector`? | `{ok: bool, result?: any, error?: str}` | `modules/qdrant_index.py` | `scan_modules` | — |
| `search_messages` | `apps/mail` → ToolRegistry → `search_messages(`query`:string, `limit`?)` → UI | `query`:string, `limit`? | `{ok: bool, result?: any, error?: str}` | `modules/oauth_graph.py` | `scan_modules` | mail |
| `search_repos` | `apps/github` → ToolRegistry → `search_repos(`query`:string, `limit`?)` → UI | `query`:string, `limit`? | `{ok: bool, result?: any, error?: str}` | `modules/github_search.py` | `scan_modules` | github |

### reseau (36)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `bluetooth_backend` | `Terminal/Chat` → ToolRegistry → `bluetooth_backend(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/bluetooth_devices.py` | `scan_modules` | — |
| `bluetooth_devices` | `Terminal/Chat` → ToolRegistry → `bluetooth_devices(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/bluetooth_devices.py` | `scan_modules` | — |
| `bt_connect` | `apps/connection_hub` → ToolRegistry → `bt_connect(`addr`?, `force`?, `address`?, `device`?…)` → UI | `addr`?, `force`?, `address`?, `device`?, `name`? | `{ok: bool, result?: any, error?: str}` | `modules/bluetooth_devices.py` | `scan_modules` | connection_hub |
| `bt_disconnect` | `Terminal/Chat` → ToolRegistry → `bt_disconnect(`addr`?, `force`?, `address`?, `device`?…)` → UI | `addr`?, `force`?, `address`?, `device`?, `name`? | `{ok: bool, result?: any, error?: str}` | `modules/bluetooth_devices.py` | `scan_modules` | — |
| `bt_pair` | `apps/connection_hub` → ToolRegistry → `bt_pair(`addr`?, `force`?, `address`?, `device`?…)` → UI | `addr`?, `force`?, `address`?, `device`?, `name`? | `{ok: bool, result?: any, error?: str}` | `modules/bluetooth_devices.py` | `scan_modules` | connection_hub |
| `bt_scan` | `Terminal/Chat` → ToolRegistry → `bt_scan(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/bluetooth_devices.py` | `scan_modules` | — |
| `bt_status` | `Terminal/Chat` → ToolRegistry → `bt_status(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/bluetooth_devices.py` | `scan_modules` | — |
| `bt_sync` | `apps/connection_hub` → ToolRegistry → `bt_sync(`addr`?, `force`?, `address`?, `device`?…)` → UI | `addr`?, `force`?, `address`?, `device`?, `name`? | `{ok: bool, result?: any, error?: str}` | `modules/bluetooth_devices.py` | `scan_modules` | connection_hub |
| `connected_devices` | `Terminal/Chat` → ToolRegistry → `connected_devices(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/network_devices.py` | `scan_modules` | — |
| `enable_disable_adapter` | `Terminal/Chat` → ToolRegistry → `enable_disable_adapter(`enable`:boolean)` → UI | `enable`:boolean | `{ok: bool, result?: any, error?: str}` | `modules/ble_scan.py` | `scan_modules` | — |
| `entry_event` | `Terminal/Chat` → ToolRegistry → `entry_event(`name`?)` → UI | `name`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_notify.py` | `scan_modules` | — |
| `exit_event` | `Terminal/Chat` → ToolRegistry → `exit_event(`name`?)` → UI | `name`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_notify.py` | `scan_modules` | — |
| `flush_dns` | `Terminal/Chat` → ToolRegistry → `flush_dns(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/wifi_force_recovery.py` | `scan_modules` | — |
| `identify_device` | `Terminal/Chat` → ToolRegistry → `identify_device(`ip`:string)` → UI | `ip`:string | `{ok: bool, result?: any, error?: str}` | `modules/network_devices.py` | `scan_modules` | — |
| `intrusion_event` | `Terminal/Chat` → ToolRegistry → `intrusion_event(`detail`?)` → UI | `detail`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_notify.py` | `scan_modules` | — |
| `intrusions` | `Terminal/Chat` → ToolRegistry → `intrusions(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/network_devices.py` | `scan_modules` | — |
| `is_mounted` | `Terminal/Chat` → ToolRegistry → `is_mounted(`target`:string)` → UI | `target`:string | `{ok: bool, result?: any, error?: str}` | `modules/mount_smb.py` | `scan_modules` | — |
| `is_safe_smb_path` | `Terminal/Chat` → ToolRegistry → `is_safe_smb_path(`path`:string)` → UI | `path`:string | `{ok: bool, result?: any, error?: str}` | `modules/mount_smb.py` | `scan_modules` | — |
| `mail_unread_event` | `Terminal/Chat` → ToolRegistry → `mail_unread_event(`count`:integer, `mailbox`?)` → UI | `count`:integer, `mailbox`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_notify.py` | `scan_modules` | — |
| `mark_known` | `Terminal/Chat` → ToolRegistry → `mark_known(`mac`:string)` → UI | `mac`:string | `{ok: bool, result?: any, error?: str}` | `modules/network_devices.py` | `scan_modules` | — |
| `mount_share` | `Terminal/Chat` → ToolRegistry → `mount_share(`share`:string, `drive`?, `user`?, `pass…)` → UI | `share`:string, `drive`?, `user`?, `password`? | `{ok: bool, result?: any, error?: str}` | `modules/mount_smb.py` | `scan_modules` | — |
| `mount_smb` | `Terminal/Chat` → ToolRegistry → `mount_smb(`share`:string, `user`:string, `secret_r…)` → UI | `share`:string, `user`:string, `secret_ref`:string | `{ok: bool, result?: any, error?: str}` | `modules/usb_programmer.py` | `scan_modules` | — |
| `mount_smb__status` | `Terminal/Chat` → ToolRegistry → `mount_smb__status(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/mount_smb.py` | `scan_modules` | — |
| `notifications__notify` | `Terminal/Chat` → ToolRegistry → `notifications__notify(`title`:string, `message`:string, `level…)` → UI | `title`:string, `message`:string, `level`? | `{ok: bool, result?: any, error?: str}` | `modules/notifications.py` | `scan_modules` | — |
| `notify` | `Terminal/Chat` → ToolRegistry → `notify(`title`:string, `message`:string, `prior…)` → UI | `title`:string, `message`:string, `priority`?, `tags`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_notify.py` | `scan_modules` | — |
| `recover_bt_action` | `Terminal/Chat` → ToolRegistry → `recover_bt_action(`action_name`:string, `device`:string, `…)` → UI | `action_name`:string, `device`:string, `force`:boolean, `first_error`:object, `action_fn`:object, `scan_fn`:object | `{ok: bool, result?: any, error?: str}` | `modules/network_force_recovery.py` | `scan_modules` | — |
| `recover_wifi_connect` | `Terminal/Chat` → ToolRegistry → `recover_wifi_connect(`ssid`:string, `password`:string, `force…)` → UI | `ssid`:string, `password`:string, `force`:boolean, `first_error`:object, `connect_fn`:object, `scan_fn`:object, `disconnect_fn`:object | `{ok: bool, result?: any, error?: str}` | `modules/network_force_recovery.py` | `scan_modules` | — |
| `reset_tcpip` | `Terminal/Chat` → ToolRegistry → `reset_tcpip(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/wifi_force_recovery.py` | `scan_modules` | — |
| `scan_ble` | `Terminal/Chat` → ToolRegistry → `scan_ble(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/ble_scan.py` | `scan_modules` | — |
| `scan_smb_shares` | `Terminal/Chat` → ToolRegistry → `scan_smb_shares(`host`?)` → UI | `host`? | `{ok: bool, result?: any, error?: str}` | `modules/mount_smb.py` | `scan_modules` | — |
| `unmount_share` | `Terminal/Chat` → ToolRegistry → `unmount_share(`target`:string)` → UI | `target`:string | `{ok: bool, result?: any, error?: str}` | `modules/mount_smb.py` | `scan_modules` | — |
| `wifi_connect` | `apps/connection_hub` → ToolRegistry → `wifi_connect(`ssid`:string, `password`?, `force`?, `c…)` → UI | `ssid`:string, `password`?, `force`?, `confirm_token`? | `{ok: bool, result?: any, error?: str}` | `modules/network_devices.py` | `scan_modules` | connection_hub |
| `wifi_disconnect` | `Terminal/Chat` → ToolRegistry → `wifi_disconnect(`force`?, `confirm_token`?)` → UI | `force`?, `confirm_token`? | `{ok: bool, result?: any, error?: str}` | `modules/network_devices.py` | `scan_modules` | — |
| `wifi_networks` | `Terminal/Chat` → ToolRegistry → `wifi_networks(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/network_devices.py` | `scan_modules` | — |
| `wifi_scan` | `Terminal/Chat` → ToolRegistry → `wifi_scan(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/network_devices.py` | `scan_modules` | — |
| `wifi_status` | `Terminal/Chat` → ToolRegistry → `wifi_status(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/network_devices.py` | `scan_modules` | — |

### router (1)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `router_dispatch` | `Terminal/Chat` → ToolRegistry → `router_dispatch(`kwargs`:string)` → UI | `kwargs`:string | `{ok: bool, result?: any, error?: str}` | `kernel/router.py` | `scan_kernel` | — |

### sense (2)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `ruview_claim_check` | `Autopilot/Chat` → ToolRegistry → `ruview_claim_check` → `modules.ruview_bridge::claim_check()` → UI | `text`? | `{ok: bool, result?: any, error?: str}` | `modules/ruview_bridge.py` | `scan_integrations` | — |
| `ruview_presence` | `Autopilot/Chat` → ToolRegistry → `ruview_presence` → `modules.ruview_bridge::presence()` → UI | `room`? | `{ok: bool, result?: any, error?: str}` | `modules/ruview_bridge.py` | `scan_integrations` | — |

### skills (5)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `skills_get` | `apps/skills` → ToolRegistry → `skills_get(`name`:string, `directory`?)` → UI | `name`:string, `directory`? | `{ok: bool, result?: any, error?: str}` | `modules/skills.py` | `scan_skills` | skills |
| `skills_list` | `apps/skills` → ToolRegistry → `skills_list(`directory`?)` → UI | `directory`? | `{ok: bool, result?: any, error?: str}` | `modules/skills.py` | `scan_skills` | skills |
| `skills_match` | `apps/skills` → ToolRegistry → `skills_match(`query`:string, `directory`?, `limit`?)` → UI | `query`:string, `directory`?, `limit`? | `{ok: bool, result?: any, error?: str}` | `modules/skills.py` | `scan_skills` | skills |
| `skills_registry_status` | `Terminal/Chat` → ToolRegistry → `skills_registry_status(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/skills.py` | `scan_skills` | — |
| `skills_status` | `Terminal/Chat` → ToolRegistry → `skills_status(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/skills.py` | `scan_skills` | — |

### system (25)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `audit_export` | `Terminal/Chat` → ToolRegistry → `audit_export(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/security_suite.py` | `scan_modules` | — |
| `autopilot_enqueue` | `Autopilot/Chat` → ToolRegistry → `autopilot_enqueue` → `core.autopilot::enqueue_goal()` → UI | `goal`:string, `priority`?, `meta`? | `{ok: bool, result?: any, error?: str}` | `core/autopilot.py` | `scan_integrations` | — |
| `autopilot_status` | `Autopilot/Chat` → ToolRegistry → `autopilot_status` → `core.autopilot::status()` → UI | — | `{ok: bool, result?: any, error?: str}` | `core/autopilot.py` | `scan_integrations` | — |
| `delete_message` | `apps/mail` → ToolRegistry → `delete_message(`msg_id`:string, `folder`?, `confirm_tok…)` → UI | `msg_id`:string, `folder`?, `confirm_token`? | `{ok: bool, result?: any, error?: str}` | `modules/email_client.py` | `scan_modules` | mail |
| `diagnose` | `apps/health` → ToolRegistry → `diagnose(`disk_path`?)` → UI | `disk_path`? | `{ok: bool, result?: any, error?: str}` | `modules/hardware_diag.py` | `scan_modules` | health |
| `eventbus_history` | `Terminal/Chat` → ToolRegistry → `eventbus_history(`kwargs`:string)` → UI | `kwargs`:string | `{ok: bool, result?: any, error?: str}` | `kernel/eventbus.py` | `scan_kernel` | — |
| `gaia_apps_manifest_status` | `Terminal/Chat` → ToolRegistry → `gaia_apps_manifest_status(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `kernel/gaia_apps_manifest (manifest)` | `scan_gaia_manifest` | — |
| `gaia_reorg_audit` | `Terminal/Chat` → ToolRegistry → `gaia_reorg_audit(`rebuild`?)` → UI | `rebuild`? | `{ok: bool, result?: any, error?: str}` | `kernel/gaia_apps_manifest (manifest)` | `scan_gaia_manifest` | — |
| `gaia_vault_shortcuts` | `Terminal/Chat` → ToolRegistry → `gaia_vault_shortcuts(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/files.py` | `scan_modules` | — |
| `get_accounts` | `Terminal/Chat` → ToolRegistry → `get_accounts(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/settings_hub.py` | `scan_modules` | — |
| `get_config` | `Terminal/Chat` → ToolRegistry → `get_config(`key`:string)` → UI | `key`:string | `{ok: bool, result?: any, error?: str}` | `modules/mcp_server.py` | `scan_modules` | — |
| `integrations_status` | `Autopilot/Chat` → ToolRegistry → `integrations_status` → `core.integrations_registry::status()` → UI | — | `{ok: bool, result?: any, error?: str}` | `core/integrations_registry.py` | `scan_integrations` | — |
| `is_configured` | `Terminal/Chat` → ToolRegistry → `is_configured(`provider`:string)` → UI | `provider`:string | `{ok: bool, result?: any, error?: str}` | `modules/oauth_qr.py` | `scan_modules` | — |
| `list_profiles` | `Terminal/Chat` → ToolRegistry → `list_profiles(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/multi_llm_orchestrator.py` | `scan_modules` | — |
| `load_filters` | `Terminal/Chat` → ToolRegistry → `load_filters(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/gaia_trace_export.py` | `scan_modules` | — |
| `mcp_get_config` | `Terminal/Chat` → ToolRegistry → `mcp_get_config(`key`:string)` → UI | `key`:string | `{ok: bool, result?: any, error?: str}` | `modules/mcp_client.py` | `scan_modules` | — |
| `nodes_healthcheck` | `Terminal/Chat` → ToolRegistry → `nodes_healthcheck(`kwargs`:string)` → UI | `kwargs`:string | `{ok: bool, result?: any, error?: str}` | `kernel/node.py` | `scan_kernel` | — |
| `nodes_list` | `Terminal/Chat` → ToolRegistry → `nodes_list(`kwargs`:string)` → UI | `kwargs`:string | `{ok: bool, result?: any, error?: str}` | `kernel/node.py` | `scan_kernel` | — |
| `openship_deploy` | `apps/deploy` → ToolRegistry → `openship_deploy` → `modules.openship_deploy::openship_deploy()` → UI | `project_id`?, `note`? | `{ok: bool, result?: any, error?: str}` | `modules/openship_deploy.py` | `scan_integrations` | deploy |
| `send_ntfy` | `Terminal/Chat` → ToolRegistry → `send_ntfy(`title`:string, `message`:string, `prior…)` → UI | `title`:string, `message`:string, `priority`? | `{ok: bool, result?: any, error?: str}` | `modules/notifications.py` | `scan_modules` | — |
| `set_dns` | `Terminal/Chat` → ToolRegistry → `set_dns(`primary`:string, `secondary`?)` → UI | `primary`:string, `secondary`? | `{ok: bool, result?: any, error?: str}` | `modules/wifi_force_recovery.py` | `scan_modules` | — |
| `sync` | `Terminal/Chat` → ToolRegistry → `sync(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/sync_agenda.py` | `scan_modules` | — |
| `toggle` | `apps/home` → ToolRegistry → `toggle(`entity_id`:string, `state`?)` → UI | `entity_id`:string, `state`? | `{ok: bool, result?: any, error?: str}` | `modules/domotic.py` | `scan_modules` | home |
| `update_proxy_config` | `Terminal/Chat` → ToolRegistry → `update_proxy_config(`conf`:object)` → UI | `conf`:object | `{ok: bool, result?: any, error?: str}` | `modules/proxy_manager.py` | `scan_modules` | — |
| `vault_query` | `Terminal/Chat` → ToolRegistry → `vault_query(`kwargs`:string)` → UI | `kwargs`:string | `{ok: bool, result?: any, error?: str}` | `kernel/vault.py` | `scan_kernel` | — |

### unreal (13)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `unreal_bridge__hermes_review_unreal` | `Autopilot/Chat` → ToolRegistry → `unreal_bridge__hermes_review_unreal` → `modules.unreal_bridge (alias)` → UI | `code`:string, `context`? | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |
| `unreal_bridge__hermes_unreal_workflow` | `Autopilot/Chat` → ToolRegistry → `unreal_bridge__hermes_unreal_workflow` → `modules.unreal_bridge (alias)` → UI | `prompt`:string, `relative_path`?, `class_name`?, `auto_write`? | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |
| `unreal_bridge__unreal_generate_cpp` | `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_generate_cpp` → `modules.unreal_bridge (alias)` → UI | `prompt`:string, `class_name`?, `file_kind`?, `model`? | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |
| `unreal_bridge__unreal_import_asset` | `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_import_asset` → `modules.unreal_bridge (alias)` → UI | `local_path`:string, `destination_path`?, `replace_identical`? | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |
| `unreal_bridge__unreal_list_assets` | `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_list_assets` → `modules.unreal_bridge (alias)` → UI | `project_path`? | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |
| `unreal_bridge__unreal_list_source` | `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_list_source` → `modules.unreal_bridge (alias)` → UI | `subdir`? | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |
| `unreal_bridge__unreal_project_info` | `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_project_info` → `modules.unreal_bridge (alias)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |
| `unreal_bridge__unreal_read_source` | `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_read_source` → `modules.unreal_bridge (alias)` → UI | `relative_path`:string | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |
| `unreal_bridge__unreal_remote_call` | `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_remote_call` → `modules.unreal_bridge (alias)` → UI | `object_path`:string, `function_name`:string, `parameters`?, `generate_transaction`? | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |
| `unreal_bridge__unreal_remote_status` | `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_remote_status` → `modules.unreal_bridge (alias)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |
| `unreal_bridge__unreal_spawn_actor` | `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_spawn_actor` → `modules.unreal_bridge (alias)` → UI | `actor_class`:string, `x`?, `y`?, `z`? | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |
| `unreal_bridge__unreal_status` | `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_status` → `modules.unreal_bridge (alias)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |
| `unreal_bridge__unreal_write_source` | `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_write_source` → `modules.unreal_bridge (alias)` → UI | `relative_path`:string, `content`:string, `confirm`? | `{ok: bool, result?: any, error?: str}` | `modules/unreal_bridge.py` | `scan_integrations` | — |

### vision (55)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `analyze_local` | `Terminal/Chat` → ToolRegistry → `analyze_local(`path`:string)` → UI | `path`:string | `{ok: bool, result?: any, error?: str}` | `modules/github_search.py` | `scan_modules` | — |
| `apply_perf` | `Terminal/Chat` → ToolRegistry → `apply_perf(`pipe`:string)` → UI | `pipe`:string | `{ok: bool, result?: any, error?: str}` | `modules/image_perf.py` | `scan_modules` | — |
| `apply_preset` | `Terminal/Chat` → ToolRegistry → `apply_preset(`preset`:string, `steps`?, `guidance`?)` → UI | `preset`:string, `steps`?, `guidance`? | `{ok: bool, result?: any, error?: str}` | `modules/image_quality.py` | `scan_modules` | — |
| `apply_slicing` | `Terminal/Chat` → ToolRegistry → `apply_slicing(`pipe`:string)` → UI | `pipe`:string | `{ok: bool, result?: any, error?: str}` | `modules/image_perf.py` | `scan_modules` | — |
| `backup` | `Terminal/Chat` → ToolRegistry → `backup(`src_dirs`:string, `dest`:string)` → UI | `src_dirs`:string, `dest`:string | `{ok: bool, result?: any, error?: str}` | `modules/backup_integrity.py` | `scan_modules` | — |
| `camera_status` | `Terminal/Chat` → ToolRegistry → `camera_status(`index`?)` → UI | `index`? | `{ok: bool, result?: any, error?: str}` | `modules/cam_ext.py` | `scan_modules` | — |
| `compile_pipe` | `Terminal/Chat` → ToolRegistry → `compile_pipe(`pipe`:string)` → UI | `pipe`:string | `{ok: bool, result?: any, error?: str}` | `modules/image_perf.py` | `scan_modules` | — |
| `consolidate_from_frame` | `Terminal/Chat` → ToolRegistry → `consolidate_from_frame(`frame`:string)` → UI | `frame`:string | `{ok: bool, result?: any, error?: str}` | `modules/face_consolidate.py` | `scan_modules` | — |
| `detect` | `Terminal/Chat` → ToolRegistry → `detect(`image_path`:string)` → UI | `image_path`:string | `{ok: bool, result?: any, error?: str}` | `modules/face_uniface.py` | `scan_modules` | — |
| `detect_changes` | `Terminal/Chat` → ToolRegistry → `detect_changes(`previous`?)` → UI | `previous`? | `{ok: bool, result?: any, error?: str}` | `modules/usb_watch.py` | `scan_modules` | — |
| `diagnose_wifi` | `Terminal/Chat` → ToolRegistry → `diagnose_wifi(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/wifi_force_recovery.py` | `scan_modules` | — |
| `enrich_prompt` | `Terminal/Chat` → ToolRegistry → `enrich_prompt(`text`:string, `model`?, `timeout`?)` → UI | `text`:string, `model`?, `timeout`? | `{ok: bool, result?: any, error?: str}` | `modules/image_quality.py` | `scan_modules` | — |
| `face_recognize` | `Terminal/Chat` → ToolRegistry → `face_recognize(`image_base64`:string, `threshold`?)` → UI | `image_base64`:string, `threshold`? | `{ok: bool, result?: any, error?: str}` | `modules/mcp_server.py` | `scan_modules` | — |
| `flash_firmware` | `apps/connection_hub` → ToolRegistry → `flash_firmware(`index`?, `firmware`?)` → UI | `index`?, `firmware`? | `{ok: bool, result?: any, error?: str}` | `modules/cam_ext.py` | `scan_modules` | connection_hub |
| `force_reconnect` | `Terminal/Chat` → ToolRegistry → `force_reconnect(`iface`:string)` → UI | `iface`:string | `{ok: bool, result?: any, error?: str}` | `modules/wifi_force_recovery.py` | `scan_modules` | — |
| `frigate_bridge__list_cameras` | `Terminal/Chat` → ToolRegistry → `frigate_bridge__list_cameras(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/frigate_bridge.py` | `scan_modules` | — |
| `get_events` | `Terminal/Chat` → ToolRegistry → `get_events(`camera`?, `limit`?)` → UI | `camera`?, `limit`? | `{ok: bool, result?: any, error?: str}` | `modules/frigate_bridge.py` | `scan_modules` | — |
| `hf_image_edit` | `apps/dreams` → ToolRegistry → `hf_image_edit(`kwargs`:string, `image_path`?, `prompt`…)` → UI | `kwargs`:string, `image_path`?, `prompt`? | `{ok: bool, result?: any, error?: str}` | `modules/hf_spaces_tools.py` | `scan_modules` | dreams |
| `hf_image_edit_fast` | `Terminal/Chat` → ToolRegistry → `hf_image_edit_fast(`kwargs`:string, `image_path`?, `prompt`…)` → UI | `kwargs`:string, `image_path`?, `prompt`? | `{ok: bool, result?: any, error?: str}` | `modules/hf_spaces_tools.py` | `scan_modules` | — |
| `hf_image_gen` | `apps/dreams` → ToolRegistry → `hf_image_gen(`kwargs`:string, `prompt`?)` → UI | `kwargs`:string, `prompt`? | `{ok: bool, result?: any, error?: str}` | `modules/hf_spaces_tools.py` | `scan_modules` | dreams |
| `hf_image_upscale` | `Terminal/Chat` → ToolRegistry → `hf_image_upscale(`kwargs`:string, `image_path`?)` → UI | `kwargs`:string, `image_path`? | `{ok: bool, result?: any, error?: str}` | `modules/hf_spaces_tools.py` | `scan_modules` | — |
| `hf_ocr` | `apps/files` → ToolRegistry → `hf_ocr(`kwargs`:string, `file_path`?)` → UI | `kwargs`:string, `file_path`? | `{ok: bool, result?: any, error?: str}` | `modules/hf_spaces_tools.py` | `scan_modules` | files |
| `hf_scene_describe` | `apps/vision` → ToolRegistry → `hf_scene_describe(`kwargs`:string, `image_path`?, `questio…)` → UI | `kwargs`:string, `image_path`?, `question`? | `{ok: bool, result?: any, error?: str}` | `modules/hf_spaces_tools.py` | `scan_modules` | vision |
| `illustrate` | `apps/dreams` → ToolRegistry → `illustrate(`text`:string, `name`?, `model`?, `timeo…)` → UI | `text`:string, `name`?, `model`?, `timeout`? | `{ok: bool, result?: any, error?: str}` | `modules/gaia_dreams_image.py` | `scan_modules` | dreams |
| `image_gen__generate` | `Terminal/Chat` → ToolRegistry → `image_gen__generate(`text`:string, `name`?, `model`?, `width…)` → UI | `text`:string, `name`?, `model`?, `width`?, `height`?, `steps`?, `guidance_scale`?, `seed`?, `negative_prompt`?, `output_dir`?, `init_image`?, `strength`?, `preset`?, `enrich`?, `lcm`? | `{ok: bool, result?: any, error?: str}` | `modules/image_gen.py` | `scan_modules` | — |
| `image_perf__status` | `Terminal/Chat` → ToolRegistry → `image_perf__status(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/image_perf.py` | `scan_modules` | — |
| `index_photos` | `Terminal/Chat` → ToolRegistry → `index_photos(`photos_dir`?, `model`?)` → UI | `photos_dir`?, `model`? | `{ok: bool, result?: any, error?: str}` | `modules/image_rag.py` | `scan_modules` | — |
| `inject_extension` | `Terminal/Chat` → ToolRegistry → `inject_extension(`name`:string, `code`:string)` → UI | `name`:string, `code`:string | `{ok: bool, result?: any, error?: str}` | `modules/cam_ext.py` | `scan_modules` | — |
| `is_recommended_applied` | `Terminal/Chat` → ToolRegistry → `is_recommended_applied(`engine_cos_match`:number)` → UI | `engine_cos_match`:number | `{ok: bool, result?: any, error?: str}` | `modules/face_config.py` | `scan_modules` | — |
| `latest_snapshot` | `Terminal/Chat` → ToolRegistry → `latest_snapshot(`camera`:string, `save_to`?)` → UI | `camera`:string, `save_to`? | `{ok: bool, result?: any, error?: str}` | `modules/frigate_bridge.py` | `scan_modules` | — |
| `learning_resources__tool` | `Terminal/Chat` → ToolRegistry → `learning_resources__tool(`category`?, `tags`?, `returns`?, `examp…)` → UI | `category`?, `tags`?, `returns`?, `examples`?, `deprecated`?, `sandboxed`?, `sandbox_timeout`? | `{ok: bool, result?: any, error?: str}` | `modules/learning_resources.py` | `scan_modules` | — |
| `list_archive` | `Terminal/Chat` → ToolRegistry → `list_archive(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/face_consolidate.py` | `scan_modules` | — |
| `list_cameras` | `apps/vision` → ToolRegistry → `list_cameras(`max_index`?)` → UI | `max_index`? | `{ok: bool, result?: any, error?: str}` | `modules/cam_ext.py` | `scan_modules` | vision |
| `list_images` | `Terminal/Chat` → ToolRegistry → `list_images(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/image_gen.py` | `scan_modules` | — |
| `markitdown_ingest__tool` | `Terminal/Chat` → ToolRegistry → `markitdown_ingest__tool(`category`?, `tags`?, `returns`?, `examp…)` → UI | `category`?, `tags`?, `returns`?, `examples`?, `deprecated`?, `sandboxed`?, `sandbox_timeout`? | `{ok: bool, result?: any, error?: str}` | `modules/markitdown_ingest.py` | `scan_modules` | — |
| `mcp_face_recognize` | `Terminal/Chat` → ToolRegistry → `mcp_face_recognize(`image_base64`:string, `threshold`?)` → UI | `image_base64`:string, `threshold`? | `{ok: bool, result?: any, error?: str}` | `modules/mcp_client.py` | `scan_modules` | — |
| `pdf_tools__tool` | `Terminal/Chat` → ToolRegistry → `pdf_tools__tool(`category`?, `tags`?, `returns`?, `examp…)` → UI | `category`?, `tags`?, `returns`?, `examples`?, `deprecated`?, `sandboxed`?, `sandbox_timeout`? | `{ok: bool, result?: any, error?: str}` | `modules/pdf_tools.py` | `scan_modules` | — |
| `presence_sim` | `Terminal/Chat` → ToolRegistry → `presence_sim(`room`?)` → UI | `room`? | `{ok: bool, result?: any, error?: str}` | `modules/ruview_bridge.py` | `scan_modules` | — |
| `preview_payload` | `Terminal/Chat` → ToolRegistry → `preview_payload(`draft_id`:string)` → UI | `draft_id`:string | `{ok: bool, result?: any, error?: str}` | `modules/oauth_graph.py` | `scan_modules` | — |
| `probe_backend` | `Terminal/Chat` → ToolRegistry → `probe_backend(`backend`:string)` → UI | `backend`:string | `{ok: bool, result?: any, error?: str}` | `modules/image_perf.py` | `scan_modules` | — |
| `publish_detections` | `Terminal/Chat` → ToolRegistry → `publish_detections(`camera`?, `limit`?)` → UI | `camera`?, `limit`? | `{ok: bool, result?: any, error?: str}` | `modules/frigate_bridge.py` | `scan_modules` | — |
| `quality` | `Terminal/Chat` → ToolRegistry → `quality(`image_path`:string)` → UI | `image_path`:string | `{ok: bool, result?: any, error?: str}` | `modules/face_uniface.py` | `scan_modules` | — |
| `query` | `Terminal/Chat` → ToolRegistry → `query(`q`:string, `top_k`?)` → UI | `q`:string, `top_k`? | `{ok: bool, result?: any, error?: str}` | `modules/image_rag.py` | `scan_modules` | — |
| `rag_docs__query` | `Terminal/Chat` → ToolRegistry → `rag_docs__query(`q`:string, `top_k`?)` → UI | `q`:string, `top_k`? | `{ok: bool, result?: any, error?: str}` | `modules/rag_docs.py` | `scan_modules` | — |
| `recommended_threshold` | `apps/vision` → ToolRegistry → `recommended_threshold(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/face_config.py` | `scan_modules` | vision |
| `register_default_contracts` | `Terminal/Chat` → ToolRegistry → `register_default_contracts(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/prompt_contract.py` | `scan_modules` | — |
| `resolve_base` | `Terminal/Chat` → ToolRegistry → `resolve_base(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/crash_guard.py` | `scan_modules` | — |
| `rgpd_erase` | `Terminal/Chat` → ToolRegistry → `rgpd_erase(`user_id`:string)` → UI | `user_id`:string | `{ok: bool, result?: any, error?: str}` | `modules/security_suite.py` | `scan_modules` | — |
| `run_extension` | `Terminal/Chat` → ToolRegistry → `run_extension(`name`:string, `index`?)` → UI | `name`:string, `index`? | `{ok: bool, result?: any, error?: str}` | `modules/cam_ext.py` | `scan_modules` | — |
| `scan` | `apps/connection_hub` → ToolRegistry → `scan(—)` → UI | — | `{ok: bool, result?: any, error?: str}` | `modules/usb_watch.py` | `scan_modules` | connection_hub |
| `set_custom_output_dir` | `Terminal/Chat` → ToolRegistry → `set_custom_output_dir(`dir_path`:string)` → UI | `dir_path`:string | `{ok: bool, result?: any, error?: str}` | `modules/image_gen.py` | `scan_modules` | — |
| `tool` | `Terminal/Chat` → ToolRegistry → `tool(`category`?, `tags`?, `returns`?, `examp…)` → UI | `category`?, `tags`?, `returns`?, `examples`?, `deprecated`?, `sandboxed`?, `sandbox_timeout`? | `{ok: bool, result?: any, error?: str}` | `modules/code_reviewer.py` | `scan_modules` | — |
| `variante_seed` | `Terminal/Chat` → ToolRegistry → `variante_seed(`seed`:integer, `delta`?)` → UI | `seed`:integer, `delta`? | `{ok: bool, result?: any, error?: str}` | `modules/image_quality.py` | `scan_modules` | — |
| `verify` | `Terminal/Chat` → ToolRegistry → `verify(`image_path1`:string, `image_path2`:stri…)` → UI | `image_path1`:string, `image_path2`:string, `threshold`? | `{ok: bool, result?: any, error?: str}` | `modules/face_uniface.py` | `scan_modules` | — |
| `vision_analyze_image` | `Terminal/Chat` → ToolRegistry → `vision_analyze_image(`image_path`:string, `model`?)` → UI | `image_path`:string, `model`? | `{ok: bool, result?: any, error?: str}` | `modules/vision_engine.py` | `scan_modules` | — |

### world (1)

| Outil | Direction | Entrée | Sortie | Fichier | Pipe | Apps |
|---|---|---|---|---|---|---|
| `worldmonitor_brief` | `Autopilot/Chat` → ToolRegistry → `worldmonitor_brief` → `modules.worldmonitor_feed::brief()` → UI | `category`?, `country`? | `{ok: bool, result?: any, error?: str}` | `modules/worldmonitor_feed.py` | `scan_integrations` | — |

## Détail par module (fichier source)

### `modules/unreal_bridge.py` (28 outils)

- **`hermes_review_unreal`** — Revue C++ UE via portail Hermes (cloud superviseur).
  - **Direction** : `apps/studio3d` → ToolRegistry → `hermes_review_unreal` → `hermes_review_unreal` → UI
  - **Entrée** : `code`:string, `context`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: studio3d
- **`hermes_unreal_workflow`** — Pipeline complet : génère → revue Hermes → (optionnel) écriture source.
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `hermes_unreal_workflow` → `hermes_unreal_workflow` → UI
  - **Entrée** : `prompt`:string, `relative_path`?, `class_name`?, `auto_write`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_bridge__hermes_review_unreal`** — Hermes revue C++ Unreal
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_bridge__hermes_review_unreal` → `hermes_review_unreal` → UI
  - **Entrée** : `code`:string, `context`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_bridge__hermes_unreal_workflow`** — Hermes workflow Unreal complet
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_bridge__hermes_unreal_workflow` → `hermes_unreal_workflow` → UI
  - **Entrée** : `prompt`:string, `relative_path`?, `class_name`?, `auto_write`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_bridge__unreal_generate_cpp`** — Unreal générer C++ (Ollama)
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_generate_cpp` → `unreal_generate_cpp` → UI
  - **Entrée** : `prompt`:string, `class_name`?, `file_kind`?, `model`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: ollama · Apps: aucune
- **`unreal_bridge__unreal_import_asset`** — Unreal importe asset (RC)
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_import_asset` → `unreal_import_asset` → UI
  - **Entrée** : `local_path`:string, `destination_path`?, `replace_identical`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: setter · Apps: aucune
- **`unreal_bridge__unreal_list_assets`** — Unreal liste assets (RC)
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_list_assets` → `unreal_list_assets` → UI
  - **Entrée** : `project_path`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: list, getter, setter · Apps: aucune
- **`unreal_bridge__unreal_list_source`** — Unreal lister sources C++
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_list_source` → `unreal_list_source` → UI
  - **Entrée** : `subdir`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: list · Apps: aucune
- **`unreal_bridge__unreal_project_info`** — Unreal info .uproject
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_project_info` → `unreal_project_info` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_bridge__unreal_read_source`** — Unreal lire source
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_read_source` → `unreal_read_source` → UI
  - **Entrée** : `relative_path`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_bridge__unreal_remote_call`** — Unreal Remote Control call
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_remote_call` → `unreal_remote_call` → UI
  - **Entrée** : `object_path`:string, `function_name`:string, `parameters`?, `generate_transaction`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_bridge__unreal_remote_status`** — Unreal Remote Control healthcheck
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_remote_status` → `unreal_remote_status` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: getter · Apps: aucune
- **`unreal_bridge__unreal_spawn_actor`** — Unreal spawn actor (RC)
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_spawn_actor` → `unreal_spawn_actor` → UI
  - **Entrée** : `actor_class`:string, `x`?, `y`?, `z`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_bridge__unreal_status`** — Unreal statut projet + Remote Control
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_status` → `unreal_status` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_bridge__unreal_write_source`** — Unreal écrire source (Trust=0)
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_bridge__unreal_write_source` → `unreal_write_source` → UI
  - **Entrée** : `relative_path`:string, `content`:string, `confirm`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_build`** — Compile le projet via UnrealBuildTool (UBT).
  - **Direction** : `apps/studio3d` → ToolRegistry → `unreal_build(`target`?, `platform`?, `configuration`?)` → UI
  - **Entrée** : `target`?, `platform`?, `configuration`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: studio3d
- **`unreal_editor_command`** — Exécute une commande console UE via Remote Control.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `unreal_editor_command(`command`:string)` → UI
  - **Entrée** : `command`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`unreal_generate_cpp`** — Génère du C++ UE via Ollama (étape locale du workflow Hermes).
  - **Direction** : `apps/studio3d` → ToolRegistry → `unreal_generate_cpp` → `unreal_generate_cpp` → UI
  - **Entrée** : `prompt`:string, `class_name`?, `file_kind`?, `model`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: ollama · Apps: studio3d
- **`unreal_import_asset`** — Importe un asset (FBX/GLTF/texture) via Remote Control Web API.
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_import_asset` → `unreal_import_asset` → UI
  - **Entrée** : `local_path`:string, `destination_path`?, `replace_identical`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: setter · Apps: aucune
- **`unreal_list_assets`** — Liste les assets d'un dossier blueprint (/Game/...).
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_list_assets` → `unreal_list_assets` → UI
  - **Entrée** : `project_path`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: list, getter, setter · Apps: aucune
- **`unreal_list_source`** — Liste les sources C++ du module (Source/).
  - **Direction** : `apps/studio3d` → ToolRegistry → `unreal_list_source` → `unreal_list_source` → UI
  - **Entrée** : `subdir`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: list · Apps: studio3d
- **`unreal_project_info`** — Lit le .uproject (modules, version moteur).
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_project_info` → `unreal_project_info` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_read_source`** — Lit un fichier source sous Source/ (lecture seule, Trust=0 safe).
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_read_source` → `unreal_read_source` → UI
  - **Entrée** : `relative_path`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_remote_call`** — Appelle une fonction UObject via Remote Control Web API (éditeur ouvert).
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_remote_call` → `unreal_remote_call` → UI
  - **Entrée** : `object_path`:string, `function_name`:string, `parameters`?, `generate_transaction`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_remote_status`** — Healthcheck du Remote Control Web API (V56).
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_remote_status` → `unreal_remote_status` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: getter · Apps: aucune
- **`unreal_spawn_actor`** — Fait apparaître un actor C++ existant via Remote Control (V54).
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_spawn_actor` → `unreal_spawn_actor` → UI
  - **Entrée** : `actor_class`:string, `x`?, `y`?, `z`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`unreal_status`** — État du pont Unreal (projet, Remote Control, moteur).
  - **Direction** : `apps/studio3d` → ToolRegistry → `unreal_status` → `unreal_status` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: studio3d
- **`unreal_write_source`** — Écrit un fichier source — mutatif, confirm=True requis (Trust=0).
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `unreal_write_source` → `unreal_write_source` → UI
  - **Entrée** : `relative_path`:string, `content`:string, `confirm`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune

### `modules/oauth_graph.py` (17 outils)

- **`build_send_payload`** — Construit le JSON sendMail Graph.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `build_send_payload(`to`:string, `subject`:string, `body`:st…)` → UI
  - **Entrée** : `to`:string, `subject`:string, `body`:string, `attachments`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: messaging, microsoft_graph · Apps: aucune
- **`forward_message`** — Transfère un message (Trust=0).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `forward_message(`message_id`:string, `to`:string, `comme…)` → UI
  - **Entrée** : `message_id`:string, `to`:string, `comment`?, `confirm_token`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`list_attachments`** — Liste les pièces jointes d'un message.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `list_attachments(`message_id`:string)` → UI
  - **Entrée** : `message_id`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`list_folders`** — Dossiers Graph supportés (v1.1.1).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `list_folders(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list, microsoft_graph · Apps: aucune
- **`list_graph_drafts`** — Brouillons sur le serveur Graph.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `list_graph_drafts(`limit`?)` → UI
  - **Entrée** : `limit`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list, microsoft_graph · Apps: aucune
- **`list_messages`** — Liste les messages d'un dossier Graph (lecture seule).
  - **Direction** : `apps/mail` → ToolRegistry → `list_messages(`limit`?, `folder`?)` → UI
  - **Entrée** : `limit`?, `folder`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list, microsoft_graph · Apps: mail
- **`mark_read`** — Marque un message lu / non lu (PATCH).
  - **Direction** : `apps/mail` → ToolRegistry → `mark_read(`message_id`:string, `is_read`?)` → UI
  - **Entrée** : `message_id`:string, `is_read`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: mail
- **`oauth_graph__delete_message`** — Supprime un message Graph (Trust=0 : jeton obligatoire).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `oauth_graph__delete_message(`message_id`:string, `confirm_token`?, `…)` → UI
  - **Entrée** : `message_id`:string, `confirm_token`?, `folder`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: microsoft_graph · Apps: aucune
- **`oauth_graph__get_message`** — Détail d'un message (corps inclus).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `oauth_graph__get_message(`message_id`:string)` → UI
  - **Entrée** : `message_id`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`preview_payload`** — Retourne le payload Graph sans envoi (aperçu debug).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `preview_payload(`draft_id`:string)` → UI
  - **Entrée** : `draft_id`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: microsoft_graph · Apps: aucune
- **`profile`** — Profil du compte Microsoft connecté.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `profile(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`reply_message`** — Répond à un message (Trust=0).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `reply_message(`message_id`:string, `body`:string, `con…)` → UI
  - **Entrée** : `message_id`:string, `body`:string, `confirm_token`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`search_messages`** — Recherche OData $search dans la boîte.
  - **Direction** : `apps/mail` → ToolRegistry → `search_messages(`query`:string, `limit`?)` → UI
  - **Entrée** : `query`:string, `limit`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: mail
- **`send_draft`** — Envoie un brouillon local via Microsoft Graph.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `send_draft(`draft_id`:string, `confirm_token`?)` → UI
  - **Entrée** : `draft_id`:string, `confirm_token`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: messaging, microsoft_graph · Apps: aucune
- **`send_mail`** — Envoie un courriel via Microsoft Graph (Trust=0 : jeton obligatoire).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `send_mail(`to`:string, `subject`:string, `body`:st…)` → UI
  - **Entrée** : `to`:string, `subject`:string, `body`:string, `confirm_token`?, `draft_id`?, `attachments`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: messaging, microsoft_graph · Apps: aucune
- **`sync_graph_drafts_to_local`** — Synchronise les brouillons Graph vers _DRAFTS locaux (miroir lecture).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `sync_graph_drafts_to_local(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: microsoft_graph · Apps: aucune
- **`unread_count`** — Nombre de messages non lus dans un dossier.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `unread_count(`folder`?)` → UI
  - **Entrée** : `folder`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/hf_spaces_tools.py` (12 outils)

- **`gaia_os_stack`** — Matrice 21 apps : statut local + Spaces complémentaires.
  - **Direction** : `apps/health` → ToolRegistry → `gaia_os_stack(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: health
- **`hf_image_edit`** — Édition image cloud (app Rêves · Omni-Image-Editor).
  - **Direction** : `apps/dreams` → ToolRegistry → `hf_image_edit(`kwargs`:string, `image_path`?, `prompt`…)` → UI
  - **Entrée** : `kwargs`:string, `image_path`?, `prompt`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: dreams
- **`hf_image_edit_fast`** — Édition image rapide fallback (FireRed).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `hf_image_edit_fast(`kwargs`:string, `image_path`?, `prompt`…)` → UI
  - **Entrée** : `kwargs`:string, `image_path`?, `prompt`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`hf_image_gen`** — Génération image cloud (app Rêves).
  - **Direction** : `apps/dreams` → ToolRegistry → `hf_image_gen(`kwargs`:string, `prompt`?)` → UI
  - **Entrée** : `kwargs`:string, `prompt`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: dreams
- **`hf_image_upscale`** — Upscale / watermark removal (app Rêves · Omni-Image-Editor).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `hf_image_upscale(`kwargs`:string, `image_path`?)` → UI
  - **Entrée** : `kwargs`:string, `image_path`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`hf_mesh_3d`** — Image → mesh 3D (app 3D · TRELLIS.2).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `hf_mesh_3d(`kwargs`:string, `image_path`?)` → UI
  - **Entrée** : `kwargs`:string, `image_path`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: mesh · Apps: aucune
- **`hf_ocr`** — OCR PDF/image → texte (app Fichiers · M8).
  - **Direction** : `apps/files` → ToolRegistry → `hf_ocr(`kwargs`:string, `file_path`?)` → UI
  - **Entrée** : `kwargs`:string, `file_path`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: ocr, pdf · Apps: files
- **`hf_scene_describe`** — Description scène / VQA (app Vision · Mage-VL).
  - **Direction** : `apps/vision` → ToolRegistry → `hf_scene_describe(`kwargs`:string, `image_path`?, `questio…)` → UI
  - **Entrée** : `kwargs`:string, `image_path`?, `question`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: vision
- **`hf_trace_donate`** — Lien export traces Gaia → trace-commons.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `hf_trace_donate(`kwargs`:string)` → UI
  - **Entrée** : `kwargs`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`hf_transcribe`** — STT fallback (app Voix).
  - **Direction** : `apps/voice` → ToolRegistry → `hf_transcribe(`kwargs`:string, `audio_path`?)` → UI
  - **Entrée** : `kwargs`:string, `audio_path`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: stt · Apps: voice
- **`hf_tts`** — TTS fallback (app Voix).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `hf_tts(`kwargs`:string, `text`?)` → UI
  - **Entrée** : `kwargs`:string, `text`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: tts · Apps: aucune
- **`stack_for_app`** — Détail fonctionnel d'une app.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `stack_for_app(`app_id`:string)` → UI
  - **Entrée** : `app_id`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/daily_agent.py` (10 outils)

- **`agenda_add`** — Ajoute une entree agenda. heure 'HH:MM' validee par regex ou None.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `agenda_add(`texte`:string, `heure`?, `categorie`?, …)` → UI
  - **Entrée** : `texte`:string, `heure`?, `categorie`?, `priorite`?, `rappel`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`agenda_dedup`** — Nettoie le fichier agenda.json des doublons par 'id' (idempotent).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `agenda_dedup(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`agenda_del`** — Supprime une entree par id (int). Retourne True si supprime.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `agenda_del(`item_id`:string)` → UI
  - **Entrée** : `item_id`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`agenda_due_now`** — Entrees dont heure == maintenant (HH:MM). Marque fait pour eviter le
  - **Direction** : `Terminal/Chat` → ToolRegistry → `agenda_due_now(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`agenda_list`** — Retourne l'agenda, deduplique par 'id' (garde l'entree la plus recente
  - **Direction** : `Terminal/Chat` → ToolRegistry → `agenda_list(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`agenda_toggle`** — Bascule l'etat 'fait' d'une entree. Retourne le nouvel etat ou None.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `agenda_toggle(`item_id`:string)` → UI
  - **Entrée** : `item_id`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`agenda_update`** — Met a jour texte/heure/categorie/priorite d'une entree. Retourne l'item ou None.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `agenda_update(`item_id`:string, `texte`?, `heure`?, `c…)` → UI
  - **Entrée** : `item_id`:string, `texte`?, `heure`?, `categorie`?, `priorite`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`ask_agent`** — Consigne -> LLM (M3). Consigne en role user via voice_respond (trust=0).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `ask_agent(`consigne`:string)` → UI
  - **Entrée** : `consigne`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: voice, agent · Apps: aucune
- **`log_presence`** — Append atomique d'une ligne JSON horodatee (R4).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `log_presence(`name`:string, `event`:string, `ts`?)` → UI
  - **Entrée** : `name`:string, `event`:string, `ts`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`tts_say`** — Speak serilis (lock global) : evite collisions sur out.wav et sort du
  - **Direction** : `Terminal/Chat` → ToolRegistry → `tts_say(`text`:string)` → UI
  - **Entrée** : `text`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: tts · Apps: aucune

### `modules/mcp_server.py` (10 outils)

- **`evaluate_answer`** — Évaluateur M14 (Juge/Avocat/Évaluateur).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `evaluate_answer(`question`:string, `answer`:string)` → UI
  - **Entrée** : `question`:string, `answer`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: evaluation · Apps: aucune
- **`face_recognize`** — Reconnaissance faciale via face_engine.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `face_recognize(`image_base64`:string, `threshold`?)` → UI
  - **Entrée** : `image_base64`:string, `threshold`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: face · Apps: aucune
- **`generate_response`** — Génération LLM lourde sur Puissance (4070 Ti).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `generate_response(`prompt`:string, `model`?)` → UI
  - **Entrée** : `prompt`:string, `model`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`get_config`** — Accès config gaia_common partagée.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `get_config(`key`:string)` → UI
  - **Entrée** : `key`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`hermes_review_unreal_mcp`** — Revue C++ Unreal via portail Hermes.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `hermes_review_unreal_mcp(`code`:string, `context`?)` → UI
  - **Entrée** : `code`:string, `context`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`info`** — Statut MCP server (contrat gaia_common).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `info(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`judge_prompt`** — Prompt contractuel pour Juge M14.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `judge_prompt(`question`:string, `answer`:string)` → UI
  - **Entrée** : `question`:string, `answer`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`rag_search`** — Recherche RAG centralisée (memory_store).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `rag_search(`query`:string, `k`?)` → UI
  - **Entrée** : `query`:string, `k`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: rag · Apps: aucune
- **`unreal_generate_cpp_mcp`** — Génère du C++ UE5 via Ollama (workflow Hermes).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `unreal_generate_cpp_mcp(`prompt`:string, `class_name`?)` → UI
  - **Entrée** : `prompt`:string, `class_name`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: ollama · Apps: aucune
- **`unreal_status_mcp`** — Statut pont Unreal Engine (projet + Remote Control).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `unreal_status_mcp(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/gaia_trace_export.py` (9 outils)

- **`actions_to_messages`** — Convertit l'historique agent_loop en lignes STS.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `actions_to_messages(`actions`:string, `goal`?, `reasoning`?,…)` → UI
  - **Entrée** : `actions`:string, `goal`?, `reasoning`?, `model`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: agent · Apps: aucune
- **`anonymize_text`** — Retire secrets, emails, chemins Gaia et IPs cluster.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `anonymize_text(`text`:string, `extra_paths`?)` → UI
  - **Entrée** : `text`:string, `extra_paths`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: email · Apps: aucune
- **`export_agent_state`** — Exporte AgentState (session_id + action_history).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `export_agent_state(`state`:string, `goal`?, `model`?)` → UI
  - **Entrée** : `state`:string, `goal`?, `model`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: agent · Apps: aucune
- **`export_cycle_result`** — Exporte le retour de agent_loop.run_cycle() ou tick().
  - **Direction** : `Terminal/Chat` → ToolRegistry → `export_cycle_result(`result`:object, `session_id`?, `model`?)` → UI
  - **Entrée** : `result`:object, `session_id`?, `model`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: agent · Apps: aucune
- **`export_cycle_to_file`** — Export fichier prêt pour revue locale ou upload HF.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `export_cycle_to_file(`result`:object, `out_dir`?, `session_id…)` → UI
  - **Entrée** : `result`:object, `out_dir`?, `session_id`?, `model`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`load_filters`** — Charge config/agent_trace_filters.json.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `load_filters(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: agent · Apps: aucune
- **`message_line`** — Une ligne message STS-Format.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `message_line(`role`:string, `content`:string, `tool_c…)` → UI
  - **Entrée** : `role`:string, `content`:string, `tool_calls`?, `tool_call_id`?, `reasoning_content`?, `model`?, `timestamp_ms`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`session_header`** — Ligne d'en-tête STS-Format.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `session_header(`session_id`?, `name`?, `goal`?, `trust0…)` → UI
  - **Entrée** : `session_id`?, `name`?, `goal`?, `trust0`?, `version`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`write_trace_jsonl`** — Écrit un fichier JSONL STS-Format.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `write_trace_jsonl(`path`:string, `lines`:object, `mkdir`?)` → UI
  - **Entrée** : `path`:string, `lines`:object, `mkdir`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/network_devices.py` (9 outils)

- **`connected_devices`** — Appareils reellement connectes au LAN (IP + MAC + nom si resolu).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `connected_devices(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`identify_device`** — Interroge un appareil (IP): hostname + MAC + fabricant (OUI local).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `identify_device(`ip`:string)` → UI
  - **Entrée** : `ip`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`intrusions`** — Compare les appareils connectes a la whitelist.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `intrusions(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`mark_known`** — Ajoute un MAC a la whitelist de confiance (action user uniquement).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `mark_known(`mac`:string)` → UI
  - **Entrée** : `mac`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`wifi_connect`** — Connecte au SSID. En SIM, persiste l'etat; sous Windows utilise netsh.
  - **Direction** : `apps/connection_hub` → ToolRegistry → `wifi_connect(`ssid`:string, `password`?, `force`?, `c…)` → UI
  - **Entrée** : `ssid`:string, `password`?, `force`?, `confirm_token`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: wifi · Apps: connection_hub
- **`wifi_disconnect`** — Deconnecte la carte Wi-Fi.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `wifi_disconnect(`force`?, `confirm_token`?)` → UI
  - **Entrée** : `force`?, `confirm_token`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: wifi · Apps: aucune
- **`wifi_networks`** — Compat: retourne le meme contrat normalise que wifi_scan().
  - **Direction** : `Terminal/Chat` → ToolRegistry → `wifi_networks(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: scanner, wifi · Apps: aucune
- **`wifi_scan`** — Liste les réseaux Wi-Fi visibles.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `wifi_scan(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list, scanner, wifi · Apps: aucune
- **`wifi_status`** — Etat de la connexion Wi-Fi active (SSID, signal, etat).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `wifi_status(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: wifi · Apps: aucune

### `modules/ruview_bridge.py` (9 outils)

- **`claim_check`** — Lint text for untagged / overstated sensing accuracy claims.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `claim_check(`text`?)` → UI
  - **Entrée** : `text`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`node_monitor`** — Assert CSI flowing — real backend checks serial, sim reports none.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `node_monitor(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`onboard`** — Pick RuView onboarding path (docker-demo\|repo-build\|live-esp32).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `onboard(`path`?)` → UI
  - **Entrée** : `path`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`presence`** — Présence CSI réelle (ESP32). SIM seulement si GAIA_ALLOW_SIM=1.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `presence(`room`?)` → UI
  - **Entrée** : `room`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`presence_real`** — Présence réelle depuis ESP32 CSI. Erreur honnête si pas de matériel.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `presence_real(`room`?)` → UI
  - **Entrée** : `room`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`presence_sim`** — Simulate coarse WiFi presence for a room (not camera).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `presence_sim(`room`?)` → UI
  - **Entrée** : `room`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: camera, wifi · Apps: aucune
- **`ruview_bridge__status`** — RuView bridge status.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `ruview_bridge__status(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`ruview_claim_check`** — RuView claim-check
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `ruview_claim_check` → `claim_check` → UI
  - **Entrée** : `text`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`ruview_presence`** — RuView présence CSI
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `ruview_presence` → `presence` → UI
  - **Entrée** : `room`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune

### `modules/bluetooth_devices.py` (8 outils)

- **`bluetooth_backend`** — Retourne le backend Bluetooth actif ('sim' ou 'windows').
  - **Direction** : `Terminal/Chat` → ToolRegistry → `bluetooth_backend(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: bluetooth · Apps: aucune
- **`bluetooth_devices`** — Expose les périphériques avec addr/pair/connect/sync.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `bluetooth_devices(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: bluetooth · Apps: aucune
- **`bt_connect`** — Connecter un appareil Bluetooth. force=True contourne avec avertissement.
  - **Direction** : `apps/connection_hub` → ToolRegistry → `bt_connect(`addr`?, `force`?, `address`?, `device`?…)` → UI
  - **Entrée** : `addr`?, `force`?, `address`?, `device`?, `name`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: bluetooth · Apps: connection_hub
- **`bt_disconnect`** — Déconnecter un (ou tous les) appareil(s) Bluetooth. force=True avec avertissement.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `bt_disconnect(`addr`?, `force`?, `address`?, `device`?…)` → UI
  - **Entrée** : `addr`?, `force`?, `address`?, `device`?, `name`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: bluetooth · Apps: aucune
- **`bt_pair`** — Appaire un appareil Bluetooth. force=True contourne avec avertissement.
  - **Direction** : `apps/connection_hub` → ToolRegistry → `bt_pair(`addr`?, `force`?, `address`?, `device`?…)` → UI
  - **Entrée** : `addr`?, `force`?, `address`?, `device`?, `name`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: bluetooth · Apps: connection_hub
- **`bt_scan`** — Scan Bluetooth : liste les appareils visibles (Windows réel).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `bt_scan(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list, scanner, bluetooth · Apps: aucune
- **`bt_status`** — État Bluetooth : powered, connected, paired_count, backend.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `bt_status(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: bluetooth · Apps: aucune
- **`bt_sync`** — Synchronise un appareil Bluetooth appairé. force=True avec avertissement.
  - **Direction** : `apps/connection_hub` → ToolRegistry → `bt_sync(`addr`?, `force`?, `address`?, `device`?…)` → UI
  - **Entrée** : `addr`?, `force`?, `address`?, `device`?, `name`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: bluetooth · Apps: connection_hub

### `modules/email_client.py` (8 outils)

- **`confirm_send`** — EXECUTE l'envoi (apres validation humaine uniquement).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `confirm_send(`draft_id`:string, `confirm_token`?)` → UI
  - **Entrée** : `draft_id`:string, `confirm_token`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: messaging · Apps: aucune
- **`delete_message`** — Suppression — Graph ou IMAP selon config (Trust=0).
  - **Direction** : `apps/mail` → ToolRegistry → `delete_message(`msg_id`:string, `folder`?, `confirm_tok…)` → UI
  - **Entrée** : `msg_id`:string, `folder`?, `confirm_token`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: microsoft_graph · Apps: mail
- **`draft`** — Prepare un brouillon. Stocke en memoire (pas d'envoi). Retourne draft_id.
  - **Direction** : `apps/mail` → ToolRegistry → `draft(`to`:string, `subject`:string, `body`:st…)` → UI
  - **Entrée** : `to`:string, `subject`:string, `body`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: mail
- **`encrypt`** — Alias public pour stockage OAuth (oauth_qr).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `encrypt(`plain`:string)` → UI
  - **Entrée** : `plain`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: security, oauth · Apps: aucune
- **`extract_draft_id`** — Extrait draft_id depuis réponse draft (top-level ou nested result).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `extract_draft_id(`res`:object)` → UI
  - **Entrée** : `res`:object → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`get_message`** — Détail message — Graph si connecté, sinon non disponible en IMAP v1.0.
  - **Direction** : `apps/mail` → ToolRegistry → `get_message(`message_id`:string)` → UI
  - **Entrée** : `message_id`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter, microsoft_graph · Apps: mail
- **`save_credentials`** — Teste puis stocke (chiffre) les identifiants. JAMAIS en clair.
  - **Direction** : `apps/mail` → ToolRegistry → `save_credentials(`email_addr`:string, `app_password`:stri…)` → UI
  - **Entrée** : `email_addr`:string, `app_password`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: mail
- **`test_connection`** — Teste la connexion IMAP Gmail. Retourne {ok, error?}.
  - **Direction** : `apps/mail` → ToolRegistry → `test_connection(`email_addr`:string, `app_password`:stri…)` → UI
  - **Entrée** : `email_addr`:string, `app_password`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: mail

### `modules/pdf_tools.py` (8 outils)

- **`pdf_extract_text`** — Extrait le texte d'un PDF (via PyMuPDF/fitz).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `pdf_extract_text(`pdf_path`:string, `pages`?, `output_pat…)` → UI
  - **Entrée** : `pdf_path`:string, `pages`?, `output_path`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list, pdf · Apps: aucune
- **`pdf_info`** — Métadonnées et info d'un PDF.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `pdf_info(`pdf_path`:string)` → UI
  - **Entrée** : `pdf_path`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: security, pdf · Apps: aucune
- **`pdf_merge`** — Fusionne plusieurs PDF en un seul.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `pdf_merge(`input_paths`:object, `output_path`:stri…)` → UI
  - **Entrée** : `input_paths`:object, `output_path`:string, `bookmarks`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list, pdf · Apps: aucune
- **`pdf_ocr`** — OCR sur PDF (images scannées) via pymupdf + tesseract (marker-pdf fallback).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `pdf_ocr(`pdf_path`:string, `output_path`?, `lang…)` → UI
  - **Entrée** : `pdf_path`:string, `output_path`?, `language`?, `dpi`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: ocr, scanner, pdf · Apps: aucune
- **`pdf_secure`** — Chiffre/protege un PDF (mots de passe + permissions).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `pdf_secure(`pdf_path`:string, `output_path`:string,…)` → UI
  - **Entrée** : `pdf_path`:string, `output_path`:string, `user_password`?, `owner_password`?, `permissions`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: security, pdf · Apps: aucune
- **`pdf_split`** — Split un PDF en fichiers séparés.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `pdf_split(`pdf_path`:string, `output_dir`:string, …)` → UI
  - **Entrée** : `pdf_path`:string, `output_dir`:string, `pattern`?, `ranges`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list, pdf · Apps: aucune
- **`pdf_to_images`** — Convertit pages PDF en images (PNG/JPG).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `pdf_to_images(`pdf_path`:string, `output_dir`:string, …)` → UI
  - **Entrée** : `pdf_path`:string, `output_dir`:string, `dpi`?, `fmt`?, `pages`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list, pdf · Apps: aucune
- **`pdf_tools__tool`** — Décorateur pour enregistrer une fonction comme outil Gaia.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `pdf_tools__tool(`category`?, `tags`?, `returns`?, `examp…)` → UI
  - **Entrée** : `category`?, `tags`?, `returns`?, `examples`?, `deprecated`?, `sandboxed`?, `sandbox_timeout`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: ocr, scanner, pdf · Apps: aucune

### `modules/security_suite.py` (8 outils)

- **`audit_export`** — Exporte le journal immuable (V198).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `audit_export(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`pentest`** — Lance un pentest automatisé (V184).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `pentest(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`recovery_offline`** — Vérifie le mode dégradé offline (V193).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `recovery_offline(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`rgpd_erase`** — Efface les données d'un utilisateur (RGPD droit à l'oubli).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `rgpd_erase(`user_id`:string)` → UI
  - **Entrée** : `user_id`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: face · Apps: aucune
- **`rgpd_export`** — Exporte toutes les données d'un utilisateur (RGPD art. 20).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `rgpd_export(`user_id`:string)` → UI
  - **Entrée** : `user_id`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`run_security_suite`** — Exécute la suite sécurité complète.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `run_security_suite(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`sandbox_verify`** — Vérifie la signature d'un plugin (V197).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `sandbox_verify(`plugin_path`:string)` → UI
  - **Entrée** : `plugin_path`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`vault_rotate`** — Rotation automatique d'un secret (vault local).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `vault_rotate(`secret_key`:string)` → UI
  - **Entrée** : `secret_key`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/backup_encryption.py` (7 outils)

- **`decrypt_bytes`** — Déchiffre (salt+iv+ct) -> octets originaux. None si échec.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `decrypt_bytes(`blob`:string, `key`?)` → UI
  - **Entrée** : `blob`:string, `key`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: security · Apps: aucune
- **`decrypt_file`** — Déchiffre un .enc -> fichier original. Retourne chemin ou None.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `decrypt_file(`src`:string, `dst`?, `key`?)` → UI
  - **Entrée** : `src`:string, `dst`?, `key`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: security · Apps: aucune
- **`derive_key`** — Dérive une clé 32 octets depuis un secret utilisateur.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `derive_key(`secret`:string, `salt`?, `iterations`?)` → UI
  - **Entrée** : `secret`:string, `salt`?, `iterations`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`encrypt_bytes`** — Chiffre des octets -> ciphertext (salt+iv+ct). None si pas de clé/erreur.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `encrypt_bytes(`data`:string, `key`?)` → UI
  - **Entrée** : `data`:string, `key`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: security · Apps: aucune
- **`encrypt_dir`** — Chiffre récursivement un dossier, préserve l'arborescence.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `encrypt_dir(`src_dir`:string, `dst_dir`?, `key`?)` → UI
  - **Entrée** : `src_dir`:string, `dst_dir`?, `key`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: security · Apps: aucune
- **`encrypt_file`** — Chiffre un fichier -> `dst` (.enc). Retourne le chemin dst ou None.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `encrypt_file(`src`:string, `dst`?, `key`?)` → UI
  - **Entrée** : `src`:string, `dst`?, `key`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: security · Apps: aucune
- **`status`** — État du module — offline-safe, jamais d'exposé au cloud.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `status(`key`?)` → UI
  - **Entrée** : `key`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/cam_ext.py` (7 outils)

- **`camera_status`** — Etat d'une camera (ouverte, resolution, fps).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `camera_status(`index`?)` → UI
  - **Entrée** : `index`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: camera · Apps: aucune
- **`extension_status`** — Etat des extensions (toutes si name vide).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `extension_status(`name`?)` → UI
  - **Entrée** : `name`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`flash_firmware`** — Reflashe le firmware d'une camera avec un binaire signe local.
  - **Direction** : `apps/connection_hub` → ToolRegistry → `flash_firmware(`index`?, `firmware`?)` → UI
  - **Entrée** : `index`?, `firmware`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: camera · Apps: connection_hub
- **`inject_extension`** — Injecte une extension (script Python sandboxe) pour piloter la camera a distance.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `inject_extension(`name`:string, `code`:string)` → UI
  - **Entrée** : `name`:string, `code`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: camera · Apps: aucune
- **`list_cameras`** — Liste les cameras disponibles (delegate devices.list_cameras).
  - **Direction** : `apps/vision` → ToolRegistry → `list_cameras(`max_index`?)` → UI
  - **Entrée** : `max_index`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: camera, list · Apps: vision
- **`run_extension`** — Demarre une extension en boucle (lit la camera, passe frame a l'extension).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `run_extension(`name`:string, `index`?)` → UI
  - **Entrée** : `name`:string, `index`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: camera · Apps: aucune
- **`stop_extension`** — Arrete une extension distante.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `stop_extension(`name`:string)` → UI
  - **Entrée** : `name`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/code_review_graph_bridge.py` (7 outils)

- **`build_or_update`** — Build or update structural code graph (inventory réel des .py).
  - **Direction** : `apps/codegraph` → ToolRegistry → `build_or_update(`path`?)` → UI
  - **Entrée** : `path`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: microsoft_graph · Apps: codegraph
- **`code_review_graph_bridge__status`** — CRG bridge status.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `code_review_graph_bridge__status(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`crg_build`** — Code Review Graph build
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `crg_build` → `build_or_update` → UI
  - **Entrée** : `path`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: microsoft_graph · Apps: aucune
- **`crg_impact`** — Code Review Graph impact
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `crg_impact` → `get_impact_radius` → UI
  - **Entrée** : `files`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`get_impact_radius`** — Blast radius of changed files (SIM heuristic by directory).
  - **Direction** : `apps/codegraph` → ToolRegistry → `get_impact_radius(`files`?)` → UI
  - **Entrée** : `files`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter · Apps: codegraph
- **`get_minimal_context`** — Ultra-compact context (~100 tokens).
  - **Direction** : `apps/codegraph` → ToolRegistry → `get_minimal_context(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter · Apps: codegraph
- **`get_review_context`** — Compact review context for agent.
  - **Direction** : `apps/codegraph` → ToolRegistry → `get_review_context(`files`?)` → UI
  - **Entrée** : `files`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter, agent · Apps: codegraph

### `modules/openship_deploy.py` (7 outils)

- **`openship_deploy`** — Deploy réel SSH/rsync si configuré. SIM uniquement si GAIA_ALLOW_SIM=1.
  - **Direction** : `apps/deploy` → ToolRegistry → `openship_deploy` → `openship_deploy` → UI
  - **Entrée** : `project_id`?, `note`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: ssh · Apps: deploy
- **`openship_deploy__openship_deploy`** — Openship deploy SIM (Autopilot)
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `openship_deploy__openship_deploy` → `openship_deploy` → UI
  - **Entrée** : `project_id`?, `note`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: ssh · Apps: aucune
- **`openship_deploy__openship_list`** — Openship lister projets
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `openship_deploy__openship_list` → `openship_list` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: list · Apps: aucune
- **`openship_deploy__openship_status`** — Openship status projet
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `openship_deploy__openship_status` → `openship_status` → UI
  - **Entrée** : `project_id`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`openship_deploy__status`** — Openship bridge status.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `openship_deploy__status(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`openship_list`** — List Openship projects (SIM).
  - **Direction** : `apps/deploy` → ToolRegistry → `openship_list` → `openship_list` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: list · Apps: deploy
- **`openship_status`** — Status of one project.
  - **Direction** : `apps/deploy` → ToolRegistry → `openship_status` → `openship_status` → UI
  - **Entrée** : `project_id`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: deploy

### `modules/autonomy_suite.py` (6 outils)

- **`behavioral_companion`** — Compagnon qui s'adapte à l'état utilisateur (V243).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `behavioral_companion(`user_state`:string)` → UI
  - **Entrée** : `user_state`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`feedback_lora`** — Auto-entraînement LoRA depuis feedback (V244).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `feedback_lora(`feedback`:string)` → UI
  - **Entrée** : `feedback`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`loop_engineering_v2`** — Boucle agentique avec RTOC (Red-Green-Refactor-Observation) + anti-stagnation.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `loop_engineering_v2(`task`:string, `max_iter`?)` → UI
  - **Entrée** : `task`:string, `max_iter`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: agent · Apps: aucune
- **`predictive_planner`** — Planifie des tâches basées sur les habitudes (ML offline sklearn/torch).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `predictive_planner(`events`:object)` → UI
  - **Entrée** : `events`:object → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`run_autonomy`** — Exécute une boucle d'autonomie complète.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `run_autonomy(`task`:string, `user_state`?)` → UI
  - **Entrée** : `task`:string, `user_state`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`specialized_agent`** — Agent spécialisé offline (code/debug via qwen2.5-coder, V245).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `specialized_agent(`goal`:string)` → UI
  - **Entrée** : `goal`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: agent · Apps: aucune

### `modules/crash_guard.py` (6 outils)

- **`crash_log_path`** — Chemin du log de crash (sans créer le fichier).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `crash_log_path(`log_path`?)` → UI
  - **Entrée** : `log_path`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`install_crash_guard`** — Installe la garde anti-crash. Idempotent, ne lève jamais.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `install_crash_guard(`log_path`?)` → UI
  - **Entrée** : `log_path`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`is_installed`** — Vrai si la garde est active dans ce processus.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `is_installed(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`resolve_base`** — Racine des données Gaia, sans jamais coder de chemin en dur.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `resolve_base(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: detection · Apps: aucune
- **`uninstall_crash_guard`** — Restaure les hooks d'origine (tests / réinstallation propre).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `uninstall_crash_guard(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`write_crash`** — Écrit un bloc de crash lisible dans le log et retourne son chemin.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `write_crash(`exc_type`:string, `exc_value`:string, `…)` → UI
  - **Entrée** : `exc_type`:string, `exc_value`:string, `exc_tb`:string, `origin`?, `log_path`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/hf_spaces_bridge.py` (6 outils)

- **`agents_md_url`** — URL agents.md d'un Space Gradio.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `agents_md_url(`space_id`:string)` → UI
  - **Entrée** : `space_id`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: agent · Apps: aucune
- **`call_space_stub`** — Placeholder — implémentation v2.1 : parser agents.md + gradio_api/call.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `call_space_stub(`space_id`:string, `kwargs`:string, `end…)` → UI
  - **Entrée** : `space_id`:string, `kwargs`:string, `endpoint`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: agent · Apps: aucune
- **`describe_space`** — Métadonnées locales + URLs d'appel (sans requête réseau si disabled).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `describe_space(`space_id`:string)` → UI
  - **Entrée** : `space_id`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`fetch_agents_md`** — Télécharge agents.md (opt-in cloud).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `fetch_agents_md(`space_id`:string, `timeout`?)` → UI
  - **Entrée** : `space_id`:string, `timeout`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: agent · Apps: aucune
- **`list_recommended`** — Liste les Spaces filtrés pour Gaia.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `list_recommended(`priority`?)` → UI
  - **Entrée** : `priority`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`mcp_sse_url`** — URL MCP SSE typique d'un Space (convention HF).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `mcp_sse_url(`space_id`:string)` → UI
  - **Entrée** : `space_id`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/mcp_client.py` (6 outils)

- **`get_mcp_client`** — Singleton thread-safe pour le client MCP.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `get_mcp_client(`server_url`?)` → UI
  - **Entrée** : `server_url`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`mcp_evaluate_answer`** — Auto-évaluation via MCP.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `mcp_evaluate_answer(`question`:string, `answer`:string)` → UI
  - **Entrée** : `question`:string, `answer`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: evaluation · Apps: aucune
- **`mcp_face_recognize`** — Reconnaissance faciale via MCP.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `mcp_face_recognize(`image_base64`:string, `threshold`?)` → UI
  - **Entrée** : `image_base64`:string, `threshold`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: face · Apps: aucune
- **`mcp_generate_response`** — Génération LLM via MCP.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `mcp_generate_response(`prompt`:string, `model`?)` → UI
  - **Entrée** : `prompt`:string, `model`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`mcp_get_config`** — Récupère une config via MCP resource.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `mcp_get_config(`key`:string)` → UI
  - **Entrée** : `key`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`mcp_rag_search`** — Recherche RAG via MCP (fallback local si dispo).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `mcp_rag_search(`query`:string, `k`?)` → UI
  - **Entrée** : `query`:string, `k`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: rag · Apps: aucune

### `modules/mount_smb.py` (6 outils)

- **`is_mounted`** — True si `target` (share UNC ou lettre) est monté (`net use`).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `is_mounted(`target`:string)` → UI
  - **Entrée** : `target`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`is_safe_smb_path`** — Bloque le path traversal (../) pour un chemin SMB (Trust=0).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `is_safe_smb_path(`path`:string)` → UI
  - **Entrée** : `path`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: smb · Apps: aucune
- **`mount_share`** — Monte un partage SMB (`net use`). Mot de passe via prompt/coffre-fort —
  - **Direction** : `Terminal/Chat` → ToolRegistry → `mount_share(`share`:string, `drive`?, `user`?, `pass…)` → UI
  - **Entrée** : `share`:string, `drive`?, `user`?, `password`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: smb · Apps: aucune
- **`mount_smb__status`** — État du mapping SMB — offline-safe, jamais d'exposé au cloud.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `mount_smb__status(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: smb · Apps: aucune
- **`scan_smb_shares`** — Liste les partages SMB d'un hôte (`net view \\host`). Graceful offline.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `scan_smb_shares(`host`?)` → UI
  - **Entrée** : `host`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list, scanner, smb · Apps: aucune
- **`unmount_share`** — Démonte un partage/montage (`net use <target> /delete`). Graceful.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `unmount_share(`target`:string)` → UI
  - **Entrée** : `target`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune

### `modules/release_v300.py` (6 outils)

- **`bilan`** — Bilan global.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `bilan(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`generate_release_doc`** — Génère le document de release Markdown.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `generate_release_doc(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: markdown · Apps: aucune
- **`release_notes`** — Notes de release v3.0.0-opal.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `release_notes(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`release_v300__get_families_summary`** — Compte les modules par famille.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `release_v300__get_families_summary(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`release_v300__get_registry`** — Retourne le registre complet groupé par famille.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `release_v300__get_registry(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`roadmap`** — Roadmap V200→V300.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `roadmap(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/self_tuning.py` (6 outils)

- **`asdict_dotted`** — Convertit TuningRecord → dict (compat asdict).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `asdict_dotted(`record`:string)` → UI
  - **Entrée** : `record`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`get_tuner`** — Singleton SelfTuner.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `get_tuner(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`reset_tuner`** — Arrête + supprime le singleton (test).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `reset_tuner(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: setter · Apps: aucune
- **`self_tuning__setup`** — Initialise le tuner — appelé par kernel/boot.py.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `self_tuning__setup(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: setter · Apps: aucune
- **`suggest`** — API module — suggère de nouveaux params (sans appliquer).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `suggest(`agent_name`:string, `intent`:string, `c…)` → UI
  - **Entrée** : `agent_name`:string, `intent`:string, `current`:number → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`tune`** — API module — tune un paramètre.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `tune(`agent_name`:string, `intent`:string, `p…)` → UI
  - **Entrée** : `agent_name`:string, `intent`:string, `param`:string, `current_val`:number, `outcome_score`:number → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/task_canvas.py` (6 outils)

- **`compress_for_context`** — Résumé injectable dans le prompt agent (carte + métadonnées).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `compress_for_context(`session_id`:string)` → UI
  - **Entrée** : `session_id`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: agent · Apps: aucune
- **`load_ref`** — Drill-down : charge la preuve brute offloadée.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `load_ref(`session_id`:string, `node_id`:string)` → UI
  - **Entrée** : `session_id`:string, `node_id`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`memory_layers`** — Cartographie L0–L3 Gaia (long terme — complète memory_store v2.2).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `memory_layers(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: microsoft_graph · Apps: aucune
- **`offload_result`** — Écrit la sortie brute dans refs/ et retourne le chemin relatif.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `offload_result(`session_id`:string, `node_id`:string, `…)` → UI
  - **Entrée** : `session_id`:string, `node_id`:string, `action_name`:string, `payload`:string, `error`?, `status`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`record_action`** — Enregistre une action dans le canvas ; offload si volumineuse.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `record_action(`session_id`:string, `goal`:string, `act…)` → UI
  - **Entrée** : `session_id`:string, `goal`:string, `action`:string, `node_id`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`to_mermaid`** — Génère un flowchart Mermaid compact à partir du canvas.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `to_mermaid(`state`:string, `goal`?)` → UI
  - **Entrée** : `state`:string, `goal`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/wifi_force_recovery.py` (6 outils)

- **`bridge_rj45`** — Active le pont RJ45 entre PC (10.0.0.1) et Mini-PC (10.0.0.2) — Gaia mesh direct.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `bridge_rj45(`pc_ip`?, `minipc_ip`?)` → UI
  - **Entrée** : `pc_ip`?, `minipc_ip`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: mesh · Apps: aucune
- **`diagnose_wifi`** — Diagnostique l'état du réseau : interfaces, passerelle, ping.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `diagnose_wifi(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: face, wifi · Apps: aucune
- **`flush_dns`** — Flush le cache DNS.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `flush_dns(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`force_reconnect`** — Déconnecte/reconnecte une interface réseau.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `force_reconnect(`iface`:string)` → UI
  - **Entrée** : `iface`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: face · Apps: aucune
- **`reset_tcpip`** — Reset la pile TCP/IP Windows (nécessite admin).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `reset_tcpip(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: setter · Apps: aucune
- **`set_dns`** — Configure une passerelle/DNS statique (nécessite admin sous Windows).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `set_dns(`primary`:string, `secondary`?)` → UI
  - **Entrée** : `primary`:string, `secondary`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: setter · Apps: aucune

### `modules/episodic_memory.py` (5 outils)

- **`get_memory`** — Singleton EpisodicMemory.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `get_memory(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`query_episodes`** — API module — recherche RAG épisodique.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `query_episodes(`query`:string, `k`?, `event_filter`?)` → UI
  - **Entrée** : `query`:string, `k`?, `event_filter`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: rag · Apps: aucune
- **`record_episode`** — API module — enregistre un épisode.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `record_episode(`event_type`:string, `payload`:object, `…)` → UI
  - **Entrée** : `event_type`:string, `payload`:object, `decision`?, `outcome`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`reset_memory`** — Arrête + supprime le singleton (test).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `reset_memory(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: setter · Apps: aucune
- **`setup`** — Initialise la mémoire épisodique — appelé par kernel/boot.py.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `setup(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: setter · Apps: aucune

### `modules/gaia_3d.py` (5 outils)

- **`generate`** — Genere une piece 3D a partir d'un prompt texte. Retourne dict NORME.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `generate(`prompt`:string, `name`?, `model`?)` → UI
  - **Entrée** : `prompt`:string, `name`?, `model`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`generate_from_image`** — Pipeline capteur → 3D (Volume 58).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `generate_from_image(`image_path`:string, `name`?, `use_midas…)` → UI
  - **Entrée** : `image_path`:string, `name`?, `use_midas`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: mesh, stl, trimesh · Apps: aucune
- **`generate_toilet_humanhead_stl`** — STL de la ToiletWithHumanHead (Volume 55).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `generate_toilet_humanhead_stl(`name`?)` → UI
  - **Entrée** : `name`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: face, stl · Apps: aucune
- **`render_preview`** — Rendu d'apercu STL -> PNG (trimesh + matplotlib Agg, sans OpenGL).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `render_preview(`stl_path`:string, `out_png`?)` → UI
  - **Entrée** : `stl_path`:string, `out_png`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: mesh, stl, render, trimesh · Apps: aucune
- **`trimesh_info`** — Info un mesh STL (volume, tris, watertight) — exécuté en dehors du daemon.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `trimesh_info(`stl_path`:string)` → UI
  - **Entrée** : `stl_path`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: mesh, stl, trimesh · Apps: aucune

### `modules/gaia_notify.py` (5 outils)

- **`entry_event`** — Notification entree (identification visage).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `entry_event(`name`?)` → UI
  - **Entrée** : `name`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`exit_event`** — Notification sortie.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `exit_event(`name`?)` → UI
  - **Entrée** : `name`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`intrusion_event`** — Notification intrusion reseau.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `intrusion_event(`detail`?)` → UI
  - **Entrée** : `detail`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`mail_unread_event`** — Notification nouveaux courriels non lus (Microsoft Graph).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `mail_unread_event(`count`:integer, `mailbox`?)` → UI
  - **Entrée** : `count`:integer, `mailbox`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: microsoft_graph · Apps: aucune
- **`notify`** — Envoie une notif push vers l'iPhone via ntfy. Degrade silencieusement.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `notify(`title`:string, `message`:string, `prior…)` → UI
  - **Entrée** : `title`:string, `message`:string, `priority`?, `tags`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/github.py` (5 outils)

- **`api_search_repos`** — Recherche repos (nécessite token). NORME: gc.ok/gc.err.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `api_search_repos(`query`:string, `limit`?)` → UI
  - **Entrée** : `query`:string, `limit`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`oauth_poll`** — Poll OAuth GitHub. NORME: gc.ok/gc.err.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `oauth_poll(`state`:string)` → UI
  - **Entrée** : `state`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: oauth, github · Apps: aucune
- **`oauth_revoke`** — Révoque token local. NORME: gc.ok/gc.err.
  - **Direction** : `apps/mail` → ToolRegistry → `oauth_revoke(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: oauth · Apps: mail
- **`oauth_start`** — Démarre OAuth GitHub device flow (QR). NORME: gc.ok/gc.err.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `oauth_start(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: oauth, github · Apps: aucune
- **`oauth_token`** — Retourne access_token ou None. NORME: str\|None.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `oauth_token(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: oauth · Apps: aucune

### `modules/github_search.py` (5 outils)

- **`analyze_local`** — Analyse legere d'un repo clonne: liste fichiers, deps detectees,
  - **Direction** : `Terminal/Chat` → ToolRegistry → `analyze_local(`path`:string)` → UI
  - **Entrée** : `path`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: detection, list · Apps: aucune
- **`clone_or_pull`** — Clone (ou pull) un repo localement. Trust=0: url validee par regex
  - **Direction** : `Terminal/Chat` → ToolRegistry → `clone_or_pull(`url`:string, `dest_root`?)` → UI
  - **Entrée** : `url`:string, `dest_root`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`parse_repo`** — Valide un lien GitHub et retourne (owner, repo) ou None.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `parse_repo(`url`:string)` → UI
  - **Entrée** : `url`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: github · Apps: aucune
- **`repo_info`** — Metadonnees d'un repo (sans clone).
  - **Direction** : `apps/github` → ToolRegistry → `repo_info(`owner`:string, `repo`:string)` → UI
  - **Entrée** : `owner`:string, `repo`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: github
- **`search_repos`** — Recherche publique de repos GitHub. Retourne liste de dicts ou
  - **Direction** : `apps/github` → ToolRegistry → `search_repos(`query`:string, `limit`?)` → UI
  - **Entrée** : `query`:string, `limit`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list, github · Apps: github

### `modules/image_perf.py` (5 outils)

- **`apply_perf`** — Applique tous les leviers de perf au pipe. Point d'entrée unique.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `apply_perf(`pipe`:string)` → UI
  - **Entrée** : `pipe`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`apply_slicing`** — Active/désactive l'attention slicing selon la VRAM disponible.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `apply_slicing(`pipe`:string)` → UI
  - **Entrée** : `pipe`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`compile_pipe`** — Applique torch.compile à l'UNet du pipe selon la politique configurée.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `compile_pipe(`pipe`:string)` → UI
  - **Entrée** : `pipe`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`image_perf__status`** — Dernier état d'accélération appliqué (pour l'UI et le bench).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `image_perf__status(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`probe_backend`** — Sonde RÉELLEMENT un backend torch.compile (compile + exécute un mini-réseau).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `probe_backend(`backend`:string)` → UI
  - **Entrée** : `backend`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/markitdown_ingest.py` (5 outils)

- **`available`** — True si markitdown est installé (import gracieux, mis en cache).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `available(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`ingest_markitdown`** — Convertit un document local (DOCX, PPTX, XLSX, HTML, RTF, EPUB, MSG...)
  - **Direction** : `Terminal/Chat` → ToolRegistry → `ingest_markitdown(`file_path`:string, `to_markdown`?)` → UI
  - **Entrée** : `file_path`:string, `to_markdown`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: markdown, docx · Apps: aucune
- **`markitdown_ingest__tool`** — Décorateur pour enregistrer une fonction comme outil Gaia.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `markitdown_ingest__tool(`category`?, `tags`?, `returns`?, `examp…)` → UI
  - **Entrée** : `category`?, `tags`?, `returns`?, `examples`?, `deprecated`?, `sandboxed`?, `sandbox_timeout`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: ocr, scanner, pdf · Apps: aucune
- **`read`** — Convertit un fichier en texte via markitdown. None si échec/indisponible.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `read(`path`:string)` → UI
  - **Entrée** : `path`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`supported_extensions`** — Extensions que ce backend sait convertir (hors pdf/txt/md déjà natifs).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `supported_extensions(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: pdf · Apps: aucune

### `modules/orca_orchestrator.py` (5 outils)

- **`fleet_status`** — List recent fleet runs.
  - **Direction** : `apps/fleet` → ToolRegistry → `fleet_status(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list · Apps: fleet
- **`ollama_chat_safe`** — Point d'entrée UNIQUE vers Ollama (Volume 21).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `ollama_chat_safe(`goal`:string, `messages`?, `model`?, `t…)` → UI
  - **Entrée** : `goal`:string, `messages`?, `model`?, `timeout`?, `max_retries`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: ollama · Apps: aucune
- **`orca_orchestrator__status`** — Orca orchestrator status.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `orca_orchestrator__status(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`orca_spawn`** — Orca fleet spawn (Autopilot)
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `orca_spawn` → `spawn_fleet` → UI
  - **Entrée** : `goals`?, `max_workers`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: agent, ollama · Apps: aucune
- **`spawn_fleet`** — Spawn parallel goals via agents locaux / Ollama (Autopilot loop only).
  - **Direction** : `apps/fleet` → ToolRegistry → `spawn_fleet(`goals`?, `max_workers`?)` → UI
  - **Entrée** : `goals`?, `max_workers`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: agent, ollama · Apps: fleet

### `modules/personal_tracker.py` (5 outils)

- **`check_ollama`** — Vérifie que Ollama est accessible et retourne son état.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `check_ollama(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: ollama · Apps: aucune
- **`create_snapshot`** — Crée un snapshot de la session pour reprise automatique.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `create_snapshot(`context_preview`?, `notes`?)` → UI
  - **Entrée** : `context_preview`?, `notes`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`load_session_state`** — Charge l'état de la session sauvegardée (si existe).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `load_session_state(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`restore_session`** — Tente de restaurer la dernière session sauvegardée.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `restore_session(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: backup · Apps: aucune
- **`save_session_state`** — Sauvegarde l'état de la session dans session_state.json.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `save_session_state(`state`:object)` → UI
  - **Entrée** : `state`:object → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/product_finalize.py` (5 outils)

- **`build_native_app`** — Build l'app mobile native (wrapper PWA → APK/IPA).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `build_native_app(`platform`:string)` → UI
  - **Entrée** : `platform`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`build_unified`** — Build unifié (desktop .exe + mobile + Mesh node).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `build_unified(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: mesh · Apps: aucune
- **`generate_tutorials`** — Génère les tutos déploiement Mesh + sécurité (Mini-PC).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `generate_tutorials(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: mesh · Apps: aucune
- **`kiosk_mode`** — Active/désactive le mode kiosque (Trust=0 : UI publique limitée).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `kiosk_mode(`enable`:boolean)` → UI
  - **Entrée** : `enable`:boolean → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`release_v3`** — Prépare la release v3.0.0-opal finale.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `release_v3(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/product_suite.py` (5 outils)

- **`api_gateway`** — Status API Gateway (V194 + V201).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `api_gateway(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`build_pwa`** — Génère la PWA unifiée (HTML/JS offline).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `build_pwa(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`build_version`** — Build versionné (V296).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `build_version(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`generate_docs`** — Génère la documentation utilisateur (V233).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `generate_docs(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`product_suite__release_v3`** — Prépare la release v3.0.0-opal.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `product_suite__release_v3(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/rag_docs.py` (5 outils)

- **`docs_query`** — Retourne les 'top_k' chunks les plus pertinents pour 'q'.
  - **Direction** : `apps/[files,knowledge]` → ToolRegistry → `docs_query(`q`:string, `top_k`?)` → UI
  - **Entrée** : `q`:string, `top_k`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: qdrant, ollama · Apps: files, knowledge
- **`index_docs`** — Indexe tous les documents de 'docs_dir' (defaut : gc.path('docs')).
  - **Direction** : `apps/[files,knowledge]` → ToolRegistry → `index_docs(`docs_dir`?)` → UI
  - **Entrée** : `docs_dir`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: files, knowledge
- **`index_sources`** — V121 (RAG multi-sources) : indexe plusieurs répertoires et fusionne.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `index_sources(`dirs`?)` → UI
  - **Entrée** : `dirs`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list, rag · Apps: aucune
- **`ingest_capture`** — V122 (RAG capture temps-réel) : indexe UN fichier capturé à la volée.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `ingest_capture(`path`:string, `source_label`?)` → UI
  - **Entrée** : `path`:string, `source_label`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: pdf, docx, rag, ollama · Apps: aucune
- **`rag_docs__query`** — Alias rétrocompat — préférer docs_query (évite collision image_rag.query).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `rag_docs__query(`q`:string, `top_k`?)` → UI
  - **Entrée** : `q`:string, `top_k`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: rag · Apps: aucune

### `modules/settings_hub.py` (5 outils)

- **`get_accounts`** — Liste les comptes configurés (sans secret).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `get_accounts(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list, getter · Apps: aucune
- **`get_network_status`** — Statut réseau Mesh (nodes + scan).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `get_network_status(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter, scanner, mesh · Apps: aucune
- **`get_security_status`** — Statut sécurité (2FA, Trust Guard).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `get_security_status(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`get_ui_settings`** — Paramètres UI (thème, langue).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `get_ui_settings(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter, setter · Apps: aucune
- **`sync_account`** — Synchronise un compte (agenda/contacts via V225/V227).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `sync_account(`provider`:string)` → UI
  - **Entrée** : `provider`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/skills.py` (5 outils)

- **`skills_get`** — Charger une skill SKILL.md par nom
  - **Direction** : `apps/skills` → ToolRegistry → `skills_get(`name`:string, `directory`?)` → UI
  - **Entrée** : `name`:string, `directory`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_skills` · Tags: getter, skill · Apps: skills
- **`skills_list`** — Lister les skills Agent Skills / legacy
  - **Direction** : `apps/skills` → ToolRegistry → `skills_list(`directory`?)` → UI
  - **Entrée** : `directory`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_skills` · Tags: list, skill · Apps: skills
- **`skills_match`** — Matcher une intention vers des skills (description)
  - **Direction** : `apps/skills` → ToolRegistry → `skills_match(`query`:string, `directory`?, `limit`?)` → UI
  - **Entrée** : `query`:string, `directory`?, `limit`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_skills` · Tags: skill, agent · Apps: skills
- **`skills_registry_status`** — Registre skills Gaia natif
  - **Direction** : `Terminal/Chat` → ToolRegistry → `skills_registry_status(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_skills` · Tags: skill · Apps: aucune
- **`skills_status`** — Statut du catalogue skills local
  - **Direction** : `Terminal/Chat` → ToolRegistry → `skills_status(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_skills` · Tags: skill · Apps: aucune

### `modules/worldmonitor_feed.py` (5 outils)

- **`brief`** — Return an intelligence brief (real RSS if backend=real, else SIM cache).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `brief(`category`?, `country`?)` → UI
  - **Entrée** : `category`?, `country`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`cache_status`** — List cached brief files.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `cache_status(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`list_categories`** — List available brief categories.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `list_categories(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`worldmonitor_brief`** — WorldMonitor brief SIM
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `worldmonitor_brief` → `brief` → UI
  - **Entrée** : `category`?, `country`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`worldmonitor_feed__status`** — WorldMonitor feed status.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `worldmonitor_feed__status(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/ble_scan.py` (4 outils)

- **`enable_disable_adapter`** — Active/désactive l'adaptateur Bluetooth.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `enable_disable_adapter(`enable`:boolean)` → UI
  - **Entrée** : `enable`:boolean → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: bluetooth · Apps: aucune
- **`force_unpair`** — Retire un appairage BLE (Trust=0 : confirmation requise).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `force_unpair(`mac`:string)` → UI
  - **Entrée** : `mac`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: rag · Apps: aucune
- **`pair_device`** — Appaire un device BLE (Trust=0 : confirmation requise).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `pair_device(`mac`:string)` → UI
  - **Entrée** : `mac`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`scan_ble`** — Découvre les périphériques BLE à portée.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `scan_ble(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: scanner, bluetooth · Apps: aucune

### `modules/code_reviewer.py` (4 outils)

- **`apply_fixed_code`** — Applique le code corrige sur disque (ecriture directe).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `apply_fixed_code(`path`:string, `fixed_code`:string)` → UI
  - **Entrée** : `path`:string, `fixed_code`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`review_code`** — Relit et corrige un fichier source du projet via le correcteur configure.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `review_code(`path`:string, `model`?)` → UI
  - **Entrée** : `path`:string, `model`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: router · Apps: aucune
- **`review_file`** — Relit et corrige un fichier source via le modele configure (mode reflexion haut).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `review_file(`path`:string, `model`?, `max_lines`?, `…)` → UI
  - **Entrée** : `path`:string, `model`?, `max_lines`?, `extra_prompt`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`tool`** — Décorateur pour enregistrer une fonction comme outil Gaia.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `tool(`category`?, `tags`?, `returns`?, `examp…)` → UI
  - **Entrée** : `category`?, `tags`?, `returns`?, `examples`?, `deprecated`?, `sandboxed`?, `sandbox_timeout`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: ocr, scanner, pdf · Apps: aucune

### `modules/frigate_bridge.py` (4 outils)

- **`frigate_bridge__list_cameras`** — Liste les caméras déclarées dans Frigate (/api/config).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `frigate_bridge__list_cameras(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: camera, frigate, list · Apps: aucune
- **`get_events`** — Derniers événements de détection Frigate (/api/events).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `get_events(`camera`?, `limit`?)` → UI
  - **Entrée** : `camera`?, `limit`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: frigate, getter · Apps: aucune
- **`latest_snapshot`** — Récupère la dernière frame d'une caméra (snapshot PNG).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `latest_snapshot(`camera`:string, `save_to`?)` → UI
  - **Entrée** : `camera`:string, `save_to`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`publish_detections`** — Récupère les détections Frigate et les publie sur creations_bus.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `publish_detections(`camera`?, `limit`?)` → UI
  - **Entrée** : `camera`?, `limit`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: frigate, detection · Apps: aucune

### `modules/image_quality.py` (4 outils)

- **`apply_preset`** — Retourne (steps, guidance) effectifs selon le preset demandé.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `apply_preset(`preset`:string, `steps`?, `guidance`?)` → UI
  - **Entrée** : `preset`:string, `steps`?, `guidance`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: setter · Apps: aucune
- **`enrich_prompt`** — Enrichit un prompt court via le LLM local (Ollama). Gracieux.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `enrich_prompt(`text`:string, `model`?, `timeout`?)` → UI
  - **Entrée** : `text`:string, `model`?, `timeout`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: ollama · Apps: aucune
- **`to_prompt`** — Assemble le prompt final (positif + neg) consommé par image_gen.generate().
  - **Direction** : `Terminal/Chat` → ToolRegistry → `to_prompt(`text`:string, `preset`?, `enrich`?, `ne…)` → UI
  - **Entrée** : `text`:string, `preset`?, `enrich`?, `neg`?, `seed`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: setter, render, ollama · Apps: aucune
- **`variante_seed`** — Retourne un nouveau seed pour une variante (même prompt, seed différent).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `variante_seed(`seed`:integer, `delta`?)` → UI
  - **Entrée** : `seed`:integer, `delta`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: setter · Apps: aucune

### `modules/learning_resources.py` (4 outils)

- **`find_course`** — Trouve des cours CS en video gratuits (MIT/Harvard/Stanford/Berkeley/CMU...).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `find_course(`topic`:string, `limit`?)` → UI
  - **Entrée** : `topic`:string, `limit`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`get_volume`** — Retourne une feuille de route d'apprentissage (volume 1-5) avec cours reel.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `get_volume(`volume`?)` → UI
  - **Entrée** : `volume`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list, getter · Apps: aucune
- **`learning_resources__tool`** — Décorateur pour enregistrer une fonction comme outil Gaia.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `learning_resources__tool(`category`?, `tags`?, `returns`?, `examp…)` → UI
  - **Entrée** : `category`?, `tags`?, `returns`?, `examples`?, `deprecated`?, `sandboxed`?, `sandbox_timeout`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: ocr, scanner, pdf · Apps: aucune
- **`list_course_domains`** — Liste les 26 domaines disponibles dans le catalogue de cours video CS.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `list_course_domains(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list · Apps: aucune

### `modules/multi_llm_orchestrator.py` (4 outils)

- **`available_models`** — Liste les modèles disponibles sur chaque nœud (cache 15s).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `available_models(`node`?)` → UI
  - **Entrée** : `node`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`list_profiles`** — Liste les profils de complexité configurables.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `list_profiles(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`orchestrator_status`** — Retourne l'état du réseau de modèles.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `orchestrator_status(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`route_query`** — Point d'entrée unique pour Gaia : route une query vers le bon modèle.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `route_query(`query`:string, `intent`?, `force_tier`?…)` → UI
  - **Entrée** : `query`:string, `intent`?, `force_tier`?, `force_endpoint`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/oauth_qr.py` (4 outils)

- **`generate_qr_png`** — Génère un QR code PNG (Trust=0 : local, aucune donnée envoyée).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `generate_qr_png(`user_code`:string, `verification_url`:s…)` → UI
  - **Entrée** : `user_code`:string, `verification_url`:string, `out_path`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`is_configured`** — Trust=0 : vérifie si un client_id est configuré pour le provider.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `is_configured(`provider`:string)` → UI
  - **Entrée** : `provider`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`poll_token`** — Interroge le token endpoint (Trust=0 : token chiffré via gaia_secrets).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `poll_token(`provider`:string, `device_code`:string,…)` → UI
  - **Entrée** : `provider`:string, `device_code`:string, `interval`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`request_device_code`** — Demande un device-code au provider OAuth2.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `request_device_code(`provider`:string)` → UI
  - **Entrée** : `provider`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: oauth · Apps: aucune

### `modules/omniroute_local.py` (4 outils)

- **`health`** — Gateway health (local only).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `health(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`list_routes`** — List offline routes (no cloud providers).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `list_routes(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`omniroute`** — OmniRoute local route
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `omniroute` → `route` → UI
  - **Entrée** : `prompt`?, `model`?, `strategy`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`route`** — Route a chat prompt via proxy_manager / gaia_common (offline).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `route(`prompt`?, `model`?, `strategy`?)` → UI
  - **Entrée** : `prompt`?, `model`?, `strategy`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/proxy_manager.py` (4 outils)

- **`apply_to_env`** — Retourne un dict d'env (http_proxy/https_proxy) à fusionner pour `url`.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `apply_to_env(`url`:string)` → UI
  - **Entrée** : `url`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`proxy_for`** — Retourne l'URL du proxy à utiliser pour `url`, ou None (direct).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `proxy_for(`url`:string)` → UI
  - **Entrée** : `url`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`proxy_manager__status`** — État courant de la gestion proxy.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `proxy_manager__status(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`update_proxy_config`** — Met à jour la config proxy à la volée (runtime).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `update_proxy_config(`conf`:object)` → UI
  - **Entrée** : `conf`:object → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/usb_programmer.py` (4 outils)

- **`list_usb`** — Liste les périphériques USB connectés.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `list_usb(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`mount_smb`** — Monte un partage SMB (Trust=0 : secret via gaia_secrets, jamais en clair).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `mount_smb(`share`:string, `user`:string, `secret_r…)` → UI
  - **Entrée** : `share`:string, `user`:string, `secret_ref`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: smb · Apps: aucune
- **`pair_usb`** — Appaire un périphérique USB (HID/serial).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `pair_usb(`device`:string)` → UI
  - **Entrée** : `device`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`usb_programmer__flash_firmware`** — Flashe un microcontrôleur (Trust=0 : confirmation requise).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `usb_programmer__flash_firmware(`device`:string, `firmware_hex`:string)` → UI
  - **Entrée** : `device`:string, `firmware_hex`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/vision_3d.py` (4 outils)

- **`capture_frame`** — Capture une frame (Frigate RTSP :8554/usb ou webcam 0).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `capture_frame(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: frigate, camera · Apps: aucune
- **`detect_objects`** — Détecte objets/visages dans la frame (simulé ou réel via vision_engine).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `detect_objects(`frame_id`?)` → UI
  - **Entrée** : `frame_id`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: detection · Apps: aucune
- **`generate_3d_points`** — Convertit les bbox 2D en points 3D (projection simplifiée).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `generate_3d_points(`objects`:object)` → UI
  - **Entrée** : `objects`:object → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`render_scene`** — Rend la scène 3D complète (capture + détection + points 3D).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `render_scene(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: render · Apps: aucune

### `modules/agent_loop.py` (3 outils)

- **`get_agent_loop`** — Retourne l'instance active de la boucle d'agent, ou en crée une nouvelle si nécessaire.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `get_agent_loop(`role`?, `mcp_url`?)` → UI
  - **Entrée** : `role`?, `mcp_url`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter, agent · Apps: aucune
- **`start_autonomy_thread`** — Démarre le thread de boucle d'autonomie en arrière-plan.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `start_autonomy_thread(`role`?, `mcp_url`?)` → UI
  - **Entrée** : `role`?, `mcp_url`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`stop_autonomy_thread`** — Arrête le thread d'autonomie.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `stop_autonomy_thread(`join_timeout`?)` → UI
  - **Entrée** : `join_timeout`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/archive_manager.py` (3 outils)

- **`list_snapshots`** — Liste les snapshots dispo (dossiers archive/<ts>_*).
  - **Direction** : `apps/files` → ToolRegistry → `list_snapshots(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list · Apps: files
- **`snapshot`** — Archive les silos dans archive/<ts>/. Retourne le resume manifest.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `snapshot(`tag`?)` → UI
  - **Entrée** : `tag`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`verify_snapshot`** — Verifie l'integrite d'un snapshot (recalcule les hash).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `verify_snapshot(`name`:string)` → UI
  - **Entrée** : `name`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/backup_mobile.py` (3 outils)

- **`create_backup`** — Crée un backup chiffré des données mobiles.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `create_backup(`snapshot`:object)` → UI
  - **Entrée** : `snapshot`:object → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: backup · Apps: aucune
- **`list_backups`** — Liste les backups disponibles.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `list_backups(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list, backup · Apps: aucune
- **`restore_backup`** — Restaure un backup (déchiffre). Trust=0 : vérifie le hash.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `restore_backup(`name`:string)` → UI
  - **Entrée** : `name`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: backup · Apps: aucune

### `modules/chat_history.py` (3 outils)

- **`append`** — Ajoute un tour (role: 'user'\|'gaia'). Retourne l'entree creee.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `append(`who`:string, `role`:string, `text`:stri…)` → UI
  - **Entrée** : `who`:string, `role`:string, `text`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`history`** — Lit les 'limit' derniers tours de 'who'.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `history(`who`:string, `limit`?)` → UI
  - **Entrée** : `who`:string, `limit`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`people`** — Liste les identites ayant un historique.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `people(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list · Apps: aucune

### `modules/dashboard_families.py` (3 outils)

- **`get_blocked_features`** — Liste les fonctionnalités bloquantes (annotations GA-IA).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `get_blocked_features(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list, getter · Apps: aucune
- **`get_families`** — Retourne la structure des familles (pour l'UI).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `get_families(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`launch_app`** — Lance une app par famille (Trust=0 : import dynamique + appel status).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `launch_app(`family_id`:string, `app_id`:string)` → UI
  - **Entrée** : `family_id`:string, `app_id`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/dspy_pipeline.py` (3 outils) — *DSPy (prompts structurés agent)*

- **`bootstrap_fewshot`** — BootstrapFewShot (DSPy 2.x) sur données LOCALES uniquement.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `bootstrap_fewshot(`trainset`:object, `n`?)` → UI
  - **Entrée** : `trainset`:object, `n`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list, setter · Apps: aucune
- **`get_lm`** — Retourne un dspy.LM pointant sur Ollama local (lazy, singleton).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `get_lm(`model`?)` → UI
  - **Entrée** : `model`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter, ollama · Apps: aucune
- **`get_signature`** — Retourne la Signature DSPy v2 (lazy : dspy requis seulement ici).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `get_signature(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune

### `modules/face_uniface.py` (3 outils)

- **`detect`** — Détecte les visages. UniFace si dispo, sinon fallback yunet.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `detect(`image_path`:string)` → UI
  - **Entrée** : `image_path`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: detection, face · Apps: aucune
- **`quality`** — Score de qualité (eDifFIQA si UniFace dispo, sinon None).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `quality(`image_path`:string)` → UI
  - **Entrée** : `image_path`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: face · Apps: aucune
- **`verify`** — Similarité 0..1 ; same_person si >= threshold.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `verify(`image_path1`:string, `image_path2`:stri…)` → UI
  - **Entrée** : `image_path1`:string, `image_path2`:string, `threshold`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/gaia_dreams.py` (3 outils)

- **`dream_all`** — Historique des reves (plus recents d'abord).
  - **Direction** : `apps/dreams` → ToolRegistry → `dream_all(`limit`?)` → UI
  - **Entrée** : `limit`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: dream · Apps: dreams
- **`dream_cycle`** — Genere un reve de Gaia a partir de ses souvenirs. Retourne le dict reve.
  - **Direction** : `apps/dreams` → ToolRegistry → `dream_cycle(`model`?, `seeds`?)` → UI
  - **Entrée** : `model`?, `seeds`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: dream · Apps: dreams
- **`dream_last`** — Retourne le dernier reve (ou None).
  - **Direction** : `apps/dreams` → ToolRegistry → `dream_last(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: dream · Apps: dreams

### `modules/home_model.py` (3 outils)

- **`answer`** — Réponse courte en français, ton Gaia (prompt entraînement V131).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `answer(`question`:string)` → UI
  - **Entrée** : `question`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`home_model__generate`** — Génère du texte avec le modèle maison. Charge au premier appel.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `home_model__generate(`prompt`:string, `max_new_tokens`?, `tem…)` → UI
  - **Entrée** : `prompt`:string, `max_new_tokens`?, `temperature`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`load`** — Charge le modèle fusionné (base + adaptateur LoRA). Idempotent.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `load(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/image_gen.py` (3 outils)

- **`image_gen__generate`** — Genere une image depuis un prompt libre. Supporte txt2img ET img2img.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `image_gen__generate(`text`:string, `name`?, `model`?, `width…)` → UI
  - **Entrée** : `text`:string, `name`?, `model`?, `width`?, `height`?, `steps`?, `guidance_scale`?, `seed`?, `negative_prompt`?, `output_dir`?, `init_image`?, `strength`?, `preset`?, `enrich`?, `lcm`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`list_images`** — Liste les images generees (plus recentes d'abord).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `list_images(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`set_custom_output_dir`** — Définit un dossier de sortie personnalisé pour les images générées.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `set_custom_output_dir(`dir_path`:string)` → UI
  - **Entrée** : `dir_path`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: setter · Apps: aucune

### `modules/litellm_pipeline.py` (3 outils) — *LiteLLM (routage multi-modèles)*

- **`chat`** — Chat unifié via LiteLLM (Ollama local). Fallback ollama_chat.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `chat(`messages`:object, `kwargs`:string, `mod…)` → UI
  - **Entrée** : `messages`:object, `kwargs`:string, `model`?, `temperature`?, `max_tokens`?, `json_mode`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: ollama · Apps: aucune
- **`chat_on`** — Route la requête vers l'Ollama du nœud cible (IP via node registry).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `chat_on(`node_name`:string, `messages`:object, `…)` → UI
  - **Entrée** : `node_name`:string, `messages`:object, `kwargs`:string, `model`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: qdrant, ollama · Apps: aucune
- **`complete`** — Helper rapide prompt->reponse.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `complete(`prompt`:string, `kwargs`:string, `model…)` → UI
  - **Entrée** : `prompt`:string, `kwargs`:string, `model`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/mobile_sync.py` (3 outils)

- **`sync_all`** — Synchronise présence + documents + agenda/contacts (V225).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `sync_all(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`sync_documents`** — Synchro delta des documents mobiles (vers GAIA_BASE/mobile).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `sync_documents(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`sync_presence`** — Détecte la présence de l'iPhone sur le Mesh (via ntfy ou ping).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `sync_presence(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: mesh · Apps: aucune

### `modules/notifications.py` (3 outils)

- **`notifications__notify`** — Notifie via tous les canaux disponibles (ntfy + WS locale + log).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `notifications__notify(`title`:string, `message`:string, `level…)` → UI
  - **Entrée** : `title`:string, `message`:string, `level`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`send_ntfy`** — Envoie une notification ntfy.sh (si topic configuré).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `send_ntfy(`title`:string, `message`:string, `prior…)` → UI
  - **Entrée** : `title`:string, `message`:string, `priority`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: messaging · Apps: aucune
- **`send_ws_local`** — Envoie une notification WebSocket locale (Mesh 10.0.0.x).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `send_ws_local(`target_ip`:string, `port`:integer, `pay…)` → UI
  - **Entrée** : `target_ip`:string, `port`:integer, `payload`:object → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: messaging, mesh · Apps: aucune

### `modules/outlines_pipeline.py` (3 outils) — *Outlines (génération contrainte)*

- **`choice_generate`** — Force la sortie à l'une des `choices` (classification contrainte).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `choice_generate(`prompt`:string, `choices`:object, `mode…)` → UI
  - **Entrée** : `prompt`:string, `choices`:object, `model`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`route_nl`** — Route du langage naturel vers une app Gaia (structuré via Outlines).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `route_nl(`text`:string, `model`?)` → UI
  - **Entrée** : `text`:string, `model`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`structured_generate`** — Génère un objet JSON strictement conforme au `schema` (Outlines).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `structured_generate(`prompt`:string, `schema`:object, `model…)` → UI
  - **Entrée** : `prompt`:string, `schema`:object, `model`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/sync_agenda.py` (3 outils)

- **`calendar_events`** — Récupère les événements du calendrier (Outlook COM → PowerShell fallback).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `calendar_events(`days`?)` → UI
  - **Entrée** : `days`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`contacts`** — Récupère les contacts (Outlook COM → Windows .contact fallback).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `contacts(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`sync`** — Synchronise agenda + contacts + audit (Trust=0 : local only).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `sync(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/voice_assistant.py` (3 outils)

- **`converse`** — Conversation vocale : route vers Gaia (multi_llm_orchestrator V201).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `converse(`text`:string)` → UI
  - **Entrée** : `text`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`synthesize`** — Synthétise du texte en audio (TTS local).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `synthesize(`text`:string, `out_path`?)` → UI
  - **Entrée** : `text`:string, `out_path`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: tts · Apps: aucune
- **`transcribe`** — Transcrit un fichier audio en texte (STT local).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `transcribe(`audio_path`:string)` → UI
  - **Entrée** : `audio_path`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: stt · Apps: aucune

### `core/autopilot.py` (2 outils)

- **`autopilot_enqueue`** — Enqueue goal Autopilot
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `autopilot_enqueue` → `enqueue_goal` → UI
  - **Entrée** : `goal`:string, `priority`?, `meta`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune
- **`autopilot_status`** — Statut Autopilot
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `autopilot_status` → `status` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune

### `kernel/gaia_apps_manifest (manifest)` (2 outils)

- **`gaia_apps_manifest_status`** — Manifest unifié 21 apps — alignement registry/stack HF
  - **Direction** : `Terminal/Chat` → ToolRegistry → `gaia_apps_manifest_status(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_gaia_manifest` · Tags: — · Apps: aucune
- **`gaia_reorg_audit`** — Audit réorg agents — manifest + ponts agent_loop
  - **Direction** : `Terminal/Chat` → ToolRegistry → `gaia_reorg_audit(`rebuild`?)` → UI
  - **Entrée** : `rebuild`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_gaia_manifest` · Tags: agent · Apps: aucune

### `kernel/node.py` (2 outils)

- **`nodes_healthcheck`** — Vérifier la santé des nœuds
  - **Direction** : `Terminal/Chat` → ToolRegistry → `nodes_healthcheck(`kwargs`:string)` → UI
  - **Entrée** : `kwargs`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_kernel` · Tags: — · Apps: aucune
- **`nodes_list`** — Lister les nœuds du cluster
  - **Direction** : `Terminal/Chat` → ToolRegistry → `nodes_list(`kwargs`:string)` → UI
  - **Entrée** : `kwargs`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_kernel` · Tags: list · Apps: aucune

### `modules/api_security.py` (2 outils)

- **`is_gaia_path`** — True si 'path' (deja resolu) reste sous GAIA_ROOT.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `is_gaia_path(`path`:string)` → UI
  - **Entrée** : `path`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`resolve_gaia_file`** — Retourne le chemin absolu securise sous gc.cfg("base", str(gc.GAIA_BASE)"), ou None si blocage.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `resolve_gaia_file(`user_relpath`:string)` → UI
  - **Entrée** : `user_relpath`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/backup_integrity.py` (2 outils)

- **`backup`** — Sauvegarde une liste de dossiers sources vers `dest` avec manifest.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `backup(`src_dirs`:string, `dest`:string)` → UI
  - **Entrée** : `src_dirs`:string, `dest`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: face, list, backup · Apps: aucune
- **`verify_backup`** — Vérifie l'intégrité d'une sauvegarde en recalculant les hash SHA256.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `verify_backup(`dest`:string)` → UI
  - **Entrée** : `dest`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: backup · Apps: aucune

### `modules/calendar_store.py` (2 outils)

- **`month_grid`** — Grille 6×7 pour affichage calendrier (lundi = première colonne).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `month_grid(`year`:integer, `month`:integer)` → UI
  - **Entrée** : `year`:integer, `month`:integer → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`upsert_from_google`** — Fusionne un événement Google Calendar dans le stockage local.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `upsert_from_google(`gcal_event`:object)` → UI
  - **Entrée** : `gcal_event`:object → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/contextual_voice.py` (2 outils)

- **`build_greeting`** — Construit une formule de salutation contextuelle (string).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `build_greeting(`identity`?, `known`?, `hour`?)` → UI
  - **Entrée** : `identity`?, `known`?, `hour`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`speak_greeting`** — Construit + prononce la salutation via voice_engine (M3).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `speak_greeting(`identity`?, `known`?, `hour`?)` → UI
  - **Entrée** : `identity`?, `known`?, `hour`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: voice · Apps: aucune

### `modules/crawl4ai_store.py` (2 outils)

- **`crawl_and_index`** — Crawl une liste d'URLs et indexe le contenu dans Qdrant.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `crawl_and_index(`urls`:object, `collection`?, `top_k`?)` → UI
  - **Entrée** : `urls`:object, `collection`?, `top_k`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list, qdrant · Apps: aucune
- **`crawl_sync`** — Version synchrone (asyncio.run) pour usage hors boucle event.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `crawl_sync(`urls`:object, `collection`?)` → UI
  - **Entrée** : `urls`:object, `collection`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/domotic.py` (2 outils)

- **`list_devices`** — Liste les appareils domotiques (depuis cache local, offline).
  - **Direction** : `apps/home` → ToolRegistry → `list_devices(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list · Apps: home
- **`toggle`** — Bascule/definit l'etat d'un appareil. entity_id valide par regex.
  - **Direction** : `apps/home` → ToolRegistry → `toggle(`entity_id`:string, `state`?)` → UI
  - **Entrée** : `entity_id`:string, `state`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: home

### `modules/face_config.py` (2 outils)

- **`is_recommended_applied`** — True si le seuil utilise dans face_engine correspond a la recommandation.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `is_recommended_applied(`engine_cos_match`:number)` → UI
  - **Entrée** : `engine_cos_match`:number → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: face · Apps: aucune
- **`recommended_threshold`** — Retourne le seuil de similarite recommande (0.60, valide par T12).
  - **Direction** : `apps/vision` → ToolRegistry → `recommended_threshold(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: vision

### `modules/face_consolidate.py` (2 outils)

- **`consolidate_from_frame`** — Analyse une frame BGR. Retourne le dict resultat de consolidation.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `consolidate_from_frame(`frame`:string)` → UI
  - **Entrée** : `frame`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`list_archive`** — Liste les captures archivees (proches).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `list_archive(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list · Apps: aucune

### `modules/family_report.py` (2 outils)

- **`generate_report`** — Génère le rapport complet par famille.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `generate_report(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`to_markdown`** — Convertit le rapport en Markdown (tableau complet).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `to_markdown(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: markdown · Apps: aucune

### `modules/files.py` (2 outils)

- **`delete`** — Supprime un fichier/dossier (relatif a gc.cfg('base')). Retourne le succès.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `delete(`rel_path`:string)` → UI
  - **Entrée** : `rel_path`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`gaia_vault_shortcuts`** — Raccourcis vers les dossiers Gaia-Vault (résolus via config, pas en dur).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `gaia_vault_shortcuts(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/gaia_offload.py` (2 outils)

- **`gaia_offload__status`** — État des backends Ollama découverts via le registry (NORME).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `gaia_offload__status(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: ollama · Apps: aucune
- **`select_backend`** — Retourne l'URL Ollama du nœud choisi, ou None si aucun Ollama en ligne.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `select_backend(`task`?, `complexity`?)` → UI
  - **Entrée** : `task`?, `complexity`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: ollama · Apps: aucune

### `modules/gaia_sim.py` (2 outils)

- **`eval_model_direct`** — Appel Ollama direct (controle du modele) pour comparer la fiabilite.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `eval_model_direct(`model`:string, `protocol`:string, `time…)` → UI
  - **Entrée** : `model`:string, `protocol`:string, `timeout`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: evaluation, ollama · Apps: aucune
- **`sim_user_journey`** — Simule un parcours : agenda add/del, reseau scan, chat, email, oauth.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `sim_user_journey(`base`:string)` → UI
  - **Entrée** : `base`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: scanner, oauth, email · Apps: aucune

### `modules/gaia_standardizer.py` (2 outils)

- **`standardize_file`** — Standardise un fichier Python.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `standardize_file(`filepath`:string)` → UI
  - **Entrée** : `filepath`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`standardize_project`** — Standardise tout le projet.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `standardize_project(`root`?)` → UI
  - **Entrée** : `root`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/google_calendar.py` (2 outils)

- **`pull_events`** — Télécharge les événements Google et les fusionne localement.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `pull_events(`time_min`?, `time_max`?, `calendar_id`?)` → UI
  - **Entrée** : `time_min`?, `time_max`?, `calendar_id`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`push_event`** — Crée ou met à jour un événement local sur Google Calendar.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `push_event(`event_id`:string, `calendar_id`?)` → UI
  - **Entrée** : `event_id`:string, `calendar_id`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/image_rag.py` (2 outils)

- **`index_photos`** — Indexe toutes les images de 'photos_dir' via vision gemma4.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `index_photos(`photos_dir`?, `model`?)` → UI
  - **Entrée** : `photos_dir`?, `model`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`query`** — Requete les photos dont la description matche 'q'.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `query(`q`:string, `top_k`?)` → UI
  - **Entrée** : `q`:string, `top_k`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/instructor_pipeline.py` (2 outils) — *Instructor (sorties typées Pydantic)*

- **`extract`** — Extrait un objet typé (Pydantic/dataclass) depuis `prompt` via Instructor.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `extract(`prompt`:string, `schema`:string, `model…)` → UI
  - **Entrée** : `prompt`:string, `schema`:string, `model`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`patch_litellm`** — Patche litellm.global_httpx_client pour activer Instructor globalement.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `patch_litellm(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/lora_finetune.py` (2 outils)

- **`evaluate_perplexity`** — Perplexité moyenne sur un jeu de textes (critère V131 : ↓ vs base).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `evaluate_perplexity(`model`:string, `tokenizer`:string, `tex…)` → UI
  - **Entrée** : `model`:string, `tokenizer`:string, `texts`:object, `device`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: evaluation · Apps: aucune
- **`train`** — Pipeline LoRA complet. Retourne {ok, ppl_base, ppl_lora, delta, path}.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `train(`steps`?, `lr`?, `output_dir`?, `max_len…)` → UI
  - **Entrée** : `steps`?, `lr`?, `output_dir`?, `max_len`?, `report`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/network_force_recovery.py` (2 outils)

- **`recover_bt_action`** — Tente de réparer un échec BT forcé (pair/connect/sync/disconnect).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `recover_bt_action(`action_name`:string, `device`:string, `…)` → UI
  - **Entrée** : `action_name`:string, `device`:string, `force`:boolean, `first_error`:object, `action_fn`:object, `scan_fn`:object → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`recover_wifi_connect`** — Tente de réparer un échec wifi_connect(force=True).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `recover_wifi_connect(`ssid`:string, `password`:string, `force…)` → UI
  - **Entrée** : `ssid`:string, `password`:string, `force`:boolean, `first_error`:object, `connect_fn`:object, `scan_fn`:object, `disconnect_fn`:object → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: wifi · Apps: aucune

### `modules/prompt_contract.py` (2 outils)

- **`create_contract`** — Factory pour créer un contrat.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `create_contract(`name`:string, `version`:string, `descri…)` → UI
  - **Entrée** : `name`:string, `version`:string, `description`:string, `input_schema`:object, `template`:string, `output_schema`:object, `model_preference`?, `temperature`?, `max_tokens`?, `few_shot_examples`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`register_default_contracts`** — Enregistre les contrats par défaut (Juge, Avocat, Évaluateur, Vision, RAG, Créatif).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `register_default_contracts(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: rag · Apps: aucune

### `modules/qdrant_index.py` (2 outils) — *Qdrant RAG vectoriel*

- **`search`** — Recherche sémantique dans Qdrant.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `search(`query`:string, `limit`?, `query_vector`…)` → UI
  - **Entrée** : `query`:string, `limit`?, `query_vector`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: rag, qdrant · Apps: aucune
- **`upsert`** — Pousse des chunks (avec embeddings) dans Qdrant.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `upsert(`chunks`:object)` → UI
  - **Entrée** : `chunks`:object → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: qdrant · Apps: aucune

### `modules/registry_v300.py` (2 outils)

- **`get_families_summary`** — Compte les modules par famille.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `get_families_summary(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune
- **`get_registry`** — Retourne le registre complet groupé par famille.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `get_registry(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune

### `modules/sandbox.py` (2 outils)

- **`run_isolated`** — Exécute `args` (liste, PAS une chaîne shell) dans le jail.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `run_isolated(`args`:object, `jail`?, `timeout`?, `env…)` → UI
  - **Entrée** : `args`:object, `jail`?, `timeout`?, `env_extra`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list · Apps: aucune
- **`sandbox__status`** — État du sandbox — offline-safe.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `sandbox__status(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/smart_agenda.py` (2 outils)

- **`overview`** — Etat intelligent de l'agenda : prochain RDV, conflits, dus.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `overview(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`suggest_slot`** — Ajoute + renvoie l'overview. Reutilise M4.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `suggest_slot(`texte`:string, `heure`?)` → UI
  - **Entrée** : `texte`:string, `heure`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/usb_watch.py` (2 outils)

- **`detect_changes`** — Compare un etat precedent avec le scan actuel (sur instance_id PnP).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `detect_changes(`previous`?)` → UI
  - **Entrée** : `previous`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: detection, scanner · Apps: aucune
- **`scan`** — Scan complet : cameras PnP + cameras ouvertes (devices.py).
  - **Direction** : `apps/connection_hub` → ToolRegistry → `scan(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: camera, scanner · Apps: connection_hub

### `modules/voice_engine.py` (2 outils)

- **`apply_feedback`** — Ajuste la voix selon un retour utilisateur. Retourne un message ou None.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `apply_feedback(`text`:string)` → UI
  - **Entrée** : `text`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune
- **`speak`** — Lit le texte a voix haute via Piper (offline, module Python).
  - **Direction** : `apps/voice` → ToolRegistry → `speak(`text`:string)` → UI
  - **Entrée** : `text`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: voice

### `core/integrations_registry.py` (1 outils)

- **`integrations_status`** — Statut des 10 intégrations
  - **Direction** : `Autopilot/Chat` → ToolRegistry → `integrations_status` → `status` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_integrations` · Tags: — · Apps: aucune

### `kernel/audit.py` (1 outils)

- **`gaialyzer`** — Auditer la structure du projet (9 invariants)
  - **Direction** : `Terminal/Chat` → ToolRegistry → `gaialyzer(`kwargs`:string)` → UI
  - **Entrée** : `kwargs`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_kernel` · Tags: — · Apps: aucune

### `kernel/eventbus.py` (1 outils)

- **`eventbus_history`** — Consulter l'historique des événements
  - **Direction** : `Terminal/Chat` → ToolRegistry → `eventbus_history(`kwargs`:string)` → UI
  - **Entrée** : `kwargs`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_kernel` · Tags: — · Apps: aucune

### `kernel/router.py` (1 outils)

- **`router_dispatch`** — Dispatcher une intention vers la bonne route
  - **Direction** : `Terminal/Chat` → ToolRegistry → `router_dispatch(`kwargs`:string)` → UI
  - **Entrée** : `kwargs`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_kernel` · Tags: router · Apps: aucune

### `kernel/scaffolder.py` (1 outils)

- **`scaffold_module`** — Créer un nouveau module depuis un template
  - **Direction** : `Terminal/Chat` → ToolRegistry → `scaffold_module(`kwargs`:string)` → UI
  - **Entrée** : `kwargs`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_kernel` · Tags: — · Apps: aucune

### `kernel/vault.py` (1 outils)

- **`vault_query`** — Interroger le vault de connaissance
  - **Direction** : `Terminal/Chat` → ToolRegistry → `vault_query(`kwargs`:string)` → UI
  - **Entrée** : `kwargs`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_kernel` · Tags: — · Apps: aucune

### `modules/account_sync.py` (1 outils)

- **`sync_metadata`** — Déclenche une sync métadonnées (état comptes + pull calendrier si Google).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `sync_metadata(`service`?)` → UI
  - **Entrée** : `service`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/alerts.py` (1 outils)

- **`evaluate`** — Evalue les regles actives. Retourne la liste des nouvelles alertes creees.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `evaluate(`presence_events`?, `last_recognition`?,…)` → UI
  - **Entrée** : `presence_events`?, `last_recognition`?, `usb_added`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list, evaluation · Apps: aucune

### `modules/boot_splash.py` (1 outils)

- **`start_boot_splash`** — Démarre le splash dans un process enfant Qt autonome.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `start_boot_splash(`title`?, `auto_close_ms`?, `control_par…)` → UI
  - **Entrée** : `title`?, `auto_close_ms`?, `control_parent`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: setter · Apps: aucune

### `modules/code_review_supervisor.py` (1 outils)

- **`scan_py`** — Liste tous les .py du projet (hors excludes).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `scan_py(`root`:string)` → UI
  - **Entrée** : `root`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list, scanner · Apps: aucune

### `modules/creative.py` (1 outils)

- **`generate_dream`** — Génère un rêve via infrastructure détournée (M18).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `generate_dream(`seed`?)` → UI
  - **Entrée** : `seed`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: dream · Apps: aucune

### `modules/gaia_coder.py` (1 outils)

- **`gen_code`** — Genere du code Python. Si validate=True, verifie la compilation.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `gen_code(`prompt`:string, `model`?, `validate`?, …)` → UI
  - **Entrée** : `prompt`:string, `model`?, `validate`?, `timeout`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/gaia_dreams_image.py` (1 outils)

- **`illustrate`** — Genere une image illustrant le texte (reve). Retourne dict NORME.
  - **Direction** : `apps/dreams` → ToolRegistry → `illustrate(`text`:string, `name`?, `model`?, `timeo…)` → UI
  - **Entrée** : `text`:string, `name`?, `model`?, `timeout`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: dreams

### `modules/gaia_mesh.py` (1 outils)

- **`load_nodes`** — Charge la liste des noeuds depuis nodes.json (local ou cle).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `load_nodes(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: list · Apps: aucune

### `modules/hardware_diag.py` (1 outils)

- **`diagnose`** — Renvoie un diagnostic matériel complet sous forme de dict.
  - **Direction** : `apps/health` → ToolRegistry → `diagnose(`disk_path`?)` → UI
  - **Entrée** : `disk_path`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: health

### `modules/mobile_gateway.py` (1 outils)

- **`start`** — Démarre la passerelle mobile (idempotent). Retourne {ok, port, url}.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `start(`port`?, `host`?)` → UI
  - **Entrée** : `port`?, `host`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/public_api_v2.py` (1 outils)

- **`handle`** — Route une requête API v2. Retourne (status_code, body_json).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `handle(`path`:string, `method`?, `params`?)` → UI
  - **Entrée** : `path`:string, `method`?, `params`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

### `modules/telemetry.py` (1 outils)

- **`get_telemetry_endpoints`** — Ajoute les endpoints /api/telemetry/* à l'app FastAPI.
  - **Direction** : `Terminal/Chat` → ToolRegistry → `get_telemetry_endpoints(`app`:string)` → UI
  - **Entrée** : `app`:string → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: getter · Apps: aucune

### `modules/vision_engine.py` (1 outils)

- **`vision_analyze_image`** — Pipeline visuel image -> analyse (Volume 62).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `vision_analyze_image(`image_path`:string, `model`?)` → UI
  - **Entrée** : `image_path`:string, `model`? → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: ollama · Apps: aucune

### `modules/web_monitor.py` (1 outils)

- **`dashboard_html`** — Page HTML autonome (JS inline, aucune dépendance externe).
  - **Direction** : `Terminal/Chat` → ToolRegistry → `dashboard_html(—)` → UI
  - **Entrée** : — → **Sortie** : `{ok: bool, result?: any, error?: str}`
  - Pipe: `scan_modules` · Tags: — · Apps: aucune

## Notes

- **Direction runtime** : `App → call_tool(nom, kwargs) → ToolRegistry.call → module.fn → {ok, result} → UI`.
- **Entrée** : paramètres du registre (`params`) ou signature AST si absent.
- **Sortie** : champ `returns` du registre, sinon enveloppe normée `{ok, result?, error?}`.
- **Alias** : `scan_integrations` — entrée = nom alias, exécution = fonction cible du module bridge.
- Outils sans app dédiée : Terminal (`apps/terminal`) ou chat Ga-ia.
- Aligner le registre : `python tools/export_registry.py` puis régénérer ce document.
