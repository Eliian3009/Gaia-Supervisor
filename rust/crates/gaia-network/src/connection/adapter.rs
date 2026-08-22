use super::types::{
    NetworkConnectionAction, NetworkConnectionCapabilities, NetworkConnectionTarget,
    PermissionCheckResult,
};
use thiserror::Error;

#[derive(Debug, Error)]
pub enum AdapterError {
    #[error("Platform unsupported: {0}")]
    Unsupported(String),
    #[error("Permission denied: {0}")]
    PermissionDenied(String),
    #[error("Execution failed: {0}")]
    Execution(String),
    #[error("Target not found: {0}")]
    TargetNotFound(String),
}

pub trait NetworkConnectionAdapter: Send + Sync {
    fn platform_name(&self) -> &str;

    fn get_capabilities(&self) -> NetworkConnectionCapabilities;

    fn check_permission(
        &self,
        action: NetworkConnectionAction,
        target: &NetworkConnectionTarget,
    ) -> PermissionCheckResult;

    fn is_action_supported(&self, action: NetworkConnectionAction) -> bool;

    fn preview_description(
        &self,
        action: NetworkConnectionAction,
        target: &NetworkConnectionTarget,
    ) -> String;

    fn credential_reference(
        &self,
        _action: NetworkConnectionAction,
        _target: &NetworkConnectionTarget,
    ) -> Option<super::types::CredentialStoreReference> {
        None
    }

    fn execute(
        &self,
        action: NetworkConnectionAction,
        target: &NetworkConnectionTarget,
    ) -> Result<(), AdapterError>;
}
