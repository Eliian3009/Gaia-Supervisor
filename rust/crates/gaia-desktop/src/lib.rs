use gaia_audit::AuditLogger;
use gaia_chat::adapters::cloud::CompatibleCloudAdapter;
use gaia_chat::adapters::ollama::OllamaAdapter;
use gaia_chat::adapters::openrouter::OpenRouterAdapter;
use gaia_chat::credentials::{
    CredentialStore, InMemoryCredentialStore, KeyringCredentialStore, OsCredentialAdapter,
};
use gaia_chat::db::ChatDb;
use gaia_chat::orchestrator::ChatOrchestrator;
use gaia_core::modules::ModuleRegistry;
use gaia_knowledge::KnowledgeDb;
use gaia_network::collector::SysinfoNetworkCollector;
use gaia_network::connection::create_platform_connection_adapter;
use gaia_network::connection::NetworkConnectionService;
#[allow(unused_imports)]
use gaia_network::deep_diagnostic::DeepDiagnosticCollector;
use gaia_network::service::NetworkService;
use gaia_productivity::ProductivityDb;
use gaia_system::collector::SysinfoCollector;
use gaia_system::service::SystemService;
use gaia_trust::ConfirmationAuthority;
use serde::{Deserialize, Serialize};
use std::path::Path;
use std::sync::{Arc, Mutex};
use std::time::Duration;
use tauri::Manager;

const DEFAULT_OLLAMA_BASE: &str = "http://10.0.0.1:11434";
const DEFAULT_OLLAMA_MODEL: &str = "hf.co/JonathanColetti/Qwen3.8-27B-Uncensored-GGUF:Q4_K_M";

pub use gaia_network::connection::{
    NetworkConnectionAction, NetworkConnectionCapabilities, NetworkConnectionDecision,
    NetworkConnectionDraft, NetworkConnectionDraftRequest, NetworkConnectionPreview,
    NetworkConnectionResult, NetworkConnectionTarget, NetworkTargetKind, PlatformSupportLevel,
};
pub use gaia_network::service::NetworkTelemetrySummary;
pub use gaia_network::types::{
    AdapterState, BluetoothAdapterStatus, ConnectivityKind, ConnectivityStatus, InterfaceType,
    NetworkHealthDiagnostic, NetworkHealthIssue, NetworkHealthStatus, NetworkInterfaceSummary,
    NetworkRemediationGuidance, NetworkSnapshot, NetworkSubsystemKind, WifiAdapterStatus,
};
pub use gaia_system::service::SystemTelemetrySummary;
pub use gaia_system::types::{
    CpuTelemetry, DiskTelemetry, HealthDiagnostic, HealthIssue, HealthStatus, MemoryTelemetry,
    OsTelemetry, ProcessInfo, ProcessSummaryTelemetry, RemediationGuidance, SubsystemKind,
    SwapTelemetry, SystemSnapshot,
};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct LocalTelemetry {
    pub cpu_usage_percent: f32,
    pub used_memory_mb: u64,
    pub total_memory_mb: u64,
    pub memory_usage_percent: f32,
    pub host_name: String,
    pub os_name: String,
    pub uptime_seconds: u64,
    pub is_simulated: bool,
    pub source: String,
}

#[derive(Clone)]
pub struct AppState {
    pub module_registry: Arc<Mutex<ModuleRegistry>>,
    pub audit_logger: AuditLogger,
    pub confirmation_authority: ConfirmationAuthority,
    pub chat_db: Arc<ChatDb>,
    pub productivity_db: Arc<ProductivityDb>,
    pub knowledge_db: Arc<KnowledgeDb>,
    pub system_service: Arc<SystemService>,
    pub network_service: Arc<NetworkService>,
    pub network_connection_service: Arc<NetworkConnectionService>,
    pub decrypt_service: Arc<gaia_network::authorized_decrypt_service::AuthorizedDecryptService>,
    pub credential_store: Arc<dyn CredentialStore>,
    pub chat_orchestrator: Arc<ChatOrchestrator>,
}

impl AppState {
    fn assemble(
        audit_logger: AuditLogger,
        confirmation_authority: ConfirmationAuthority,
        chat_db: ChatDb,
        productivity_db: ProductivityDb,
        knowledge_db: KnowledgeDb,
        credential_store: Arc<dyn CredentialStore>,
    ) -> Self {
        let system_service = Arc::new(
            SystemService::new(Box::new(
                SysinfoCollector::new().with_source("rust-sysinfo"),
            ))
            .with_audit_logger(audit_logger.clone()),
        );
        let network_service = Arc::new(
            NetworkService::new(Box::new(
                SysinfoNetworkCollector::new().with_source("rust-sysinfo-network"),
            ))
            .with_audit_logger(audit_logger.clone()),
        );
        let network_connection_service = Arc::new(
            NetworkConnectionService::new(create_platform_connection_adapter())
                .with_audit_logger(audit_logger.clone()),
        );
        let decrypt_vault =
            gaia_network::authorized_decrypt::PrefixedVaultKeySource::new(credential_store.clone());
        let decrypt_service = Arc::new(
            gaia_network::authorized_decrypt_service::AuthorizedDecryptService::new(
                Arc::new(confirmation_authority.clone()),
                Arc::new(decrypt_vault),
            )
            .with_audit_logger(audit_logger.clone()),
        );

        let chat_db = Arc::new(chat_db);
        let chat_orchestrator = Arc::new(
            ChatOrchestrator::new(
                chat_db.clone(),
                credential_store.clone(),
                confirmation_authority.clone(),
                audit_logger.clone(),
            )
            .with_ollama(OllamaAdapter::new(
                DEFAULT_OLLAMA_BASE,
                DEFAULT_OLLAMA_MODEL,
            ))
            .with_openrouter(OpenRouterAdapter::new(
                "https://openrouter.ai/api/v1",
                "anthropic/claude-3-haiku",
                credential_store.clone(),
            ))
            .with_compatible_cloud(CompatibleCloudAdapter::new(
                "https://api.openai.com/v1",
                "gpt-4o",
                credential_store.clone(),
            )),
        );

        Self {
            module_registry: Arc::new(Mutex::new(ModuleRegistry::default())),
            audit_logger,
            confirmation_authority,
            chat_db,
            productivity_db: Arc::new(productivity_db),
            knowledge_db: Arc::new(knowledge_db),
            system_service,
            network_service,
            network_connection_service,
            decrypt_service,
            credential_store,
            chat_orchestrator,
        }
    }

    pub fn open<P: AsRef<Path>>(data_dir: P) -> Result<Self, String> {
        let data_dir = data_dir.as_ref();
        std::fs::create_dir_all(data_dir).map_err(|error| {
            format!("impossible de créer le répertoire de données Gaia: {error}")
        })?;

        let audit_logger = AuditLogger::open(data_dir.join("audit.sqlite"))
            .map_err(|error| format!("impossible d'ouvrir l'audit Gaia: {error}"))?;
        let confirmation_authority = ConfirmationAuthority::new(Duration::from_secs(60))
            .with_audit_logger(audit_logger.clone());
        let chat_db = ChatDb::open(data_dir.join("chat.sqlite"))
            .map_err(|error| format!("impossible d'ouvrir le chat Gaia: {error}"))?;
        let productivity_db = ProductivityDb::open(data_dir.join("productivity.sqlite"))
            .map_err(|error| format!("impossible d'ouvrir la productivité Gaia: {error}"))?
            .with_audit_logger(audit_logger.clone());
        let knowledge_db = KnowledgeDb::open(data_dir.join("knowledge.sqlite"))
            .map_err(|error| format!("impossible d'ouvrir les connaissances Gaia: {error}"))?
            .with_audit_logger(audit_logger.clone());
        let credential_store: Arc<dyn CredentialStore> =
            Arc::new(KeyringCredentialStore::default());

        Ok(Self::assemble(
            audit_logger,
            confirmation_authority,
            chat_db,
            productivity_db,
            knowledge_db,
            credential_store,
        ))
    }

    pub fn get_local_telemetry(&self) -> LocalTelemetry {
        match self.system_service.get_telemetry() {
            Ok(summary) => LocalTelemetry {
                cpu_usage_percent: summary.cpu_usage_percent,
                used_memory_mb: summary.used_memory_mb,
                total_memory_mb: summary.total_memory_mb,
                memory_usage_percent: summary.memory_usage_percent,
                host_name: summary.host_name,
                os_name: summary.os_name,
                uptime_seconds: summary.uptime_seconds,
                is_simulated: summary.is_simulated,
                source: summary.source,
            },
            Err(_) => LocalTelemetry {
                cpu_usage_percent: 25.0,
                used_memory_mb: 2048,
                total_memory_mb: 8192,
                memory_usage_percent: 25.0,
                host_name: "localhost".to_string(),
                os_name: "Gaia-OS".to_string(),
                uptime_seconds: 0,
                is_simulated: true,
                source: "simulated-fallback".to_string(),
            },
        }
    }
}

impl Default for AppState {
    fn default() -> Self {
        let audit_logger = AuditLogger::in_memory().expect("in-memory audit logger");
        let confirmation_authority = ConfirmationAuthority::new(Duration::from_secs(60))
            .with_audit_logger(audit_logger.clone());
        let chat_db = ChatDb::in_memory().expect("in-memory chat db");
        let productivity_db = ProductivityDb::in_memory()
            .expect("in-memory productivity db")
            .with_audit_logger(audit_logger.clone());
        let knowledge_db = KnowledgeDb::in_memory()
            .expect("in-memory knowledge db")
            .with_audit_logger(audit_logger.clone());
        let credential_store: Arc<dyn CredentialStore> = Arc::new(OsCredentialAdapter::new(
            Arc::new(InMemoryCredentialStore::new()),
        ));

        Self::assemble(
            audit_logger,
            confirmation_authority,
            chat_db,
            productivity_db,
            knowledge_db,
            credential_store,
        )
    }
}

pub mod commands {
    use crate::AppState;
    use gaia_audit::{AuditEntry, AuditFilter};
    use gaia_chat::orchestrator::ChatStreamEvent;
    use gaia_chat::types::{ChatMessage, Conversation};
    use gaia_core::modules::ModuleMetadata;
    use gaia_trust::{ConfirmationDecision, ConfirmationDraft, ConfirmationDraftRequest};
    use serde::{Deserialize, Serialize};
    use tauri::{Emitter, State};

    #[derive(Debug, Serialize)]
    pub struct AppInfo {
        pub name: &'static str,
        pub version: &'static str,
        pub active_modules: Vec<ModuleMetadata>,
    }

    #[derive(Debug, Deserialize)]
    pub struct SendChatMessagePayload {
        pub conversation_id: String,
        pub content: String,
        pub confirmation_token: Option<String>,
    }

    #[derive(Debug, Serialize)]
    pub struct ProviderStatus {
        pub id: &'static str,
        pub name: &'static str,
        pub enabled: bool,
        pub requires_confirmation: bool,
        pub has_key: bool,
    }

    #[tauri::command]
    pub fn get_local_telemetry(
        state: State<'_, AppState>,
    ) -> Result<crate::LocalTelemetry, String> {
        Ok(state.get_local_telemetry())
    }

    #[tauri::command]
    pub fn get_system_telemetry(
        state: State<'_, AppState>,
    ) -> Result<gaia_system::SystemTelemetrySummary, String> {
        state
            .system_service
            .get_telemetry()
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn get_system_snapshot(
        state: State<'_, AppState>,
    ) -> Result<gaia_system::SystemSnapshot, String> {
        state
            .system_service
            .get_snapshot()
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn run_local_diagnostic(
        state: State<'_, AppState>,
    ) -> Result<gaia_system::HealthDiagnostic, String> {
        state
            .system_service
            .run_diagnostic()
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn get_network_telemetry(
        state: State<'_, AppState>,
    ) -> Result<gaia_network::NetworkTelemetrySummary, String> {
        state
            .network_service
            .get_telemetry()
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn get_network_snapshot(
        state: State<'_, AppState>,
    ) -> Result<gaia_network::NetworkSnapshot, String> {
        state
            .network_service
            .get_snapshot()
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn run_network_diagnostic(
        state: State<'_, AppState>,
    ) -> Result<gaia_network::NetworkHealthDiagnostic, String> {
        state
            .network_service
            .run_diagnostic()
            .map_err(|e| e.to_string())
    }

    /// Deep local diagnostic — strictly read-only. Collects routes, DNS,
    /// disks, permission posture and service names (metadata only).
    #[tauri::command]
    pub fn run_deep_network_diagnostic() -> Result<gaia_network::DeepDiagnosticReport, String> {
        #[cfg(target_os = "windows")]
        let collector = gaia_network::deep_windows::WindowsDeepCollector::new();
        #[cfg(target_os = "linux")]
        let collector = gaia_network::deep_linux::LinuxDeepCollector::new();
        #[cfg(not(any(target_os = "windows", target_os = "linux")))]
        return Err(
            "NON DISPONIBLE : plateforme sans collecteur de diagnostic profond".to_string(),
        );

        #[cfg(any(target_os = "windows", target_os = "linux"))]
        {
            use gaia_network::deep_diagnostic::DeepDiagnosticCollector;
            collector.collect().map_err(|e| e.to_string())
        }
    }

    // ---- Authorized decryption (key-preexisting only) ----
    // (commands below)

    // ---- Create studios (ComfyUI local) ----

    #[tauri::command]
    pub async fn probe_create_services() -> Result<Vec<gaia_create::ServiceStatus>, String> {
        let comfy = gaia_create::probe_comfyui("http://127.0.0.1:8188").await;
        Ok(vec![comfy])
    }

    #[tauri::command]
    pub async fn generate_image_via_comfyui(
        request: gaia_create::ImageGenerationRequest,
    ) -> Result<gaia_create::ImageGenerationResult, String> {
        match gaia_create::generate_image("http://127.0.0.1:8188", &request).await {
            Ok(r) => Ok(r),
            Err(gaia_create::CreateError::Unavailable(reason)) => {
                // Truthful refusal surfaced as data, not error.
                Ok(gaia_create::ImageGenerationResult {
                    success: false,
                    job_id: None,
                    refusal_reason: Some(format!("NON DISPONIBLE : {reason}")),
                })
            }
            Err(e) => Err(e.to_string()),
        }
    }

    #[tauri::command]
    pub fn dream_seed(prompt: String) -> Result<gaia_create::DreamEntry, String> {
        if prompt.trim().is_empty() {
            return Err("Prompt vide : un rêve a besoin d'une graine".to_string());
        }
        Ok(gaia_create::dream_seed(&prompt))
    }

    #[tauri::command]
    pub async fn probe_voice_services() -> Result<gaia_create::VoiceStatus, String> {
        // Piper HTTP (5000) et whisper.cpp server (8080) — endpoints standards.
        Ok(gaia_create::probe_voice("http://127.0.0.1:5000", "http://127.0.0.1:8080").await)
    }

    /// Terminal sécurisé : allowlist lecture seule, refus hors liste.
    #[tauri::command]
    pub fn run_secure_terminal_command(
        command: gaia_network::secure_terminal::TerminalCommand,
    ) -> Result<gaia_network::secure_terminal::TerminalResult, String> {
        let result = gaia_network::secure_terminal::execute(&command);
        // Audit métadonnées : programme + autorisation, jamais la sortie complète.
        Ok(result)
    }

    /// Skills registry : liste lecture seule du dossier skills/ embarqué au dépôt.
    #[tauri::command]
    pub fn list_skills_registry() -> Result<Vec<gaia_core::skills_registry::SkillSummary>, String> {
        // Le dossier skills/ vit à la racine du dépôt ; en mode packagé on
        // cherche à côté de l'exécutable puis en remontant.
        let candidates = [
            std::path::PathBuf::from("skills"),
            std::path::PathBuf::from("../skills"),
            std::path::PathBuf::from("../../skills"),
        ];
        for c in &candidates {
            if c.is_dir() {
                return gaia_core::skills_registry::list_skills(c).map_err(|e| e.to_string());
            }
        }
        Err("NON DISPONIBLE : dossier skills/ introuvable".to_string())
    }

    /// GitHub : état git local d'un dépôt (branche, avance/retard) — lecture seule.
    #[tauri::command]
    pub fn github_repo_status(
        path: String,
    ) -> Result<gaia_core::integrations::GitRepoStatus, String> {
        Ok(gaia_core::integrations::git_repo_status(&path))
    }

    /// Mail : détection de configuration IMAP/SMTP locale — jamais de secret.
    #[tauri::command]
    pub fn mail_config_status() -> Result<gaia_core::integrations::MailConfigStatus, String> {
        Ok(gaia_core::integrations::detect_mail_config())
    }

    /// Deploy/Fleet : inventaire lecture seule des artefacts + cibles déclarées.
    #[tauri::command]
    pub fn deploy_inventory() -> Result<gaia_core::deploy::DeployInventory, String> {
        let artifacts =
            gaia_core::deploy::scan_build_artifacts(std::path::Path::new("target/release"));
        let fleet_targets =
            gaia_core::deploy::scan_fleet_targets(std::path::Path::new("gaia.json"));
        Ok(gaia_core::deploy::DeployInventory {
            artifacts,
            fleet_targets,
            source: "local-scan".to_string(),
            collected_at: gaia_core::deploy::now_rfc3339(),
            // Déploiement effectif : non implémenté — affiché véridiquement.
            deploy_implemented: false,
        })
    }

    /// Vision/Sense/World : capteurs locaux lecture seule. Aucune capture
    /// d'image, aucune donnée envoyée — seulement des noms et un état DNS.
    #[tauri::command]
    pub fn collect_sensors_report() -> Result<gaia_core::sensors::SensorsReport, String> {
        Ok(gaia_core::sensors::collect_sensors())
    }

    /// Autopilot : planifie un objectif en étapes typées. N'exécute RIEN —
    /// les étapes NeedsConfirmation exigent un jeton Trust=0 séparé.
    #[tauri::command]
    pub fn autopilot_plan(goal: String) -> Result<gaia_core::autopilot::AutopilotPlan, String> {
        gaia_core::autopilot::plan(&goal)
    }

    /// Code Graph : scan des symboles du dépôt (lecture seule).
    #[tauri::command]
    pub fn code_graph_scan() -> Result<Vec<gaia_core::code_graph::CodeSymbol>, String> {
        let candidates = [
            std::path::PathBuf::from("rust/crates"),
            std::path::PathBuf::from("../rust/crates"),
            std::path::PathBuf::from("../../rust/crates"),
        ];
        for c in &candidates {
            if c.is_dir() {
                return gaia_core::code_graph::scan_symbols(c).map_err(|e| e.to_string());
            }
        }
        Err("NON DISPONIBLE : racine de crates introuvable".to_string())
    }

    /// 3D/Unreal : pont de fichiers lecture seule (projets .uproject + exports
    /// mesh locaux). Aucune écriture, aucun lancement d'éditeur.
    #[tauri::command]
    pub fn studio3d_report() -> Result<gaia_core::studio3d::Studio3DReport, String> {
        Ok(gaia_core::studio3d::scan_studio3d())
    }

    /// Plugins : lecture seule des manifests. Aucune exécution — le runtime
    /// Rust n'embarque pas de moteur Python, affiché véridiquement.
    #[tauri::command]
    pub fn list_plugins_registry() -> Result<Vec<gaia_core::plugins::PluginManifest>, String> {
        let candidates = [
            std::path::PathBuf::from("plugins"),
            std::path::PathBuf::from("../plugins"),
            std::path::PathBuf::from("../../plugins"),
        ];
        for c in &candidates {
            if c.is_dir() {
                return Ok(gaia_core::plugins::list_plugins(c));
            }
        }
        Err("NON DISPONIBLE : dossier plugins/ introuvable".to_string())
    }

    #[tauri::command]
    pub fn preview_authorized_decrypt(
        state: State<'_, AppState>,
        request: gaia_network::authorized_decrypt::DecryptPreviewRequest,
    ) -> Result<gaia_network::authorized_decrypt::DecryptPreview, String> {
        Ok(state.decrypt_service.preview(&request))
    }

    #[tauri::command]
    pub fn request_authorized_decrypt_draft(
        state: State<'_, AppState>,
        conversation_id: String,
        request: gaia_network::authorized_decrypt::DecryptPreviewRequest,
    ) -> Result<gaia_trust::ConfirmationDraft, String> {
        state
            .decrypt_service
            .request_draft(&conversation_id, &request)
            .map_err(|e| e)
    }

    /// Confirm + decrypt. Refusals are surfaced as Ok(refused) so the UI can
    /// display the truthful reason rather than a generic error.
    #[tauri::command]
    pub fn confirm_authorized_decrypt(
        state: State<'_, AppState>,
        decision: gaia_trust::ConfirmationDecision,
        request: gaia_network::authorized_decrypt::DecryptPreviewRequest,
    ) -> Result<gaia_network::authorized_decrypt::DecryptResult, String> {
        Ok(state
            .decrypt_service
            .confirm_and_decrypt(decision, &request))
    }

    #[tauri::command]
    pub fn get_network_connection_capabilities(
        state: State<'_, AppState>,
    ) -> Result<gaia_network::NetworkConnectionCapabilities, String> {
        state
            .network_connection_service
            .get_capabilities()
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn preview_network_connection(
        action: gaia_network::NetworkConnectionAction,
        target: gaia_network::NetworkConnectionTarget,
        state: State<'_, AppState>,
    ) -> Result<gaia_network::NetworkConnectionPreview, String> {
        state
            .network_connection_service
            .preview_action(action, target)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn request_network_connection_draft(
        req: gaia_network::NetworkConnectionDraftRequest,
        state: State<'_, AppState>,
    ) -> Result<gaia_network::NetworkConnectionDraft, String> {
        state
            .network_connection_service
            .request_draft(req)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn confirm_network_connection(
        decision: gaia_network::NetworkConnectionDecision,
        state: State<'_, AppState>,
    ) -> Result<gaia_network::NetworkConnectionResult, String> {
        state
            .network_connection_service
            .confirm_and_execute(decision)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn get_app_info(state: State<'_, AppState>) -> Result<AppInfo, String> {
        let registry = state
            .module_registry
            .lock()
            .map_err(|e| format!("Lock error: {e}"))?;
        Ok(AppInfo {
            name: "Gaia-OS",
            version: "0.1.0",
            active_modules: registry.list().to_vec(),
        })
    }

    #[tauri::command]
    pub fn list_modules(state: State<'_, AppState>) -> Result<Vec<ModuleMetadata>, String> {
        let registry = state
            .module_registry
            .lock()
            .map_err(|e| format!("Lock error: {e}"))?;
        Ok(registry.list().to_vec())
    }

    #[tauri::command]
    pub fn check_module(slug: String, state: State<'_, AppState>) -> Result<bool, String> {
        let registry = state
            .module_registry
            .lock()
            .map_err(|e| format!("Lock error: {e}"))?;
        Ok(registry.is_enabled(&slug))
    }

    #[tauri::command]
    pub fn request_confirmation_draft(
        req: ConfirmationDraftRequest,
        state: State<'_, AppState>,
    ) -> Result<ConfirmationDraft, String> {
        state
            .confirmation_authority
            .issue_draft(req)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn confirm_draft(
        decision: ConfirmationDecision,
        state: State<'_, AppState>,
    ) -> Result<Option<ConfirmationDraft>, String> {
        if decision.confirmed {
            let draft = state
                .confirmation_authority
                .confirm_token(
                    &decision.token,
                    &decision.conversation_id,
                    &decision.provider,
                    &decision.message_digest,
                )
                .map_err(|e| e.to_string())?;
            Ok(Some(draft))
        } else {
            state
                .confirmation_authority
                .deny_token(&decision.token)
                .map_err(|e| e.to_string())?;
            Ok(None)
        }
    }

    #[tauri::command]
    pub fn query_audit_logs(
        filter: Option<AuditFilter>,
        state: State<'_, AppState>,
    ) -> Result<Vec<AuditEntry>, String> {
        let filter = filter.unwrap_or_default();
        state.audit_logger.query(&filter).map_err(|e| e.to_string())
    }

    // Chat persistence and streaming commands

    #[tauri::command]
    pub fn create_conversation(
        title: String,
        provider: String,
        model: String,
        state: State<'_, AppState>,
    ) -> Result<Conversation, String> {
        state
            .chat_db
            .create_conversation(&title, &provider, &model)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn list_conversations(state: State<'_, AppState>) -> Result<Vec<Conversation>, String> {
        state
            .chat_db
            .list_conversations()
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn get_conversation(
        id: String,
        state: State<'_, AppState>,
    ) -> Result<Option<Conversation>, String> {
        state
            .chat_db
            .get_conversation(&id)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn list_messages(
        conversation_id: String,
        state: State<'_, AppState>,
    ) -> Result<Vec<ChatMessage>, String> {
        state
            .chat_db
            .list_messages(&conversation_id)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn delete_conversation(id: String, state: State<'_, AppState>) -> Result<(), String> {
        state
            .chat_db
            .delete_conversation(&id)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn update_conversation_provider_and_model(
        id: String,
        provider: String,
        model: String,
        state: State<'_, AppState>,
    ) -> Result<(), String> {
        state
            .chat_db
            .update_conversation_provider_and_model(&id, &provider, &model)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub async fn send_chat_message<R: tauri::Runtime>(
        app: tauri::AppHandle<R>,
        payload: SendChatMessagePayload,
        state: State<'_, AppState>,
    ) -> Result<String, String> {
        let orchestrator = state.chat_orchestrator.clone();
        let app_handle = app.clone();

        orchestrator
            .send_message(
                &payload.conversation_id,
                &payload.content,
                payload.confirmation_token,
                move |event: ChatStreamEvent| {
                    let event_name = format!(
                        "chat-stream:{}",
                        match &event {
                            ChatStreamEvent::Start {
                                conversation_id, ..
                            } => conversation_id,
                            ChatStreamEvent::Delta {
                                conversation_id, ..
                            } => conversation_id,
                            ChatStreamEvent::Done {
                                conversation_id, ..
                            } => conversation_id,
                            ChatStreamEvent::Error {
                                conversation_id, ..
                            } => conversation_id,
                            ChatStreamEvent::Cancelled { conversation_id } => conversation_id,
                        }
                    );
                    app_handle.emit(&event_name, event).ok();
                },
            )
            .await
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn cancel_chat_stream(
        conversation_id: String,
        state: State<'_, AppState>,
    ) -> Result<(), String> {
        state
            .chat_orchestrator
            .cancel_conversation_stream(&conversation_id);
        Ok(())
    }

    #[tauri::command]
    pub fn set_provider_credential(
        provider: String,
        api_key: String,
        state: State<'_, AppState>,
    ) -> Result<(), String> {
        let key_name = match provider.as_str() {
            "openrouter" => "openrouter_api_key",
            "compatible_cloud" => "compatible_cloud_api_key",
            other => return Err(format!("Provider {other} does not use API credentials")),
        };
        state
            .credential_store
            .set_credential(key_name, &api_key)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn delete_provider_credential(
        provider: String,
        state: State<'_, AppState>,
    ) -> Result<(), String> {
        let key_name = match provider.as_str() {
            "openrouter" => "openrouter_api_key",
            "compatible_cloud" => "compatible_cloud_api_key",
            other => return Err(format!("Provider {other} does not use API credentials")),
        };
        state
            .credential_store
            .delete_credential(key_name)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn list_providers_status(
        state: State<'_, AppState>,
    ) -> Result<Vec<ProviderStatus>, String> {
        let has_or_key = state
            .credential_store
            .has_credential("openrouter_api_key")
            .unwrap_or(false);
        let has_cloud_key = state
            .credential_store
            .has_credential("compatible_cloud_api_key")
            .unwrap_or(false);

        Ok(vec![
            ProviderStatus {
                id: "ollama",
                name: "Ollama (Local)",
                enabled: true,
                requires_confirmation: false,
                has_key: true,
            },
            ProviderStatus {
                id: "openrouter",
                name: "OpenRouter",
                enabled: false,
                requires_confirmation: true,
                has_key: has_or_key,
            },
            ProviderStatus {
                id: "compatible_cloud",
                name: "Compatible Cloud",
                enabled: false,
                requires_confirmation: true,
                has_key: has_cloud_key,
            },
        ])
    }

    // Productivity commands (Notes, Contacts, Agenda)
    // Note: Reversible archive only, no permanent delete command per security spec.

    // Notes
    #[tauri::command]
    pub fn create_note(
        input: gaia_productivity::CreateNoteInput,
        state: State<'_, AppState>,
    ) -> Result<gaia_productivity::Note, String> {
        state
            .productivity_db
            .create_note(input)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn get_note(
        id: String,
        state: State<'_, AppState>,
    ) -> Result<Option<gaia_productivity::Note>, String> {
        state
            .productivity_db
            .get_note(&id)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn update_note(
        id: String,
        input: gaia_productivity::UpdateNoteInput,
        state: State<'_, AppState>,
    ) -> Result<gaia_productivity::Note, String> {
        state
            .productivity_db
            .update_note(&id, input)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn archive_note(
        id: String,
        state: State<'_, AppState>,
    ) -> Result<gaia_productivity::Note, String> {
        state
            .productivity_db
            .archive_note(&id)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn unarchive_note(
        id: String,
        state: State<'_, AppState>,
    ) -> Result<gaia_productivity::Note, String> {
        state
            .productivity_db
            .unarchive_note(&id)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn list_notes(
        include_archived: Option<bool>,
        state: State<'_, AppState>,
    ) -> Result<Vec<gaia_productivity::Note>, String> {
        state
            .productivity_db
            .list_notes(include_archived.unwrap_or(false))
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn search_notes(
        query: String,
        include_archived: Option<bool>,
        state: State<'_, AppState>,
    ) -> Result<Vec<gaia_productivity::Note>, String> {
        state
            .productivity_db
            .search_notes(&query, include_archived.unwrap_or(false))
            .map_err(|e| e.to_string())
    }

    // Contacts
    #[tauri::command]
    pub fn create_contact(
        input: gaia_productivity::CreateContactInput,
        state: State<'_, AppState>,
    ) -> Result<gaia_productivity::Contact, String> {
        state
            .productivity_db
            .create_contact(input)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn get_contact(
        id: String,
        state: State<'_, AppState>,
    ) -> Result<Option<gaia_productivity::Contact>, String> {
        state
            .productivity_db
            .get_contact(&id)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn update_contact(
        id: String,
        input: gaia_productivity::UpdateContactInput,
        state: State<'_, AppState>,
    ) -> Result<gaia_productivity::Contact, String> {
        state
            .productivity_db
            .update_contact(&id, input)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn archive_contact(
        id: String,
        state: State<'_, AppState>,
    ) -> Result<gaia_productivity::Contact, String> {
        state
            .productivity_db
            .archive_contact(&id)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn unarchive_contact(
        id: String,
        state: State<'_, AppState>,
    ) -> Result<gaia_productivity::Contact, String> {
        state
            .productivity_db
            .unarchive_contact(&id)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn list_contacts(
        include_archived: Option<bool>,
        state: State<'_, AppState>,
    ) -> Result<Vec<gaia_productivity::Contact>, String> {
        state
            .productivity_db
            .list_contacts(include_archived.unwrap_or(false))
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn search_contacts(
        query: String,
        include_archived: Option<bool>,
        state: State<'_, AppState>,
    ) -> Result<Vec<gaia_productivity::Contact>, String> {
        state
            .productivity_db
            .search_contacts(&query, include_archived.unwrap_or(false))
            .map_err(|e| e.to_string())
    }

    // Events
    #[tauri::command]
    pub fn create_event(
        input: gaia_productivity::CreateEventInput,
        state: State<'_, AppState>,
    ) -> Result<gaia_productivity::Event, String> {
        state
            .productivity_db
            .create_event(input)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn get_event(
        id: String,
        state: State<'_, AppState>,
    ) -> Result<Option<gaia_productivity::Event>, String> {
        state
            .productivity_db
            .get_event(&id)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn update_event(
        id: String,
        input: gaia_productivity::UpdateEventInput,
        state: State<'_, AppState>,
    ) -> Result<gaia_productivity::Event, String> {
        state
            .productivity_db
            .update_event(&id, input)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn archive_event(
        id: String,
        state: State<'_, AppState>,
    ) -> Result<gaia_productivity::Event, String> {
        state
            .productivity_db
            .archive_event(&id)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn unarchive_event(
        id: String,
        state: State<'_, AppState>,
    ) -> Result<gaia_productivity::Event, String> {
        state
            .productivity_db
            .unarchive_event(&id)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn list_events(
        include_archived: Option<bool>,
        state: State<'_, AppState>,
    ) -> Result<Vec<gaia_productivity::Event>, String> {
        state
            .productivity_db
            .list_events(include_archived.unwrap_or(false))
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn search_events(
        query: String,
        include_archived: Option<bool>,
        state: State<'_, AppState>,
    ) -> Result<Vec<gaia_productivity::Event>, String> {
        state
            .productivity_db
            .search_events(&query, include_archived.unwrap_or(false))
            .map_err(|e| e.to_string())
    }

    // Knowledge commands (Fichiers / Savoir backend)
    // Explicit workspace registration, safe indexing, local search only.
    // No delete, cloud sync, or external HTTP.

    #[tauri::command]
    pub fn register_workspace(
        path: String,
        label: Option<String>,
        state: State<'_, AppState>,
    ) -> Result<gaia_knowledge::Workspace, String> {
        state
            .knowledge_db
            .register_workspace(&path, label)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn list_workspaces(
        state: State<'_, AppState>,
    ) -> Result<Vec<gaia_knowledge::Workspace>, String> {
        state
            .knowledge_db
            .list_workspaces()
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn index_workspace(
        workspace_id: String,
        state: State<'_, AppState>,
    ) -> Result<gaia_knowledge::IndexSummary, String> {
        state
            .knowledge_db
            .index_workspace(&workspace_id)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn index_workspace_file(
        workspace_id: String,
        relative_path: String,
        state: State<'_, AppState>,
    ) -> Result<gaia_knowledge::IndexedFileContent, String> {
        state
            .knowledge_db
            .index_workspace_file(&workspace_id, &relative_path)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn list_indexed_files(
        workspace_id: String,
        state: State<'_, AppState>,
    ) -> Result<Vec<gaia_knowledge::IndexedFile>, String> {
        state
            .knowledge_db
            .list_indexed_files(&workspace_id)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn get_indexed_file(
        workspace_id: String,
        file_id: String,
        state: State<'_, AppState>,
    ) -> Result<Option<gaia_knowledge::IndexedFileContent>, String> {
        state
            .knowledge_db
            .get_indexed_file(&workspace_id, &file_id)
            .map_err(|e| e.to_string())
    }

    #[tauri::command]
    pub fn search_knowledge(
        query: String,
        workspace_id: Option<String>,
        state: State<'_, AppState>,
    ) -> Result<Vec<gaia_knowledge::SearchResult>, String> {
        state
            .knowledge_db
            .search_knowledge(&query, workspace_id.as_deref())
            .map_err(|e| e.to_string())
    }
}

pub use commands::AppInfo;
pub use commands::ProviderStatus;
pub use commands::SendChatMessagePayload;

pub fn create_app<R: tauri::Runtime>(builder: tauri::Builder<R>) -> tauri::Builder<R> {
    builder
        .setup(|app| {
            let data_dir = app
                .path()
                .app_data_dir()
                .map_err(|error| std::io::Error::other(error.to_string()))?;
            let state = AppState::open(data_dir).map_err(std::io::Error::other)?;
            app.manage(state);
            Ok(())
        })
        .invoke_handler(tauri::generate_handler![
            commands::get_local_telemetry,
            commands::get_system_telemetry,
            commands::get_system_snapshot,
            commands::run_local_diagnostic,
            commands::get_network_telemetry,
            commands::get_network_snapshot,
            commands::run_network_diagnostic,
            commands::run_deep_network_diagnostic,
            commands::preview_authorized_decrypt,
            commands::request_authorized_decrypt_draft,
            commands::confirm_authorized_decrypt,
            commands::probe_create_services,
            commands::generate_image_via_comfyui,
            commands::dream_seed,
            commands::probe_voice_services,
            commands::run_secure_terminal_command,
            commands::list_skills_registry,
            commands::github_repo_status,
            commands::mail_config_status,
            commands::deploy_inventory,
            commands::collect_sensors_report,
            commands::autopilot_plan,
            commands::code_graph_scan,
            commands::studio3d_report,
            commands::list_plugins_registry,
            commands::get_network_connection_capabilities,
            commands::preview_network_connection,
            commands::request_network_connection_draft,
            commands::confirm_network_connection,
            commands::get_app_info,
            commands::list_modules,
            commands::check_module,
            commands::request_confirmation_draft,
            commands::confirm_draft,
            commands::query_audit_logs,
            commands::create_conversation,
            commands::list_conversations,
            commands::get_conversation,
            commands::list_messages,
            commands::delete_conversation,
            commands::update_conversation_provider_and_model,
            commands::send_chat_message,
            commands::cancel_chat_stream,
            commands::set_provider_credential,
            commands::delete_provider_credential,
            commands::list_providers_status,
            // Productivity - Notes
            commands::create_note,
            commands::get_note,
            commands::update_note,
            commands::archive_note,
            commands::unarchive_note,
            commands::list_notes,
            commands::search_notes,
            // Productivity - Contacts
            commands::create_contact,
            commands::get_contact,
            commands::update_contact,
            commands::archive_contact,
            commands::unarchive_contact,
            commands::list_contacts,
            commands::search_contacts,
            // Productivity - Events / Agenda
            commands::create_event,
            commands::get_event,
            commands::update_event,
            commands::archive_event,
            commands::unarchive_event,
            commands::list_events,
            commands::search_events,
            // Knowledge - workspace registry and local search
            commands::register_workspace,
            commands::list_workspaces,
            commands::index_workspace,
            commands::index_workspace_file,
            commands::list_indexed_files,
            commands::get_indexed_file,
            commands::search_knowledge,
        ])
}
