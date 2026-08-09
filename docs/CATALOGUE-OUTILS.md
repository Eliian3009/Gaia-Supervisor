# 🧰 CATALOGUE DES OUTILS GAIA — 268 outils actionnables

> Généré depuis le registre réel (`kernel/tool.py`) — **268 outils** dans **23 familles** et **69 modules**.  
> Les 61 symboles stdlib captés par introspection (Any, Dict, Enum…) sont exclus (non actionnables).

## 🗂 Légende

| Colonne | Sens |
|---------|------|
| **Outil** | nom d'appel exact (tool name) |
| **Module** | fichier source (`modules/…` ou `kernel/…`) |
| **Utilité** | ce que fait l'outil, en clair |

---

# 1. PAR FAMILLE (23)

## 🛠 Général / Utilitaires — 96

| Outil | Module | Utilité |
|-------|--------|---------|
| `agenda_add` | `smart_agenda` | Ajoute une entree agenda. heure 'HH:MM' validee par regex ou None. |
| `agenda_due_now` | `smart_agenda` | Entrees dont heure == maintenant (HH:MM). Marque fait pour eviter le |
| `agenda_list` | `smart_agenda` | Retourne l'agenda, deduplique par 'id' (garde l'entree la plus recente |
| `apply_to_env` | `proxy_manager` | Retourne un dict d'env (http_proxy/https_proxy) à fusionner pour `url`. |
| `as_completed` | `orca_orchestrator` | An iterator over the given futures that yields each as it completes. |
| `asdict` | `telemetry` | Return the fields of a dataclass instance as a new dictionary mapping |
| `available` | `markitdown_ingest` | True si markitdown est installé (import gracieux, mis en cache). |
| `bluetooth_backend` | `bluetooth_devices` | Retourne le backend Bluetooth actif ('sim' ou 'windows'). |
| `bluetooth_devices` | `bluetooth_devices` | Expose les périphériques avec addr/pair/connect/sync. |
| `bootstrap_fewshot` | `dspy_pipeline` | BootstrapFewShot (DSPy 2.x) sur données LOCALES uniquement. |
| `brief` | `worldmonitor_feed` | Return an intelligence brief (real RSS if backend=real, else SIM cache). |
| `bt_connect` | `bluetooth_devices` | Connecter un appareil Bluetooth. force=True contourne avec avertissement. |
| `bt_disconnect` | `bluetooth_devices` | Déconnecter un (ou tous les) appareil(s) Bluetooth. force=True avec avertissement. |
| `bt_pair` | `bluetooth_devices` | Appaire un appareil Bluetooth. force=True contourne avec avertissement. |
| `bt_scan` | `bluetooth_devices` | Scan Bluetooth : liste les appareils visibles (Windows réel). |
| `bt_status` | `bluetooth_devices` | État Bluetooth : powered, connected, paired_count, backend. |
| `bt_sync` | `bluetooth_devices` | Synchronise un appareil Bluetooth appairé. force=True avec avertissement. |
| `build_send_payload` | `oauth_graph` | Construit le JSON sendMail Graph. |
| `cache_status` | `worldmonitor_feed` | List cached brief files. |
| `chat` | `litellm_pipeline` | Chat unifié via LiteLLM (Ollama local). Fallback ollama_chat. |
| `choice_generate` | `outlines_pipeline` | Force la sortie à l'une des `choices` (classification contrainte). |
| `claim_check` | `ruview_bridge` | Lint text for untagged / overstated sensing accuracy claims. |
| `complete` | `litellm_pipeline` | Helper rapide prompt->reponse. |
| `crawl_and_index` | `crawl4ai_store` | Crawl une liste d'URLs et indexe le contenu dans Qdrant. |
| `crawl_sync` | `crawl4ai_store` | Version synchrone (asyncio.run) pour usage hors boucle event. |
| `create_contract` | `prompt_contract` | Factory pour créer un contrat. |
| `delete` | `files` | Supprime un fichier/dossier (relatif a gc.cfg('base')). Retourne le succès. |
| `delete_message` | `oauth_graph` | Supprime un message Graph (Trust=0 : jeton obligatoire). |
| `describe_space` | `hf_spaces_tools` | Métadonnées locales + URLs d'appel (sans requête réseau si disabled). |
| `detect_changes` | `usb_watch` | Compare un etat precedent avec le scan actuel (sur instance_id PnP). |
| `extension_status` | `cam_ext` | Etat des extensions (toutes si name vide). |
| `extract` | `instructor_pipeline` | Extrait un objet typé (Pydantic/dataclass) depuis `prompt` via Instructor. |
| `field` | `task_canvas` | Return an object to identify dataclass fields. |
| `fleet_status` | `orca_orchestrator` | List recent fleet runs. |
| `forward_message` | `oauth_graph` | Transfère un message (Trust=0). |
| `gaia_os_stack` | `hf_spaces_tools` | Matrice 21 apps : statut local + Spaces complémentaires. |
| `generate_response` | `mcp_server` | Génération LLM lourde sur Puissance (4070 Ti). |
| `get_access_token` | `oauth_qr` | Retourne un access_token utilisable (refresh proactif si proche expiration). |
| `get_lm` | `dspy_pipeline` | Retourne un dspy.LM pointant sur Ollama local (lazy, singleton). |
| `get_mcp_client` | `mcp_client` | Singleton thread-safe pour le client MCP. |
| `get_message` | `oauth_graph` | Détail d'un message (corps inclus). |
| `get_signature` | `dspy_pipeline` | Retourne la Signature DSPy v2 (lazy : dspy requis seulement ici). |
| `health` | `omniroute_local` | Gateway health (local only). |
| `hf_trace_donate` | `hf_spaces_tools` | Lien export traces Gaia → trace-commons. |
| `info` | `mcp_server` | Statut MCP server (contrat gaia_common). |
| `is_gaia_path` | `api_security` | True si 'path' (deja resolu) reste sous GAIA_ROOT. |
| `judge_prompt` | `mcp_server` | Prompt contractuel pour Juge M14. |
| `list_all` | `devices` | Vue d'ensemble pour l'UI / le gestionnaire. |
| `list_attachments` | `oauth_graph` | Liste les pièces jointes d'un message. |
| `list_categories` | `worldmonitor_feed` | List available brief categories. |
| `list_devices` | `domotic` | Liste les appareils domotiques (depuis cache local, offline). |
| `list_dshow_names` | `devices` | Map index -> nom DirectShow reel via ffmpeg -list_devices (mis en cache). |
| `list_folders` | `oauth_graph` | Dossiers Graph supportés (v1.1.1). |
| `list_graph_drafts` | `oauth_graph` | Brouillons sur le serveur Graph. |
| `list_messages` | `oauth_graph` | Liste les messages d'un dossier Graph (lecture seule). |
| `list_recommended` | `hf_spaces_bridge` | Liste les Spaces filtrés pour Gaia. |
| `list_routes` | `omniroute_local` | List offline routes (no cloud providers). |
| `load_ref` | `task_canvas` | Drill-down : charge la preuve brute offloadée. |
| `load_token` | `oauth_qr` | Charge un token OAuth (usage interne v1.1). Ne jamais afficher ni logger. |
| `mark_read` | `oauth_graph` | Marque un message lu / non lu (PATCH). |
| `mcp_generate_response` | `mcp_client` | Génération LLM via MCP. |
| `mcp_sse_url` | `hf_spaces_tools` | URL MCP SSE typique d'un Space (convention HF). |
| `memory_layers` | `task_canvas` | Cartographie L0–L3 Gaia (long terme — complète memory_store v2.2). |
| `node_monitor` | `ruview_bridge` | Assert CSI flowing — real backend checks serial, sim reports none. |
| `oauth_ui_enabled` | `oauth_qr` | Feature flag v1.1 — panneau OAuth actif (sinon lecture seule). |
| `offload_result` | `task_canvas` | Écrit la sortie brute dans refs/ et retourne le chemin relatif. |
| `onboard` | `ruview_bridge` | Pick RuView onboarding path (docker-demo|repo-build|live-esp32). |
| `parse_json` | `outlines_pipeline` | Parse JSON en tolérant les blocs markdown ```json ...``` et guillemets simples. |
| `patch_litellm` | `instructor_pipeline` | Patche litellm.global_httpx_client pour activer Instructor globalement. |
| `ping` | `gaia_offload` | True si le backend Ollama repond. |
| `profile` | `oauth_graph` | Profil du compte Microsoft connecté. |
| `proxy_for` | `proxy_manager` | Retourne l'URL du proxy à utiliser pour `url`, ou None (direct). |
| `read` | `markitdown_ingest` | Convertit un fichier en texte via markitdown. None si échec/indisponible. |
| `record_action` | `task_canvas` | Enregistre une action dans le canvas ; offload si volumineuse. |
| `refresh_access_token` | `oauth_qr` | Rafraîchit access_token via refresh_token (Microsoft Graph / Google). |
| `reply_message` | `oauth_graph` | Répond à un message (Trust=0). |
| `resolve_gaia_file` | `api_security` | Retourne le chemin absolu securise sous gc.cfg("base", r"D:\Gaia"), ou None si blocage. |
| `revoke` | `oauth_qr` | Révoque le token local (Trust=0 — pas d'appel réseau). |
| `route` | `omniroute_local` | Route a chat prompt via proxy_manager / gaia_common (offline). |
| `route_nl` | `outlines_pipeline` | Route du langage naturel vers une app Gaia (structuré via Outlines). |
| `safe_join` | `api_security` | Retourne le chemin absolu sécurisé sous `base`, ou None si traversal détecté. |
| `select_backend` | `gaia_offload` | Retourne l'ollama_base a utiliser pour la tache. |
| `send_draft` | `oauth_graph` | Envoie un brouillon local via Microsoft Graph. |
| `send_mail` | `oauth_graph` | Envoie un courriel via Microsoft Graph (Trust=0 : jeton obligatoire). |
| `stack_for_app` | `hf_spaces_tools` | Détail fonctionnel d'une app. |
| `status` | `worldmonitor_feed` | WorldMonitor feed status. |
| `stop_extension` | `cam_ext` | Arrete une extension distante. |
| `structured_generate` | `outlines_pipeline` | Génère un objet JSON strictement conforme au `schema` (Outlines). |
| `supported_extensions` | `markitdown_ingest` | Extensions que ce backend sait convertir (hors pdf/txt/md déjà natifs). |
| `sync_graph_drafts_to_local` | `oauth_graph` | Synchronise les brouillons Graph vers _DRAFTS locaux (miroir lecture). |
| `to_mermaid` | `task_canvas` | Génère un flowchart Mermaid compact à partir du canvas. |
| `tool` | `pdf_tools` | Décorateur pour enregistrer une fonction comme outil Gaia. |
| `unread_count` | `oauth_graph` | Nombre de messages non lus dans un dossier. |
| `unreal_generate_cpp_mcp` | `mcp_server` | Génère du C++ UE5 via Ollama (workflow Hermes). |
| `unreal_status_mcp` | `mcp_server` | Statut pont Unreal Engine (projet + Remote Control). |
| `urlparse` | `proxy_manager` | Parse a URL into 6 components: |

## 👁 Vision & Caméra — 33

| Outil | Module | Utilité |
|-------|--------|---------|
| `apply_perf` | `image_perf` | Applique tous les leviers de perf au pipe. Point d'entrée unique. |
| `apply_preset` | `image_quality` | Retourne (steps, guidance) effectifs selon le preset demandé. |
| `apply_slicing` | `image_perf` | Active/désactive l'attention slicing selon la VRAM disponible. |
| `backup` | `backup_integrity` | Sauvegarde une liste de dossiers sources vers `dest` avec manifest. |
| `camera_status` | `cam_ext` | Etat d'une camera (ouverte, resolution, fps). |
| `compile_pipe` | `image_perf` | Applique torch.compile à l'UNet du pipe selon la politique configurée. |
| `consolidate_from_frame` | `face_consolidate` | Analyse une frame BGR. Retourne le dict resultat de consolidation. |
| `dataclass` | `vision_engine` | Add dunder methods based on the fields defined in the class. |
| `enrich_prompt` | `image_quality` | Enrichit un prompt court via le LLM local (Ollama). Gracieux. |
| `face_recognize` | `mcp_server` | Reconnaissance faciale via face_engine. |
| `flash_firmware` | `cam_ext` | Reflashe le firmware d'une camera avec un binaire signe local. |
| `generate` | `image_gen` | Genere une image depuis un prompt libre. Supporte txt2img ET img2img. |
| `hf_image_edit` | `hf_spaces_tools` | Édition image cloud (app Rêves · Omni-Image-Editor). |
| `hf_image_edit_fast` | `hf_spaces_tools` | Édition image rapide fallback (FireRed). |
| `hf_image_gen` | `hf_spaces_tools` | Génération image cloud (app Rêves). |
| `hf_image_upscale` | `hf_spaces_tools` | Upscale / watermark removal (app Rêves · Omni-Image-Editor). |
| `hf_ocr` | `hf_spaces_tools` | OCR PDF/image → texte (app Fichiers · M8). |
| `hf_scene_describe` | `hf_spaces_tools` | Description scène / VQA (app Vision · Mage-VL). |
| `illustrate` | `gaia_dreams_image` | Genere une image illustrant le texte (reve). Retourne dict NORME. |
| `inject_extension` | `cam_ext` | Injecte une extension (script Python sandboxe) pour piloter la camera a distance. |
| `is_recommended_applied` | `face_config` | True si le seuil utilise dans face_engine correspond a la recommandation. |
| `list_archive` | `face_consolidate` | Liste les captures archivees (proches). |
| `list_cameras` | `devices` | Retourne la liste des cameras detectees (index + nom dshow reel). |
| `list_images` | `image_gen` | Liste les images generees (plus recentes d'abord). |
| `mcp_face_recognize` | `mcp_client` | Reconnaissance faciale via MCP. |
| `presence_sim` | `ruview_bridge` | Simulate coarse WiFi presence for a room (not camera). |
| `probe_backend` | `image_perf` | Sonde RÉELLEMENT un backend torch.compile (compile + exécute un mini-réseau). |
| `recommended_threshold` | `face_config` | Retourne le seuil de similarite recommande (0.60, valide par T12). |
| `register_default_contracts` | `prompt_contract` | Enregistre les contrats par défaut (Juge, Avocat, Évaluateur, Vision, RAG, Créatif). |
| `run_extension` | `cam_ext` | Demarre une extension en boucle (lit la camera, passe frame a l'extension). |
| `scan` | `usb_watch` | Scan complet : cameras PnP + cameras ouvertes (devices.py). |
| `set_custom_output_dir` | `image_gen` | Définit un dossier de sortie personnalisé pour les images générées. |
| `variante_seed` | `image_quality` | Retourne un nouveau seed pour une variante (même prompt, seed différent). |

## 💻 Code & Dev — 22

| Outil | Module | Utilité |
|-------|--------|---------|
| `apply_fixed_code` | `code_reviewer` | Applique le code corrige sur disque (ecriture directe). |
| `build_or_update` | `code_review_graph_bridge` | Build or update structural code graph (inventory réel des .py). |
| `chat_on` | `litellm_pipeline` | Route la requête vers l'Ollama du nœud cible (IP via node registry). |
| `crg_build` | `code_review_graph_bridge` | Code Review Graph build |
| `crg_impact` | `code_review_graph_bridge` | Code Review Graph impact |
| `exchange_code` | `oauth_qr` | Google: echange le code d'auth contre un token (PKCE). |
| `gen_code` | `gaia_coder` | Genere du code Python. Si validate=True, verifie la compilation. |
| `get_impact_radius` | `code_review_graph_bridge` | Blast radius of changed files (SIM heuristic by directory). |
| `get_minimal_context` | `code_review_graph_bridge` | Ultra-compact context (~100 tokens). |
| `get_review_context` | `code_review_graph_bridge` | Compact review context for agent. |
| `hermes_review_unreal_mcp` | `mcp_server` | Revue C++ Unreal via portail Hermes. |
| `ollama_chat_safe` | `orca_orchestrator` | Point d'entrée UNIQUE vers Ollama (Volume 21). |
| `poll` | `oauth_qr` | Verifie si l'utilisateur a autorise (Microsoft device-code). |
| `preview_payload` | `oauth_graph` | Retourne le payload Graph sans envoi (aperçu debug). |
| `quote` | `hf_spaces_bridge` | quote('abc def') -> 'abc%20def' |
| `review_code` | `code_reviewer` | Relit et corrige un fichier source du projet via le correcteur configure. |
| `review_file` | `code_reviewer` | Relit et corrige un fichier source via le modele configure (mode reflexion haut). |
| `scaffold_module` | `kernel:scaffolder` | Créer un nouveau module depuis un template |
| `scan_py` | `code_review_supervisor` | Liste tous les .py du projet (hors excludes). |
| `standardize_file` | `gaia_standardizer` | Standardise un fichier Python. |
| `standardize_project` | `gaia_standardizer` | Standardise tout le projet. |
| `start` | `oauth_qr` | Genere URL d'auth + QR + etat de session. Retourne dict. |

## 🌐 Réseau & Mesh — 17

| Outil | Module | Utilité |
|-------|--------|---------|
| `connected_devices` | `network_devices` | Appareils reellement connectes au LAN (IP + MAC + nom si resolu). |
| `entry_event` | `gaia_notify` | Notification entree (identification visage). |
| `exit_event` | `gaia_notify` | Notification sortie. |
| `identify_device` | `network_devices` | Interroge un appareil (IP): hostname + MAC + fabricant (OUI local). |
| `intrusion_event` | `gaia_notify` | Notification intrusion reseau. |
| `intrusions` | `network_devices` | Compare les appareils connectes a la whitelist. |
| `load_nodes` | `gaia_mesh` | Charge la liste des noeuds depuis nodes.json (local ou cle). |
| `mail_unread_event` | `gaia_notify` | Notification nouveaux courriels non lus (Microsoft Graph). |
| `mark_known` | `network_devices` | Ajoute un MAC a la whitelist de confiance (action user uniquement). |
| `notify` | `gaia_notify` | Envoie une notif push vers l'iPhone via ntfy. Degrade silencieusement. |
| `recover_bt_action` | `network_force_recovery` | Tente de réparer un échec BT forcé (pair/connect/sync/disconnect). |
| `recover_wifi_connect` | `network_force_recovery` | Tente de réparer un échec wifi_connect(force=True). |
| `wifi_connect` | `network_devices` | Connecte au SSID. En SIM, persiste l'etat; sous Windows utilise netsh. |
| `wifi_disconnect` | `network_devices` | Deconnecte la carte Wi-Fi. |
| `wifi_networks` | `network_devices` | Compat: retourne le meme contrat normalise que wifi_scan(). |
| `wifi_scan` | `network_devices` | Liste les réseaux Wi-Fi visibles. |
| `wifi_status` | `network_devices` | Etat de la connexion Wi-Fi active (SSID, signal, etat). |

## 🤖 Agents & Autopilot — 15

| Outil | Module | Utilité |
|-------|--------|---------|
| `actions_to_messages` | `gaia_trace_export` | Convertit l'historique agent_loop en lignes STS. |
| `agenda_dedup` | `daily_agent` | Nettoie le fichier agenda.json des doublons par 'id' (idempotent). |
| `agenda_del` | `daily_agent` | Supprime une entree par id (int). Retourne True si supprime. |
| `agenda_toggle` | `daily_agent` | Bascule l'etat 'fait' d'une entree. Retourne le nouvel etat ou None. |
| `agenda_update` | `daily_agent` | Met a jour texte/heure/categorie/priorite d'une entree. Retourne l'item ou None. |
| `agents_md_url` | `hf_spaces_tools` | URL agents.md d'un Space Gradio. |
| `call_space_stub` | `hf_spaces_bridge` | Placeholder — implémentation v2.1 : parser agents.md + gradio_api/call. |
| `compress_for_context` | `task_canvas` | Résumé injectable dans le prompt agent (carte + métadonnées). |
| `evaluate_answer` | `mcp_server` | Évaluateur M14 (Juge/Avocat/Évaluateur). |
| `fetch_agents_md` | `hf_spaces_tools` | Télécharge agents.md (opt-in cloud). |
| `get_agent_loop` | `agent_loop` | Retourne l'instance active de la boucle d'agent, ou en crée une nouvelle si nécessaire. |
| `mcp_evaluate_answer` | `mcp_client` | Auto-évaluation via MCP. |
| `spawn_fleet` | `orca_orchestrator` | Spawn parallel goals via agents locaux / Ollama (Autopilot loop only). |
| `start_autonomy_thread` | `agent_loop` | Démarre le thread de boucle d'autonomie en arrière-plan. |
| `stop_autonomy_thread` | `agent_loop` | Arrête le thread d'autonomie. |

## ⚙️ Système — 13

| Outil | Module | Utilité |
|-------|--------|---------|
| `diagnose` | `hardware_diag` | Renvoie un diagnostic matériel complet sous forme de dict. |
| `eventbus_history` | `kernel:eventbus` | Consulter l'historique des événements |
| `gaia_apps_manifest_status` | `gaia_apps_manifest` | Manifest unifié 21 apps — alignement registry/stack HF |
| `gaia_reorg_audit` | `gaia_apps_manifest` | Audit réorg agents — manifest + ponts agent_loop |
| `gaia_vault_shortcuts` | `files` | Raccourcis vers les dossiers Gaia-Vault (résolus via config, pas en dur). |
| `get_config` | `mcp_server` | Accès config gaia_common partagée. |
| `mcp_get_config` | `mcp_client` | Récupère une config via MCP resource. |
| `nodes_healthcheck` | `kernel:node` | Vérifier la santé des nœuds |
| `nodes_list` | `kernel:node` | Lister les nœuds du cluster |
| `ollama_chat` | `outlines_pipeline` | Interroge Ollama (endpoint OpenAI-compatible) de facon resiliente. |
| `toggle` | `domotic` | Bascule/definit l'etat d'un appareil. entity_id valide par regex. |
| `update_proxy_config` | `proxy_manager` | Met à jour la config proxy à la volée (runtime). |
| `vault_query` | `kernel:vault` | Interroger le vault de connaissance |

## 🔍 Recherche — 13

| Outil | Module | Utilité |
|-------|--------|---------|
| `analyze_local` | `github_search` | Analyse legere d'un repo clonne: liste fichiers, deps detectees, |
| `api_search_repos` | `github` | Recherche repos (nécessite token). NORME: gc.ok/gc.err. |
| `clone_or_pull` | `github_search` | Clone (ou pull) un repo localement. Trust=0: url validee par regex |
| `mcp_rag_search` | `mcp_client` | Recherche RAG via MCP (fallback local si dispo). |
| `oauth_poll` | `github` | Poll OAuth GitHub. NORME: gc.ok/gc.err. |
| `oauth_revoke` | `github` | Révoque token local. NORME: gc.ok/gc.err. |
| `oauth_start` | `github` | Démarre OAuth GitHub device flow (QR). NORME: gc.ok/gc.err. |
| `oauth_token` | `github` | Retourne access_token ou None. NORME: str|None. |
| `parse_repo` | `github_search` | Valide un lien GitHub et retourne (owner, repo) ou None. |
| `rag_search` | `mcp_server` | Recherche RAG centralisée (memory_store). |
| `repo_info` | `github_search` | Metadonnees d'un repo (sans clone). |
| `search_messages` | `oauth_graph` | Recherche OData $search dans la boîte. |
| `search_repos` | `github_search` | Recherche publique de repos GitHub. Retourne liste de dicts ou |

## 🎮 Unreal Engine — 11

| Outil | Module | Utilité |
|-------|--------|---------|
| `hermes_review_unreal` | `unreal_bridge` | Hermes revue C++ Unreal |
| `hermes_unreal_workflow` | `unreal_bridge` | Hermes workflow Unreal complet |
| `unreal_build` | `unreal_bridge` | Unreal compilation UBT |
| `unreal_editor_command` | `unreal_bridge` | Unreal commande console |
| `unreal_generate_cpp` | `unreal_bridge` | Unreal générer C++ (Ollama) |
| `unreal_list_source` | `unreal_bridge` | Unreal lister sources C++ |
| `unreal_project_info` | `unreal_bridge` | Unreal info .uproject |
| `unreal_read_source` | `unreal_bridge` | Unreal lire source |
| `unreal_remote_call` | `unreal_bridge` | Unreal Remote Control call |
| `unreal_status` | `unreal_bridge` | Unreal statut projet + Remote Control |
| `unreal_write_source` | `unreal_bridge` | Unreal écrire source (Trust=0) |

## 📄 Documents & PDF — 8

| Outil | Module | Utilité |
|-------|--------|---------|
| `ingest_markitdown` | `markitdown_ingest` | Convertit un document local (DOCX, PPTX, XLSX, HTML, RTF, EPUB, MSG...) |
| `pdf_extract_text` | `pdf_tools` | Extrait le texte d'un PDF (via PyMuPDF/fitz). |
| `pdf_info` | `pdf_tools` | Métadonnées et info d'un PDF. |
| `pdf_merge` | `pdf_tools` | Fusionne plusieurs PDF en un seul. |
| `pdf_ocr` | `pdf_tools` | OCR sur PDF (images scannées) via pymupdf + tesseract (marker-pdf fallback). |
| `pdf_secure` | `pdf_tools` | Chiffre/protege un PDF (mots de passe + permissions). |
| `pdf_split` | `pdf_tools` | Split un PDF en fichiers séparés. |
| `pdf_to_images` | `pdf_tools` | Convertit pages PDF en images (PNG/JPG). |

## 🔊 Audio & Voix — 7

| Outil | Module | Utilité |
|-------|--------|---------|
| `apply_feedback` | `voice_engine` | Ajuste la voix selon un retour utilisateur. Retourne un message ou None. |
| `ask_agent` | `daily_agent` | Consigne -> LLM (M3). Consigne en role user via voice_respond (trust=0). |
| `build_greeting` | `contextual_voice` | Construit une formule de salutation contextuelle (string). |
| `hf_transcribe` | `hf_spaces_tools` | STT fallback (app Voix). |
| `hf_tts` | `hf_spaces_tools` | TTS fallback (app Voix). |
| `list_audio_devices` | `devices` | Retourne micros (input) et enceintes (output) via sounddevice. |
| `speak` | `voice_engine` | Lit le texte a voix haute via Piper (offline, module Python). |

## ✉️ Communication & Email — 7

| Outil | Module | Utilité |
|-------|--------|---------|
| `anonymize_text` | `gaia_trace_export` | Retire secrets, emails, chemins Gaia et IPs cluster. |
| `confirm_send` | `email_client` | EXECUTE l'envoi (apres validation humaine uniquement). |
| `draft` | `email_client` | Prepare un brouillon. Stocke en memoire (pas d'envoi). Retourne draft_id. |
| `encrypt` | `email_client` | Alias public pour stockage OAuth (oauth_qr). |
| `extract_draft_id` | `email_client` | Extrait draft_id depuis réponse draft (top-level ou nested result). |
| `save_credentials` | `email_client` | Teste puis stocke (chiffre) les identifiants. JAMAIS en clair. |
| `test_connection` | `email_client` | Teste la connexion IMAP Gmail. Retourne {ok, error?}. |

## 🧩 Skills — 5

| Outil | Module | Utilité |
|-------|--------|---------|
| `skills_get` | `skills` | Charger une skill SKILL.md par nom |
| `skills_list` | `skills` | Lister les skills Agent Skills / legacy |
| `skills_match` | `skills` | Matcher une intention vers des skills (description) |
| `skills_registry_status` | `skills` | Registre skills + pont Jarvis portable |
| `skills_status` | `skills` | Statut du catalogue skills local |

## 🎨 Créatif — 4

| Outil | Module | Utilité |
|-------|--------|---------|
| `append` | `chat_history` | Ajoute un tour (role: 'user'|'gaia'). Retourne l'entree creee. |
| `dream_all` | `gaia_dreams` | Historique des reves (plus recents d'abord). |
| `dream_cycle` | `gaia_dreams` | Genere un reve de Gaia a partir de ses souvenirs. Retourne le dict reve. |
| `dream_last` | `gaia_dreams` | Retourne le dernier reve (ou None). |

## 🎓 Learning — 3

| Outil | Module | Utilité |
|-------|--------|---------|
| `find_course` | `learning_resources` | Trouve des cours CS en video gratuits (MIT/Harvard/Stanford/Berkeley/CMU...). |
| `get_volume` | `learning_resources` | Retourne une feuille de route d'apprentissage (volume 1-5) avec cours reel. |
| `list_course_domains` | `learning_resources` | Liste les 26 domaines disponibles dans le catalogue de cours video CS. |

## 📦 Deploy — 3

| Outil | Module | Utilité |
|-------|--------|---------|
| `openship_deploy` | `openship_deploy` | Openship deploy SIM (Autopilot) |
| `openship_list` | `openship_deploy` | Openship lister projets |
| `openship_status` | `openship_deploy` | Openship status projet |

## 📡 Présence — 2

| Outil | Module | Utilité |
|-------|--------|---------|
| `presence` | `ruview_bridge` | Présence CSI réelle (ESP32). SIM seulement si GAIA_ALLOW_SIM=1. |
| `presence_real` | `ruview_bridge` | Présence réelle depuis ESP32 CSI. Erreur honnête si pas de matériel. |

## 📡 Sense — 2

| Outil | Module | Utilité |
|-------|--------|---------|
| `ruview_claim_check` | `ruview_bridge` | RuView claim-check |
| `ruview_presence` | `ruview_bridge` | RuView présence CSI |

## 🗄 Archive — 1

| Outil | Module | Utilité |
|-------|--------|---------|
| `verify_backup` | `backup_integrity` | Vérifie l'intégrité d'une sauvegarde en recalculant les hash SHA256. |

## 🧊 3D — 1

| Outil | Module | Utilité |
|-------|--------|---------|
| `hf_mesh_3d` | `hf_spaces_tools` | Image → mesh 3D (app 3D · TRELLIS.2). |

## 🔍 Audit — 1

| Outil | Module | Utilité |
|-------|--------|---------|
| `gaialyzer` | `kernel:audit` | Auditer la structure du projet (9 invariants) |

## 🧭 Router — 1

| Outil | Module | Utilité |
|-------|--------|---------|
| `router_dispatch` | `kernel:router` | Dispatcher une intention vers la bonne route |

## 🌍 World — 1

| Outil | Module | Utilité |
|-------|--------|---------|
| `worldmonitor_brief` | `worldmonitor_feed` | WorldMonitor brief SIM |

## 🐋 Fleet — 1

| Outil | Module | Utilité |
|-------|--------|---------|
| `orca_spawn` | `orca_orchestrator` | Orca fleet spawn (Autopilot) |

## 🧠 LLM — 1

| Outil | Module | Utilité |
|-------|--------|---------|
| `omniroute` | `omniroute_local` | OmniRoute local route |

---
# 2. PAR MODULE (69)

## 📦 oauth_graph — 17

| Outil | Famille | Utilité |
|-------|---------|---------|
| `build_send_payload` | 🛠 Général / Utilitaires | Construit le JSON sendMail Graph. |
| `delete_message` | 🛠 Général / Utilitaires | Supprime un message Graph (Trust=0 : jeton obligatoire). |
| `forward_message` | 🛠 Général / Utilitaires | Transfère un message (Trust=0). |
| `get_message` | 🛠 Général / Utilitaires | Détail d'un message (corps inclus). |
| `list_attachments` | 🛠 Général / Utilitaires | Liste les pièces jointes d'un message. |
| `list_folders` | 🛠 Général / Utilitaires | Dossiers Graph supportés (v1.1.1). |
| `list_graph_drafts` | 🛠 Général / Utilitaires | Brouillons sur le serveur Graph. |
| `list_messages` | 🛠 Général / Utilitaires | Liste les messages d'un dossier Graph (lecture seule). |
| `mark_read` | 🛠 Général / Utilitaires | Marque un message lu / non lu (PATCH). |
| `preview_payload` | 💻 Code & Dev | Retourne le payload Graph sans envoi (aperçu debug). |
| `profile` | 🛠 Général / Utilitaires | Profil du compte Microsoft connecté. |
| `reply_message` | 🛠 Général / Utilitaires | Répond à un message (Trust=0). |
| `search_messages` | 🔍 Recherche | Recherche OData $search dans la boîte. |
| `send_draft` | 🛠 Général / Utilitaires | Envoie un brouillon local via Microsoft Graph. |
| `send_mail` | 🛠 Général / Utilitaires | Envoie un courriel via Microsoft Graph (Trust=0 : jeton obligatoire). |
| `sync_graph_drafts_to_local` | 🛠 Général / Utilitaires | Synchronise les brouillons Graph vers _DRAFTS locaux (miroir lecture). |
| `unread_count` | 🛠 Général / Utilitaires | Nombre de messages non lus dans un dossier. |

## 📦 hf_spaces_tools — 16

| Outil | Famille | Utilité |
|-------|---------|---------|
| `agents_md_url` | 🤖 Agents & Autopilot | URL agents.md d'un Space Gradio. |
| `describe_space` | 🛠 Général / Utilitaires | Métadonnées locales + URLs d'appel (sans requête réseau si disabled). |
| `fetch_agents_md` | 🤖 Agents & Autopilot | Télécharge agents.md (opt-in cloud). |
| `gaia_os_stack` | 🛠 Général / Utilitaires | Matrice 21 apps : statut local + Spaces complémentaires. |
| `hf_image_edit` | 👁 Vision & Caméra | Édition image cloud (app Rêves · Omni-Image-Editor). |
| `hf_image_edit_fast` | 👁 Vision & Caméra | Édition image rapide fallback (FireRed). |
| `hf_image_gen` | 👁 Vision & Caméra | Génération image cloud (app Rêves). |
| `hf_image_upscale` | 👁 Vision & Caméra | Upscale / watermark removal (app Rêves · Omni-Image-Editor). |
| `hf_mesh_3d` | 🧊 3D | Image → mesh 3D (app 3D · TRELLIS.2). |
| `hf_ocr` | 👁 Vision & Caméra | OCR PDF/image → texte (app Fichiers · M8). |
| `hf_scene_describe` | 👁 Vision & Caméra | Description scène / VQA (app Vision · Mage-VL). |
| `hf_trace_donate` | 🛠 Général / Utilitaires | Lien export traces Gaia → trace-commons. |
| `hf_transcribe` | 🔊 Audio & Voix | STT fallback (app Voix). |
| `hf_tts` | 🔊 Audio & Voix | TTS fallback (app Voix). |
| `mcp_sse_url` | 🛠 Général / Utilitaires | URL MCP SSE typique d'un Space (convention HF). |
| `stack_for_app` | 🛠 Général / Utilitaires | Détail fonctionnel d'une app. |

## 📦 unreal_bridge — 11

| Outil | Famille | Utilité |
|-------|---------|---------|
| `hermes_review_unreal` | 🎮 Unreal Engine | Hermes revue C++ Unreal |
| `hermes_unreal_workflow` | 🎮 Unreal Engine | Hermes workflow Unreal complet |
| `unreal_build` | 🎮 Unreal Engine | Unreal compilation UBT |
| `unreal_editor_command` | 🎮 Unreal Engine | Unreal commande console |
| `unreal_generate_cpp` | 🎮 Unreal Engine | Unreal générer C++ (Ollama) |
| `unreal_list_source` | 🎮 Unreal Engine | Unreal lister sources C++ |
| `unreal_project_info` | 🎮 Unreal Engine | Unreal info .uproject |
| `unreal_read_source` | 🎮 Unreal Engine | Unreal lire source |
| `unreal_remote_call` | 🎮 Unreal Engine | Unreal Remote Control call |
| `unreal_status` | 🎮 Unreal Engine | Unreal statut projet + Remote Control |
| `unreal_write_source` | 🎮 Unreal Engine | Unreal écrire source (Trust=0) |

## 📦 mcp_server — 10

| Outil | Famille | Utilité |
|-------|---------|---------|
| `evaluate_answer` | 🤖 Agents & Autopilot | Évaluateur M14 (Juge/Avocat/Évaluateur). |
| `face_recognize` | 👁 Vision & Caméra | Reconnaissance faciale via face_engine. |
| `generate_response` | 🛠 Général / Utilitaires | Génération LLM lourde sur Puissance (4070 Ti). |
| `get_config` | ⚙️ Système | Accès config gaia_common partagée. |
| `hermes_review_unreal_mcp` | 💻 Code & Dev | Revue C++ Unreal via portail Hermes. |
| `info` | 🛠 Général / Utilitaires | Statut MCP server (contrat gaia_common). |
| `judge_prompt` | 🛠 Général / Utilitaires | Prompt contractuel pour Juge M14. |
| `rag_search` | 🔍 Recherche | Recherche RAG centralisée (memory_store). |
| `unreal_generate_cpp_mcp` | 🛠 Général / Utilitaires | Génère du C++ UE5 via Ollama (workflow Hermes). |
| `unreal_status_mcp` | 🛠 Général / Utilitaires | Statut pont Unreal Engine (projet + Remote Control). |

## 📦 network_devices — 9

| Outil | Famille | Utilité |
|-------|---------|---------|
| `connected_devices` | 🌐 Réseau & Mesh | Appareils reellement connectes au LAN (IP + MAC + nom si resolu). |
| `identify_device` | 🌐 Réseau & Mesh | Interroge un appareil (IP): hostname + MAC + fabricant (OUI local). |
| `intrusions` | 🌐 Réseau & Mesh | Compare les appareils connectes a la whitelist. |
| `mark_known` | 🌐 Réseau & Mesh | Ajoute un MAC a la whitelist de confiance (action user uniquement). |
| `wifi_connect` | 🌐 Réseau & Mesh | Connecte au SSID. En SIM, persiste l'etat; sous Windows utilise netsh. |
| `wifi_disconnect` | 🌐 Réseau & Mesh | Deconnecte la carte Wi-Fi. |
| `wifi_networks` | 🌐 Réseau & Mesh | Compat: retourne le meme contrat normalise que wifi_scan(). |
| `wifi_scan` | 🌐 Réseau & Mesh | Liste les réseaux Wi-Fi visibles. |
| `wifi_status` | 🌐 Réseau & Mesh | Etat de la connexion Wi-Fi active (SSID, signal, etat). |

## 📦 bluetooth_devices — 8

| Outil | Famille | Utilité |
|-------|---------|---------|
| `bluetooth_backend` | 🛠 Général / Utilitaires | Retourne le backend Bluetooth actif ('sim' ou 'windows'). |
| `bluetooth_devices` | 🛠 Général / Utilitaires | Expose les périphériques avec addr/pair/connect/sync. |
| `bt_connect` | 🛠 Général / Utilitaires | Connecter un appareil Bluetooth. force=True contourne avec avertissement. |
| `bt_disconnect` | 🛠 Général / Utilitaires | Déconnecter un (ou tous les) appareil(s) Bluetooth. force=True avec avertissement. |
| `bt_pair` | 🛠 Général / Utilitaires | Appaire un appareil Bluetooth. force=True contourne avec avertissement. |
| `bt_scan` | 🛠 Général / Utilitaires | Scan Bluetooth : liste les appareils visibles (Windows réel). |
| `bt_status` | 🛠 Général / Utilitaires | État Bluetooth : powered, connected, paired_count, backend. |
| `bt_sync` | 🛠 Général / Utilitaires | Synchronise un appareil Bluetooth appairé. force=True avec avertissement. |

## 📦 pdf_tools — 8

| Outil | Famille | Utilité |
|-------|---------|---------|
| `pdf_extract_text` | 📄 Documents & PDF | Extrait le texte d'un PDF (via PyMuPDF/fitz). |
| `pdf_info` | 📄 Documents & PDF | Métadonnées et info d'un PDF. |
| `pdf_merge` | 📄 Documents & PDF | Fusionne plusieurs PDF en un seul. |
| `pdf_ocr` | 📄 Documents & PDF | OCR sur PDF (images scannées) via pymupdf + tesseract (marker-pdf fallback). |
| `pdf_secure` | 📄 Documents & PDF | Chiffre/protege un PDF (mots de passe + permissions). |
| `pdf_split` | 📄 Documents & PDF | Split un PDF en fichiers séparés. |
| `pdf_to_images` | 📄 Documents & PDF | Convertit pages PDF en images (PNG/JPG). |
| `tool` | 🛠 Général / Utilitaires | Décorateur pour enregistrer une fonction comme outil Gaia. |

## 📦 oauth_qr — 8

| Outil | Famille | Utilité |
|-------|---------|---------|
| `exchange_code` | 💻 Code & Dev | Google: echange le code d'auth contre un token (PKCE). |
| `get_access_token` | 🛠 Général / Utilitaires | Retourne un access_token utilisable (refresh proactif si proche expiration). |
| `load_token` | 🛠 Général / Utilitaires | Charge un token OAuth (usage interne v1.1). Ne jamais afficher ni logger. |
| `oauth_ui_enabled` | 🛠 Général / Utilitaires | Feature flag v1.1 — panneau OAuth actif (sinon lecture seule). |
| `poll` | 💻 Code & Dev | Verifie si l'utilisateur a autorise (Microsoft device-code). |
| `refresh_access_token` | 🛠 Général / Utilitaires | Rafraîchit access_token via refresh_token (Microsoft Graph / Google). |
| `revoke` | 🛠 Général / Utilitaires | Révoque le token local (Trust=0 — pas d'appel réseau). |
| `start` | 💻 Code & Dev | Genere URL d'auth + QR + etat de session. Retourne dict. |

## 📦 ruview_bridge — 8

| Outil | Famille | Utilité |
|-------|---------|---------|
| `claim_check` | 🛠 Général / Utilitaires | Lint text for untagged / overstated sensing accuracy claims. |
| `node_monitor` | 🛠 Général / Utilitaires | Assert CSI flowing — real backend checks serial, sim reports none. |
| `onboard` | 🛠 Général / Utilitaires | Pick RuView onboarding path (docker-demo|repo-build|live-esp32). |
| `presence` | 📡 Présence | Présence CSI réelle (ESP32). SIM seulement si GAIA_ALLOW_SIM=1. |
| `presence_real` | 📡 Présence | Présence réelle depuis ESP32 CSI. Erreur honnête si pas de matériel. |
| `presence_sim` | 👁 Vision & Caméra | Simulate coarse WiFi presence for a room (not camera). |
| `ruview_claim_check` | 📡 Sense | RuView claim-check |
| `ruview_presence` | 📡 Sense | RuView présence CSI |

## 📦 task_canvas — 7

| Outil | Famille | Utilité |
|-------|---------|---------|
| `compress_for_context` | 🤖 Agents & Autopilot | Résumé injectable dans le prompt agent (carte + métadonnées). |
| `field` | 🛠 Général / Utilitaires | Return an object to identify dataclass fields. |
| `load_ref` | 🛠 Général / Utilitaires | Drill-down : charge la preuve brute offloadée. |
| `memory_layers` | 🛠 Général / Utilitaires | Cartographie L0–L3 Gaia (long terme — complète memory_store v2.2). |
| `offload_result` | 🛠 Général / Utilitaires | Écrit la sortie brute dans refs/ et retourne le chemin relatif. |
| `record_action` | 🛠 Général / Utilitaires | Enregistre une action dans le canvas ; offload si volumineuse. |
| `to_mermaid` | 🛠 Général / Utilitaires | Génère un flowchart Mermaid compact à partir du canvas. |

## 📦 cam_ext — 6

| Outil | Famille | Utilité |
|-------|---------|---------|
| `camera_status` | 👁 Vision & Caméra | Etat d'une camera (ouverte, resolution, fps). |
| `extension_status` | 🛠 Général / Utilitaires | Etat des extensions (toutes si name vide). |
| `flash_firmware` | 👁 Vision & Caméra | Reflashe le firmware d'une camera avec un binaire signe local. |
| `inject_extension` | 👁 Vision & Caméra | Injecte une extension (script Python sandboxe) pour piloter la camera a distance. |
| `run_extension` | 👁 Vision & Caméra | Demarre une extension en boucle (lit la camera, passe frame a l'extension). |
| `stop_extension` | 🛠 Général / Utilitaires | Arrete une extension distante. |

## 📦 code_review_graph_bridge — 6

| Outil | Famille | Utilité |
|-------|---------|---------|
| `build_or_update` | 💻 Code & Dev | Build or update structural code graph (inventory réel des .py). |
| `crg_build` | 💻 Code & Dev | Code Review Graph build |
| `crg_impact` | 💻 Code & Dev | Code Review Graph impact |
| `get_impact_radius` | 💻 Code & Dev | Blast radius of changed files (SIM heuristic by directory). |
| `get_minimal_context` | 💻 Code & Dev | Ultra-compact context (~100 tokens). |
| `get_review_context` | 💻 Code & Dev | Compact review context for agent. |

## 📦 email_client — 6

| Outil | Famille | Utilité |
|-------|---------|---------|
| `confirm_send` | ✉️ Communication & Email | EXECUTE l'envoi (apres validation humaine uniquement). |
| `draft` | ✉️ Communication & Email | Prepare un brouillon. Stocke en memoire (pas d'envoi). Retourne draft_id. |
| `encrypt` | ✉️ Communication & Email | Alias public pour stockage OAuth (oauth_qr). |
| `extract_draft_id` | ✉️ Communication & Email | Extrait draft_id depuis réponse draft (top-level ou nested result). |
| `save_credentials` | ✉️ Communication & Email | Teste puis stocke (chiffre) les identifiants. JAMAIS en clair. |
| `test_connection` | ✉️ Communication & Email | Teste la connexion IMAP Gmail. Retourne {ok, error?}. |

## 📦 mcp_client — 6

| Outil | Famille | Utilité |
|-------|---------|---------|
| `get_mcp_client` | 🛠 Général / Utilitaires | Singleton thread-safe pour le client MCP. |
| `mcp_evaluate_answer` | 🤖 Agents & Autopilot | Auto-évaluation via MCP. |
| `mcp_face_recognize` | 👁 Vision & Caméra | Reconnaissance faciale via MCP. |
| `mcp_generate_response` | 🛠 Général / Utilitaires | Génération LLM via MCP. |
| `mcp_get_config` | ⚙️ Système | Récupère une config via MCP resource. |
| `mcp_rag_search` | 🔍 Recherche | Recherche RAG via MCP (fallback local si dispo). |

## 📦 worldmonitor_feed — 5

| Outil | Famille | Utilité |
|-------|---------|---------|
| `brief` | 🛠 Général / Utilitaires | Return an intelligence brief (real RSS if backend=real, else SIM cache). |
| `cache_status` | 🛠 Général / Utilitaires | List cached brief files. |
| `list_categories` | 🛠 Général / Utilitaires | List available brief categories. |
| `status` | 🛠 Général / Utilitaires | WorldMonitor feed status. |
| `worldmonitor_brief` | 🌍 World | WorldMonitor brief SIM |

## 📦 daily_agent — 5

| Outil | Famille | Utilité |
|-------|---------|---------|
| `agenda_dedup` | 🤖 Agents & Autopilot | Nettoie le fichier agenda.json des doublons par 'id' (idempotent). |
| `agenda_del` | 🤖 Agents & Autopilot | Supprime une entree par id (int). Retourne True si supprime. |
| `agenda_toggle` | 🤖 Agents & Autopilot | Bascule l'etat 'fait' d'une entree. Retourne le nouvel etat ou None. |
| `agenda_update` | 🤖 Agents & Autopilot | Met a jour texte/heure/categorie/priorite d'une entree. Retourne l'item ou None. |
| `ask_agent` | 🔊 Audio & Voix | Consigne -> LLM (M3). Consigne en role user via voice_respond (trust=0). |

## 📦 outlines_pipeline — 5

| Outil | Famille | Utilité |
|-------|---------|---------|
| `choice_generate` | 🛠 Général / Utilitaires | Force la sortie à l'une des `choices` (classification contrainte). |
| `ollama_chat` | ⚙️ Système | Interroge Ollama (endpoint OpenAI-compatible) de facon resiliente. |
| `parse_json` | 🛠 Général / Utilitaires | Parse JSON en tolérant les blocs markdown ```json ...``` et guillemets simples. |
| `route_nl` | 🛠 Général / Utilitaires | Route du langage naturel vers une app Gaia (structuré via Outlines). |
| `structured_generate` | 🛠 Général / Utilitaires | Génère un objet JSON strictement conforme au `schema` (Outlines). |

## 📦 gaia_notify — 5

| Outil | Famille | Utilité |
|-------|---------|---------|
| `entry_event` | 🌐 Réseau & Mesh | Notification entree (identification visage). |
| `exit_event` | 🌐 Réseau & Mesh | Notification sortie. |
| `intrusion_event` | 🌐 Réseau & Mesh | Notification intrusion reseau. |
| `mail_unread_event` | 🌐 Réseau & Mesh | Notification nouveaux courriels non lus (Microsoft Graph). |
| `notify` | 🌐 Réseau & Mesh | Envoie une notif push vers l'iPhone via ntfy. Degrade silencieusement. |

## 📦 github — 5

| Outil | Famille | Utilité |
|-------|---------|---------|
| `api_search_repos` | 🔍 Recherche | Recherche repos (nécessite token). NORME: gc.ok/gc.err. |
| `oauth_poll` | 🔍 Recherche | Poll OAuth GitHub. NORME: gc.ok/gc.err. |
| `oauth_revoke` | 🔍 Recherche | Révoque token local. NORME: gc.ok/gc.err. |
| `oauth_start` | 🔍 Recherche | Démarre OAuth GitHub device flow (QR). NORME: gc.ok/gc.err. |
| `oauth_token` | 🔍 Recherche | Retourne access_token ou None. NORME: str|None. |

## 📦 github_search — 5

| Outil | Famille | Utilité |
|-------|---------|---------|
| `analyze_local` | 🔍 Recherche | Analyse legere d'un repo clonne: liste fichiers, deps detectees, |
| `clone_or_pull` | 🔍 Recherche | Clone (ou pull) un repo localement. Trust=0: url validee par regex |
| `parse_repo` | 🔍 Recherche | Valide un lien GitHub et retourne (owner, repo) ou None. |
| `repo_info` | 🔍 Recherche | Metadonnees d'un repo (sans clone). |
| `search_repos` | 🔍 Recherche | Recherche publique de repos GitHub. Retourne liste de dicts ou |

## 📦 orca_orchestrator — 5

| Outil | Famille | Utilité |
|-------|---------|---------|
| `as_completed` | 🛠 Général / Utilitaires | An iterator over the given futures that yields each as it completes. |
| `fleet_status` | 🛠 Général / Utilitaires | List recent fleet runs. |
| `ollama_chat_safe` | 💻 Code & Dev | Point d'entrée UNIQUE vers Ollama (Volume 21). |
| `orca_spawn` | 🐋 Fleet | Orca fleet spawn (Autopilot) |
| `spawn_fleet` | 🤖 Agents & Autopilot | Spawn parallel goals via agents locaux / Ollama (Autopilot loop only). |

## 📦 skills — 5

| Outil | Famille | Utilité |
|-------|---------|---------|
| `skills_get` | 🧩 Skills | Charger une skill SKILL.md par nom |
| `skills_list` | 🧩 Skills | Lister les skills Agent Skills / legacy |
| `skills_match` | 🧩 Skills | Matcher une intention vers des skills (description) |
| `skills_registry_status` | 🧩 Skills | Registre skills + pont Jarvis portable |
| `skills_status` | 🧩 Skills | Statut du catalogue skills local |

## 📦 devices — 4

| Outil | Famille | Utilité |
|-------|---------|---------|
| `list_all` | 🛠 Général / Utilitaires | Vue d'ensemble pour l'UI / le gestionnaire. |
| `list_audio_devices` | 🔊 Audio & Voix | Retourne micros (input) et enceintes (output) via sounddevice. |
| `list_cameras` | 👁 Vision & Caméra | Retourne la liste des cameras detectees (index + nom dshow reel). |
| `list_dshow_names` | 🛠 Général / Utilitaires | Map index -> nom DirectShow reel via ffmpeg -list_devices (mis en cache). |

## 📦 image_perf — 4

| Outil | Famille | Utilité |
|-------|---------|---------|
| `apply_perf` | 👁 Vision & Caméra | Applique tous les leviers de perf au pipe. Point d'entrée unique. |
| `apply_slicing` | 👁 Vision & Caméra | Active/désactive l'attention slicing selon la VRAM disponible. |
| `compile_pipe` | 👁 Vision & Caméra | Applique torch.compile à l'UNet du pipe selon la politique configurée. |
| `probe_backend` | 👁 Vision & Caméra | Sonde RÉELLEMENT un backend torch.compile (compile + exécute un mini-réseau). |

## 📦 markitdown_ingest — 4

| Outil | Famille | Utilité |
|-------|---------|---------|
| `available` | 🛠 Général / Utilitaires | True si markitdown est installé (import gracieux, mis en cache). |
| `ingest_markitdown` | 📄 Documents & PDF | Convertit un document local (DOCX, PPTX, XLSX, HTML, RTF, EPUB, MSG...) |
| `read` | 🛠 Général / Utilitaires | Convertit un fichier en texte via markitdown. None si échec/indisponible. |
| `supported_extensions` | 🛠 Général / Utilitaires | Extensions que ce backend sait convertir (hors pdf/txt/md déjà natifs). |

## 📦 omniroute_local — 4

| Outil | Famille | Utilité |
|-------|---------|---------|
| `health` | 🛠 Général / Utilitaires | Gateway health (local only). |
| `list_routes` | 🛠 Général / Utilitaires | List offline routes (no cloud providers). |
| `omniroute` | 🧠 LLM | OmniRoute local route |
| `route` | 🛠 Général / Utilitaires | Route a chat prompt via proxy_manager / gaia_common (offline). |

## 📦 proxy_manager — 4

| Outil | Famille | Utilité |
|-------|---------|---------|
| `apply_to_env` | 🛠 Général / Utilitaires | Retourne un dict d'env (http_proxy/https_proxy) à fusionner pour `url`. |
| `proxy_for` | 🛠 Général / Utilitaires | Retourne l'URL du proxy à utiliser pour `url`, ou None (direct). |
| `update_proxy_config` | ⚙️ Système | Met à jour la config proxy à la volée (runtime). |
| `urlparse` | 🛠 Général / Utilitaires | Parse a URL into 6 components: |

## 📦 agent_loop — 3

| Outil | Famille | Utilité |
|-------|---------|---------|
| `get_agent_loop` | 🤖 Agents & Autopilot | Retourne l'instance active de la boucle d'agent, ou en crée une nouvelle si nécessaire. |
| `start_autonomy_thread` | 🤖 Agents & Autopilot | Démarre le thread de boucle d'autonomie en arrière-plan. |
| `stop_autonomy_thread` | 🤖 Agents & Autopilot | Arrête le thread d'autonomie. |

## 📦 api_security — 3

| Outil | Famille | Utilité |
|-------|---------|---------|
| `is_gaia_path` | 🛠 Général / Utilitaires | True si 'path' (deja resolu) reste sous GAIA_ROOT. |
| `resolve_gaia_file` | 🛠 Général / Utilitaires | Retourne le chemin absolu securise sous gc.cfg("base", r"D:\Gaia"), ou None si blocage. |
| `safe_join` | 🛠 Général / Utilitaires | Retourne le chemin absolu sécurisé sous `base`, ou None si traversal détecté. |

## 📦 code_reviewer — 3

| Outil | Famille | Utilité |
|-------|---------|---------|
| `apply_fixed_code` | 💻 Code & Dev | Applique le code corrige sur disque (ecriture directe). |
| `review_code` | 💻 Code & Dev | Relit et corrige un fichier source du projet via le correcteur configure. |
| `review_file` | 💻 Code & Dev | Relit et corrige un fichier source via le modele configure (mode reflexion haut). |

## 📦 smart_agenda — 3

| Outil | Famille | Utilité |
|-------|---------|---------|
| `agenda_add` | 🛠 Général / Utilitaires | Ajoute une entree agenda. heure 'HH:MM' validee par regex ou None. |
| `agenda_due_now` | 🛠 Général / Utilitaires | Entrees dont heure == maintenant (HH:MM). Marque fait pour eviter le |
| `agenda_list` | 🛠 Général / Utilitaires | Retourne l'agenda, deduplique par 'id' (garde l'entree la plus recente |

## 📦 dspy_pipeline — 3

| Outil | Famille | Utilité |
|-------|---------|---------|
| `bootstrap_fewshot` | 🛠 Général / Utilitaires | BootstrapFewShot (DSPy 2.x) sur données LOCALES uniquement. |
| `get_lm` | 🛠 Général / Utilitaires | Retourne un dspy.LM pointant sur Ollama local (lazy, singleton). |
| `get_signature` | 🛠 Général / Utilitaires | Retourne la Signature DSPy v2 (lazy : dspy requis seulement ici). |

## 📦 image_gen — 3

| Outil | Famille | Utilité |
|-------|---------|---------|
| `generate` | 👁 Vision & Caméra | Genere une image depuis un prompt libre. Supporte txt2img ET img2img. |
| `list_images` | 👁 Vision & Caméra | Liste les images generees (plus recentes d'abord). |
| `set_custom_output_dir` | 👁 Vision & Caméra | Définit un dossier de sortie personnalisé pour les images générées. |

## 📦 gaia_dreams — 3

| Outil | Famille | Utilité |
|-------|---------|---------|
| `dream_all` | 🎨 Créatif | Historique des reves (plus recents d'abord). |
| `dream_cycle` | 🎨 Créatif | Genere un reve de Gaia a partir de ses souvenirs. Retourne le dict reve. |
| `dream_last` | 🎨 Créatif | Retourne le dernier reve (ou None). |

## 📦 hf_spaces_bridge — 3

| Outil | Famille | Utilité |
|-------|---------|---------|
| `call_space_stub` | 🤖 Agents & Autopilot | Placeholder — implémentation v2.1 : parser agents.md + gradio_api/call. |
| `list_recommended` | 🛠 Général / Utilitaires | Liste les Spaces filtrés pour Gaia. |
| `quote` | 💻 Code & Dev | quote('abc def') -> 'abc%20def' |

## 📦 image_quality — 3

| Outil | Famille | Utilité |
|-------|---------|---------|
| `apply_preset` | 👁 Vision & Caméra | Retourne (steps, guidance) effectifs selon le preset demandé. |
| `enrich_prompt` | 👁 Vision & Caméra | Enrichit un prompt court via le LLM local (Ollama). Gracieux. |
| `variante_seed` | 👁 Vision & Caméra | Retourne un nouveau seed pour une variante (même prompt, seed différent). |

## 📦 learning_resources — 3

| Outil | Famille | Utilité |
|-------|---------|---------|
| `find_course` | 🎓 Learning | Trouve des cours CS en video gratuits (MIT/Harvard/Stanford/Berkeley/CMU...). |
| `get_volume` | 🎓 Learning | Retourne une feuille de route d'apprentissage (volume 1-5) avec cours reel. |
| `list_course_domains` | 🎓 Learning | Liste les 26 domaines disponibles dans le catalogue de cours video CS. |

## 📦 litellm_pipeline — 3

| Outil | Famille | Utilité |
|-------|---------|---------|
| `chat` | 🛠 Général / Utilitaires | Chat unifié via LiteLLM (Ollama local). Fallback ollama_chat. |
| `chat_on` | 💻 Code & Dev | Route la requête vers l'Ollama du nœud cible (IP via node registry). |
| `complete` | 🛠 Général / Utilitaires | Helper rapide prompt->reponse. |

## 📦 openship_deploy — 3

| Outil | Famille | Utilité |
|-------|---------|---------|
| `openship_deploy` | 📦 Deploy | Openship deploy SIM (Autopilot) |
| `openship_list` | 📦 Deploy | Openship lister projets |
| `openship_status` | 📦 Deploy | Openship status projet |

## 📦 backup_integrity — 2

| Outil | Famille | Utilité |
|-------|---------|---------|
| `backup` | 👁 Vision & Caméra | Sauvegarde une liste de dossiers sources vers `dest` avec manifest. |
| `verify_backup` | 🗄 Archive | Vérifie l'intégrité d'une sauvegarde en recalculant les hash SHA256. |

## 📦 crawl4ai_store — 2

| Outil | Famille | Utilité |
|-------|---------|---------|
| `crawl_and_index` | 🛠 Général / Utilitaires | Crawl une liste d'URLs et indexe le contenu dans Qdrant. |
| `crawl_sync` | 🛠 Général / Utilitaires | Version synchrone (asyncio.run) pour usage hors boucle event. |

## 📦 domotic — 2

| Outil | Famille | Utilité |
|-------|---------|---------|
| `list_devices` | 🛠 Général / Utilitaires | Liste les appareils domotiques (depuis cache local, offline). |
| `toggle` | ⚙️ Système | Bascule/definit l'etat d'un appareil. entity_id valide par regex. |

## 📦 face_config — 2

| Outil | Famille | Utilité |
|-------|---------|---------|
| `is_recommended_applied` | 👁 Vision & Caméra | True si le seuil utilise dans face_engine correspond a la recommandation. |
| `recommended_threshold` | 👁 Vision & Caméra | Retourne le seuil de similarite recommande (0.60, valide par T12). |

## 📦 face_consolidate — 2

| Outil | Famille | Utilité |
|-------|---------|---------|
| `consolidate_from_frame` | 👁 Vision & Caméra | Analyse une frame BGR. Retourne le dict resultat de consolidation. |
| `list_archive` | 👁 Vision & Caméra | Liste les captures archivees (proches). |

## 📦 files — 2

| Outil | Famille | Utilité |
|-------|---------|---------|
| `delete` | 🛠 Général / Utilitaires | Supprime un fichier/dossier (relatif a gc.cfg('base')). Retourne le succès. |
| `gaia_vault_shortcuts` | ⚙️ Système | Raccourcis vers les dossiers Gaia-Vault (résolus via config, pas en dur). |

## 📦 gaia_offload — 2

| Outil | Famille | Utilité |
|-------|---------|---------|
| `ping` | 🛠 Général / Utilitaires | True si le backend Ollama repond. |
| `select_backend` | 🛠 Général / Utilitaires | Retourne l'ollama_base a utiliser pour la tache. |

## 📦 gaia_standardizer — 2

| Outil | Famille | Utilité |
|-------|---------|---------|
| `standardize_file` | 💻 Code & Dev | Standardise un fichier Python. |
| `standardize_project` | 💻 Code & Dev | Standardise tout le projet. |

## 📦 gaia_trace_export — 2

| Outil | Famille | Utilité |
|-------|---------|---------|
| `actions_to_messages` | 🤖 Agents & Autopilot | Convertit l'historique agent_loop en lignes STS. |
| `anonymize_text` | ✉️ Communication & Email | Retire secrets, emails, chemins Gaia et IPs cluster. |

## 📦 instructor_pipeline — 2

| Outil | Famille | Utilité |
|-------|---------|---------|
| `extract` | 🛠 Général / Utilitaires | Extrait un objet typé (Pydantic/dataclass) depuis `prompt` via Instructor. |
| `patch_litellm` | 🛠 Général / Utilitaires | Patche litellm.global_httpx_client pour activer Instructor globalement. |

## 📦 network_force_recovery — 2

| Outil | Famille | Utilité |
|-------|---------|---------|
| `recover_bt_action` | 🌐 Réseau & Mesh | Tente de réparer un échec BT forcé (pair/connect/sync/disconnect). |
| `recover_wifi_connect` | 🌐 Réseau & Mesh | Tente de réparer un échec wifi_connect(force=True). |

## 📦 prompt_contract — 2

| Outil | Famille | Utilité |
|-------|---------|---------|
| `create_contract` | 🛠 Général / Utilitaires | Factory pour créer un contrat. |
| `register_default_contracts` | 👁 Vision & Caméra | Enregistre les contrats par défaut (Juge, Avocat, Évaluateur, Vision, RAG, Créatif). |

## 📦 usb_watch — 2

| Outil | Famille | Utilité |
|-------|---------|---------|
| `detect_changes` | 🛠 Général / Utilitaires | Compare un etat precedent avec le scan actuel (sur instance_id PnP). |
| `scan` | 👁 Vision & Caméra | Scan complet : cameras PnP + cameras ouvertes (devices.py). |

## 📦 voice_engine — 2

| Outil | Famille | Utilité |
|-------|---------|---------|
| `apply_feedback` | 🔊 Audio & Voix | Ajuste la voix selon un retour utilisateur. Retourne un message ou None. |
| `speak` | 🔊 Audio & Voix | Lit le texte a voix haute via Piper (offline, module Python). |

## 📦 kernel:node — 2

| Outil | Famille | Utilité |
|-------|---------|---------|
| `nodes_healthcheck` | ⚙️ Système | Vérifier la santé des nœuds |
| `nodes_list` | ⚙️ Système | Lister les nœuds du cluster |

## 📦 gaia_apps_manifest — 2

| Outil | Famille | Utilité |
|-------|---------|---------|
| `gaia_apps_manifest_status` | ⚙️ Système | Manifest unifié 21 apps — alignement registry/stack HF |
| `gaia_reorg_audit` | ⚙️ Système | Audit réorg agents — manifest + ponts agent_loop |

## 📦 vision_engine — 1

| Outil | Famille | Utilité |
|-------|---------|---------|
| `dataclass` | 👁 Vision & Caméra | Add dunder methods based on the fields defined in the class. |

## 📦 telemetry — 1

| Outil | Famille | Utilité |
|-------|---------|---------|
| `asdict` | 🛠 Général / Utilitaires | Return the fields of a dataclass instance as a new dictionary mapping |

## 📦 chat_history — 1

| Outil | Famille | Utilité |
|-------|---------|---------|
| `append` | 🎨 Créatif | Ajoute un tour (role: 'user'|'gaia'). Retourne l'entree creee. |

## 📦 code_review_supervisor — 1

| Outil | Famille | Utilité |
|-------|---------|---------|
| `scan_py` | 💻 Code & Dev | Liste tous les .py du projet (hors excludes). |

## 📦 contextual_voice — 1

| Outil | Famille | Utilité |
|-------|---------|---------|
| `build_greeting` | 🔊 Audio & Voix | Construit une formule de salutation contextuelle (string). |

## 📦 gaia_coder — 1

| Outil | Famille | Utilité |
|-------|---------|---------|
| `gen_code` | 💻 Code & Dev | Genere du code Python. Si validate=True, verifie la compilation. |

## 📦 gaia_dreams_image — 1

| Outil | Famille | Utilité |
|-------|---------|---------|
| `illustrate` | 👁 Vision & Caméra | Genere une image illustrant le texte (reve). Retourne dict NORME. |

## 📦 gaia_mesh — 1

| Outil | Famille | Utilité |
|-------|---------|---------|
| `load_nodes` | 🌐 Réseau & Mesh | Charge la liste des noeuds depuis nodes.json (local ou cle). |

## 📦 hardware_diag — 1

| Outil | Famille | Utilité |
|-------|---------|---------|
| `diagnose` | ⚙️ Système | Renvoie un diagnostic matériel complet sous forme de dict. |

## 📦 kernel:audit — 1

| Outil | Famille | Utilité |
|-------|---------|---------|
| `gaialyzer` | 🔍 Audit | Auditer la structure du projet (9 invariants) |

## 📦 kernel:router — 1

| Outil | Famille | Utilité |
|-------|---------|---------|
| `router_dispatch` | 🧭 Router | Dispatcher une intention vers la bonne route |

## 📦 kernel:scaffolder — 1

| Outil | Famille | Utilité |
|-------|---------|---------|
| `scaffold_module` | 💻 Code & Dev | Créer un nouveau module depuis un template |

## 📦 kernel:vault — 1

| Outil | Famille | Utilité |
|-------|---------|---------|
| `vault_query` | ⚙️ Système | Interroger le vault de connaissance |

## 📦 kernel:eventbus — 1

| Outil | Famille | Utilité |
|-------|---------|---------|
| `eventbus_history` | ⚙️ Système | Consulter l'historique des événements |
