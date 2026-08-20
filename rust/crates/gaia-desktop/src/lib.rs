use gaia_audit::AuditLogger;
use gaia_chat::adapters::cloud::CompatibleCloudAdapter;
use gaia_chat::adapters::ollama::OllamaAdapter;
use gaia_chat::adapters::openrouter::OpenRouterAdapter;
use gaia_chat::credentials::{CredentialStore, InMemoryCredentialStore, OsCredentialAdapter};
use gaia_chat::db::ChatDb;
use gaia_chat::orchestrator::ChatOrchestrator;
use gaia_core::modules::ModuleRegistry;
use gaia_trust::ConfirmationAuthority;
use std::sync::{Arc, Mutex};
use std::time::Duration;

#[derive(Clone)]
pub struct AppState {
    pub module_registry: Arc<Mutex<ModuleRegistry>>,
    pub audit_logger: AuditLogger,
    pub confirmation_authority: ConfirmationAuthority,
    pub chat_db: Arc<ChatDb>,
    pub credential_store: Arc<dyn CredentialStore>,
    pub chat_orchestrator: Arc<ChatOrchestrator>,
}

impl Default for AppState {
    fn default() -> Self {
        let audit_logger = AuditLogger::in_memory().expect("in-memory audit logger");
        let confirmation_authority = ConfirmationAuthority::new(Duration::from_secs(60))
            .with_audit_logger(audit_logger.clone());
        let chat_db = Arc::new(ChatDb::in_memory().expect("in-memory chat db"));
        let credential_store: Arc<dyn CredentialStore> =
            Arc::new(OsCredentialAdapter::new(Arc::new(InMemoryCredentialStore::new())));

        let ollama = OllamaAdapter::new("http://127.0.0.1:11434", "qwen2.5:3b");
        let openrouter = OpenRouterAdapter::new(
            "https://openrouter.ai/api/v1",
            "anthropic/claude-3-haiku",
            credential_store.clone(),
        );
        let compatible_cloud = CompatibleCloudAdapter::new(
            "https://api.openai.com/v1",
            "gpt-4o",
            credential_store.clone(),
        );

        let chat_orchestrator = Arc::new(
            ChatOrchestrator::new(
                chat_db.clone(),
                credential_store.clone(),
                confirmation_authority.clone(),
                audit_logger.clone(),
            )
            .with_ollama(ollama)
            .with_openrouter(openrouter)
            .with_compatible_cloud(compatible_cloud),
        );

        Self {
            module_registry: Arc::new(Mutex::new(ModuleRegistry::default())),
            audit_logger,
            confirmation_authority,
            chat_db,
            credential_store,
            chat_orchestrator,
        }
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
        state
            .audit_logger
            .query(&filter)
            .map_err(|e| e.to_string())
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
                    let event_name = format!("chat-stream:{}", match &event {
                        ChatStreamEvent::Start { conversation_id, .. } => conversation_id,
                        ChatStreamEvent::Delta { conversation_id, .. } => conversation_id,
                        ChatStreamEvent::Done { conversation_id, .. } => conversation_id,
                        ChatStreamEvent::Error { conversation_id, .. } => conversation_id,
                        ChatStreamEvent::Cancelled { conversation_id } => conversation_id,
                    });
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
}

pub use commands::AppInfo;

pub fn create_app<R: tauri::Runtime>(builder: tauri::Builder<R>) -> tauri::Builder<R> {
    builder
        .manage(AppState::default())
        .invoke_handler(tauri::generate_handler![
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
        ])
}
