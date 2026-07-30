# 🧰 ToolRegistry — liste par thème & futures apps

*Source : branche `feat/scripts-modules-mistral` — scan AST `modules/*.py` + 7 outils kernel.*  
*Total extrait : **142** entrées (fonctions/classes documentées). Le « 133 » de GaiaChat ≈ scan runtime (certains modules échouent à l’import).*  
*Catégories runtime auto (`_guess_category`) corrigées ici quand le mot-clé trompe (ex. `cad` dans *circadian*).*

---

## 📦 Résumé par thème (corrigé)

| Thème | Nb | Futures apps |
|-------|---:|--------------|
| Vision & présence | 16 | Gaia-Vision, Gaia-Presence |
| Audio / voix | 7 | Gaia-Voice |
| Agenda & quotidien | 10 | Gaia-Agenda |
| Communication (mail) | 8 | Gaia-Mail |
| Réseau & mesh | 14 | Gaia-Network, Gaia-Mesh |
| Domotique | 2 | Gaia-Home |
| Mémoire & RAG | 6 | Gaia-Memory |
| Créatif / rêves | 10 | Gaia-Dreams |
| 3D | 1 | Gaia-Studio |
| Code & GitHub | 11 | Gaia-Dev |
| Agent / autonomie | 12 | Gaia-Autonomy |
| Système / OS / santé | 18 | Gaia-Health, Gaia-OS Core |
| Archive & backup | 6 | Gaia-Vault |
| Offload / MCP | 13 | Gaia-Mesh (bridge) |
| Divers / contrats | 8 | Gaia-Contracts |
| **Total** | **142** | |

---

## 1. Vision & présence (16)

| Outil | Module | Rôle |
|-------|--------|------|
| `list_cameras` | devices | Caméras détectées |
| `list_dshow_names` | devices | Noms DirectShow |
| `recommended_threshold` | face_config | Seuil reco recommandé |
| `is_recommended_applied` | face_config | Seuil appliqué ? |
| `consolidate_from_frame` | face_consolidate | Consolidation visage frame |
| `list_archive` | face_consolidate | Captures proches archivées |
| `PresenceTracker` | daily_agent | Présence debounced |
| `scan_loop` | presence | Boucle surveillance |
| `get_status` | presence | État présence UI/API |
| `on_presence` | presence | Callback entrée |
| `on_absence` | presence | Callback sortie |
| `face_recognize` | mcp_server | Reco faciale MCP |
| `mcp_face_recognize` | mcp_client | Proxy client MCP |
| `VisionEngine` | vision_engine | Moteur vision GPU |
| `VisionDetection` | vision_engine | Détection YOLO |
| `SceneAnalysis` / `VideoSummary` | vision_engine | Scène / résumé vidéo |

→ **App Gaia-Vision** (caméra, faces, YOLO) + **App Gaia-Presence** (enter/leave, alertes)

---

## 2. Audio / voix (7)

| Outil | Module | Rôle |
|-------|--------|------|
| `speak` | voice_engine | TTS Piper |
| `apply_feedback` | voice_engine | Ajustement voix |
| `build_greeting` | contextual_voice | Formule salutation |
| `speak_greeting` | contextual_voice | Salutation parlée |
| `tts_say` | daily_agent | Speak sérialisé |
| `ask_agent` | daily_agent | Consigne → LLM (trust=0) |
| `list_audio_devices` | devices | Micros / enceintes |

→ **App Gaia-Voice**

---

## 3. Agenda & quotidien (10)

| Outil | Module | Rôle |
|-------|--------|------|
| `agenda_list` / `agenda_add` / `agenda_del` | daily_agent | CRUD agenda |
| `agenda_toggle` / `agenda_update` / `agenda_dedup` | daily_agent | État / édition |
| `agenda_due_now` | daily_agent | Entrées dues |
| `log_presence` | daily_agent | Journal présence |
| `overview` / `suggest_slot` | smart_agenda | Vue intelligente |

→ **App Gaia-Agenda** (nav Opal « Agenda »)

---

## 4. Communication / mail (8)

| Outil | Module | Rôle |
|-------|--------|------|
| `test_connection` / `save_credentials` | email_client | Connexion IMAP |
| `draft` / `confirm_send` / `delete_message` | email_client | Brouillon / envoi / trash |
| `start` / `poll` / `exchange_code` | oauth_qr | OAuth PKCE / device-code |

→ **App Gaia-Mail** (nav Opal « Courriel »)

---

## 5. Réseau & mesh (Wi‑Fi + Bluetooth + mesh)

| Outil | Module | Rôle |
|-------|--------|------|
| `wifi_scan` / `wifi_networks` / `wifi_status` | network_devices | Scan + état |
| `wifi_connect` / `wifi_disconnect` | network_devices | Co / déco (+ force+confirm) |
| `bt_status` / `bt_scan` / `bt_devices` | bluetooth_devices | Scan BT |
| `bt_pair` / `bt_unpair` / `bt_connect` / `bt_disconnect` / `bt_sync` | bluetooth_devices | Pair / sync |
| `connected_devices` / `identify_device` | network_devices | LAN |
| `intrusions` / `mark_known` | network_devices | Whitelist |
| `Mesh` / `load_nodes` | gaia_mesh | Cluster |
| `notify` / `entry_event` / `exit_event` / `intrusion_event` | gaia_notify | ntfy iPhone |

→ **App Gaia-Network** (Opal « Réseau ») + couche **Gaia-Mesh**  
→ SIM : `GAIA_NET_SIM=1` — validé 20/20 le 2026-07-30

---

## 6. Domotique (2)

| Outil | Module | Rôle |
|-------|--------|------|
| `list_devices` | domotic | Appareils locaux |
| `toggle` | domotic | ON/OFF |

→ **App Gaia-Home**

---

## 7. Mémoire & RAG (6)

| Outil | Module | Rôle |
|-------|--------|------|
| `index_docs` / `query` | rag_docs | Index / recherche docs |
| `index_photos` | image_rag | RAG images |
| `rag_search` / `mcp_rag_search` | mcp_* | RAG central |
| `vault_query` | kernel | Vault OS |

→ **App Gaia-Memory** (nav Opal « Fichiers » + mémoire)

---

## 8. Créatif / rêves (10)

| Outil | Module | Rôle |
|-------|--------|------|
| `dream_cycle` / `dream_last` / `dream_all` | gaia_dreams | Rêves texte |
| `illustrate` | gaia_dreams_image | Illustration |
| `NarrativeEngine` / `generate_dream` | creative | Narratif |
| `Character` / `Location` / `WorldState` / `WorldEvent` | creative | Monde persistant |
| `append` / `history` / `people` | chat_history | Historique chat |

→ **App Gaia-Dreams** + **Gaia-Chat** (historique)

---

## 9. 3D (1)

| Outil | Module | Rôle |
|-------|--------|------|
| `generate` | gaia_3d | Prompt → STL CadQuery |

→ **App Gaia-Studio** (nav Opal « 3D »)

---

## 10. Code & GitHub (11)

| Outil | Module | Rôle |
|-------|--------|------|
| `gen_code` | gaia_coder | Génération code |
| `GaiaStandardizer` / `standardize_file` / `standardize_project` | gaia_standardizer | Norme projet |
| `Violation` / `StandardizationResult` | gaia_standardizer | Résultats |
| `search_repos` / `repo_info` / `parse_repo` | github_search | GitHub |
| `clone_or_pull` / `analyze_local` | github_search | Clone / analyse |
| `scaffold_module` | kernel | Template module |

→ **App Gaia-Dev** (nav Opal « GitHub » + Terminal)

---

## 11. Agent / autonomie (12)

| Outil | Module | Rôle |
|-------|--------|------|
| `GaiaAgentLoop` / `get_agent_loop` / `start_autonomy_thread` | agent_loop | Boucle O-R-A-V |
| `AutoEvaluator` | auto_eval | Juge / Avocat / Évaluateur |
| `evaluate` | alerts | Règles alertes |
| `AgentCoordinator` | gaia_agents | 5 agents |
| `evaluate_answer` / `mcp_evaluate_answer` | mcp_* | Éval MCP |
| `judge_prompt` | mcp_server | Prompt Juge |
| `eval_model_direct` / `sim_user_journey` | gaia_sim | Simulation |
| `router_dispatch` | kernel | Intent → route |

→ **App Gaia-Autonomy** (cerveau ; pas une nav UI, service OS)

---

## 12. Système / OS / santé (18)

| Outil | Module | Rôle |
|-------|--------|------|
| `diagnose` | hardware_diag | Diagnostic matériel |
| `list_all` | devices | Vue périphériques |
| `scan` / `detect_changes` | usb_watch | USB PnP |
| `TelemetryCollector` / `TelemetryEvent` / `get_telemetry_endpoints` | telemetry | Métriques |
| `EnergyAutonomyManager` / `TokenBudget` / `EnergyProfile` / `CircadianConfig` / `ContextWindowManager` | energy_autonomy | Énergie / tokens |
| `ProfileManager` / `ProfileConfig` | profiles | Multi-profils |
| `is_gaia_path` / `resolve_gaia_file` | api_security | Paths sûrs |
| `gaialyzer` / `nodes_list` / `nodes_healthcheck` / `eventbus_history` | kernel | OS core |

→ **App Gaia-Health** (nav « Santé ») + **Gaia-OS Core** (invisible)

---

## 13. Archive & backup (6)

| Outil | Module | Rôle |
|-------|--------|------|
| `snapshot` / `list_snapshots` / `verify_snapshot` | archive_manager | Snapshots |
| `BackupManager` / `SupervisorState` | backup | Backup + état |
| `backup` / `verify_backup` | backup_integrity | Intégrité |

→ **App Gaia-Vault** (sous Fichiers / Santé)

---

## 14. Offload / MCP bridge (13)

| Outil | Module | Rôle |
|-------|--------|------|
| `ping` / `select_backend` / `status` | gaia_offload | Routage tête↔puissance |
| `GaiaMCPClient` / `get_mcp_client` | mcp_client | Client MCP |
| `generate_response` / `mcp_generate_response` | mcp_* | LLM distant |
| `get_config` / `mcp_get_config` | mcp_* | Config partagée |
| (+ rag / face / eval déjà listés ailleurs) | | |

→ Couche transverse **Gaia-Mesh Bridge** (utilisée par Chat + Autonomy)

---

## 15. Contrats de prompts (4 + register)

| Outil | Module | Rôle |
|-------|--------|------|
| `PromptContract` / `PromptContractManager` | prompt_contract | Contrats versionnés |
| `create_contract` / `register_default_contracts` | prompt_contract | Factory / defaults |

→ **Gaia-Contracts** (infra M19, pas une app UI)

---

## 🗺️ Regroupement pour futures apps Opal

Proposition de mapping **nav Opal → app → outils** (pour remplacer les placeholders) :

```
Gaia-Opal (shell)
├── 🧊 Cube          → Gaia-Cube        status, mesh, offload, telemetry, diagnose
├── 💬 Chat          → Gaia-Chat        generate_response, ask_agent, chat_history, ToolRegistry
├── 👁 Vision        → Gaia-Vision      faces, VisionEngine, cameras, image_rag   [à ajouter nav]
├── 🎙 Voix          → Gaia-Voice       speak, greeting, list_audio_devices       [à ajouter nav]
├── 📁 Fichiers      → Gaia-Memory      rag_docs, vault_query, archive/backup
├── ⚙  Terminal      → Gaia-Dev         gen_code, standardizer, scaffolder
├── 📋 Agenda        → Gaia-Agenda      agenda_*, smart_agenda
├── 🌐 Réseau        → Gaia-Network     network_devices, wifi_*, notify
├── ✉  Courriel      → Gaia-Mail        email_client, oauth_qr
├── 🧊 3D            → Gaia-Studio      gaia_3d.generate
├── 💭 Rêves         → Gaia-Dreams      dreams, creative, illustrate
├── 💚 Santé         → Gaia-Health      diagnose, telemetry, energy, profiles
├── 🐙 GitHub        → Gaia-Dev         github_search.*
├── 🏠 Domotique     → Gaia-Home        domotic.*                                 [à ajouter nav]
└── (services OS)    → Gaia-Autonomy    agent_loop, auto_eval, alerts, MCP
                       Gaia-Mesh        Mesh, nodes_*, offload
                       Gaia-Contracts   prompt_contract
```

### Packs recommandés pour découpage futur

| Pack / app | Outils clés | Priorité intégration Opal |
|------------|-------------|---------------------------|
| **Gaia-Chat** | `generate_response`, `ask_agent`, `history`, `router_dispatch` | ✅ déjà là |
| **Gaia-Cube** | `status`, `nodes_*`, `diagnose`, telemetry | ✅ partiel (Cube) |
| **Gaia-Agenda** | `agenda_*`, `overview`, `suggest_slot` | 🔥 Vague A |
| **Gaia-Health** | `diagnose`, `get_status` (presence), telemetry | 🔥 Vague A |
| **Gaia-Studio** | `generate` (3d) | 🔥 Vague A |
| **Gaia-Dreams** | `dream_*`, `illustrate`, `generate_dream` | 🔥 Vague A |
| **Gaia-Network** | wifi_*, `connected_devices`, `notify` | Vague A |
| **Gaia-Mail** | email_* + oauth | Vague A (bloqueur OAuth) |
| **Gaia-Vision** | faces + `VisionEngine` + presence | Vague B (M7/M17) |
| **Gaia-Voice** | `speak`, greetings | Vague B |
| **Gaia-Memory** | `query`, `index_docs`, `rag_search` | Vague B |
| **Gaia-Dev** | github_* + coder + standardizer | Vague B |
| **Gaia-Home** | `list_devices`, `toggle` | Vague C (M5) |
| **Gaia-Autonomy** | agent_loop + auto_eval | Vague B (M14) |
| **Gaia-Vault** | snapshot / backup | Vague C (M12) |

---

## 📌 Note méthode

- Découverte runtime : `kernel/tool.py` → `scan_modules()` (fonctions/classes **avec docstring**) + `scan_kernel()` (7 outils).
- Les dataclasses / managers comptent comme « outils » aujourd’hui — pour les apps futures, exposer plutôt des **façades** (`agenda_list`, `speak`, `generate`) et garder classes en interne.
- Prochaine amélioration : catégories **explicites** (`@tool(category=…)`) au lieu du guess par mot-clé.
