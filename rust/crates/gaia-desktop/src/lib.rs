use gaia_core::modules::ModuleRegistry;
use std::sync::Mutex;

pub struct AppState {
    pub module_registry: Mutex<ModuleRegistry>,
}

impl Default for AppState {
    fn default() -> Self {
        Self {
            module_registry: Mutex::new(ModuleRegistry::default()),
        }
    }
}

pub mod commands {
    use gaia_core::modules::ModuleMetadata;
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
}

pub use commands::AppInfo;

pub fn create_app<R: tauri::Runtime>(builder: tauri::Builder<R>) -> tauri::Builder<R> {
    builder
        .manage(AppState::default())
        .invoke_handler(tauri::generate_handler![
            commands::get_app_info,
            commands::list_modules,
            commands::check_module
        ])
}

