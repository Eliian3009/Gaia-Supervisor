use gaia_audit::AuditLogger;
use gaia_core::modules::ModuleRegistry;
use gaia_trust::ConfirmationAuthority;
use std::sync::Mutex;
use std::time::Duration;

pub struct AppState {
    pub module_registry: Mutex<ModuleRegistry>,
    pub audit_logger: AuditLogger,
    pub confirmation_authority: ConfirmationAuthority,
}

impl Default for AppState {
    fn default() -> Self {
        let audit_logger = AuditLogger::in_memory().expect("in-memory audit logger");
        let confirmation_authority = ConfirmationAuthority::new(Duration::from_secs(60))
            .with_audit_logger(audit_logger.clone());

        Self {
            module_registry: Mutex::new(ModuleRegistry::default()),
            audit_logger,
            confirmation_authority,
        }
    }
}

pub mod commands {
    use gaia_audit::{AuditEntry, AuditFilter};
    use gaia_core::modules::ModuleMetadata;
    use gaia_trust::{ConfirmationDecision, ConfirmationDraft, ConfirmationDraftRequest};
    use serde::Serialize;
    use tauri::State;
    use crate::AppState;

    #[derive(Debug, Serialize)]
    pub struct AppInfo {
        pub name: &'static str,
        pub version: &'static str,
        pub active_modules: Vec<ModuleMetadata>,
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
            commands::query_audit_logs
        ])
}
