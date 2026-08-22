use super::adapter::{AdapterError, NetworkConnectionAdapter};
use super::types::{
    NetworkConnectionAction, NetworkConnectionCapabilities, NetworkConnectionTarget,
    PermissionCheckResult, PlatformSupportLevel,
};

pub struct WindowsNetworkConnectionAdapter;

impl WindowsNetworkConnectionAdapter {
    pub fn new() -> Self {
        Self
    }
}

impl Default for WindowsNetworkConnectionAdapter {
    fn default() -> Self {
        Self::new()
    }
}

impl NetworkConnectionAdapter for WindowsNetworkConnectionAdapter {
    fn platform_name(&self) -> &str {
        "windows-network-adapter"
    }

    fn get_capabilities(&self) -> NetworkConnectionCapabilities {
        NetworkConnectionCapabilities {
            platform: "windows".to_string(),
            support_level: PlatformSupportLevel::NotSupported,
            wifi_connect: false,
            wifi_disconnect: false,
            ethernet_connect: false,
            ethernet_disconnect: false,
            bluetooth_pair: false,
            bluetooth_unpair: false,
            bluetooth_connect: false,
            bluetooth_disconnect: false,
            unavailable_reason: Some(
                "Adaptateur Windows non implémenté dans cet environnement — aucune simulation"
                    .to_string(),
            ),
        }
    }

    fn check_permission(
        &self,
        _action: NetworkConnectionAction,
        _target: &NetworkConnectionTarget,
    ) -> PermissionCheckResult {
        PermissionCheckResult {
            granted: false,
            detail: Some("Adaptateur Windows non disponible".to_string()),
        }
    }

    fn is_action_supported(&self, _action: NetworkConnectionAction) -> bool {
        false
    }

    fn preview_description(
        &self,
        action: NetworkConnectionAction,
        target: &NetworkConnectionTarget,
    ) -> String {
        format!(
            "{} sur {} (non supporté sur Windows dans cette version)",
            action.as_str(),
            target.display_name
        )
    }

    fn execute(
        &self,
        _action: NetworkConnectionAction,
        _target: &NetworkConnectionTarget,
    ) -> Result<(), AdapterError> {
        Err(AdapterError::Unsupported(
            "Adaptateur Windows non implémenté — échec véridique".to_string(),
        ))
    }
}
