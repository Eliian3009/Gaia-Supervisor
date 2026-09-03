use super::adapter::{AdapterError, NetworkConnectionAdapter};
use super::types::{
    CredentialStoreReference, NetworkConnectionAction, NetworkConnectionCapabilities,
    NetworkConnectionTarget, PermissionCheckResult, PlatformSupportLevel,
};

#[derive(Debug, Clone)]
pub enum MockAdapterMode {
    SuccessAll,
    PermissionDenied,
    UnsupportedPlatform,
    WifiWithCredential,
}

#[derive(Debug, Clone)]
pub struct MockAdapterConfig {
    pub mode: MockAdapterMode,
}

impl MockAdapterConfig {
    pub fn success_all() -> Self {
        Self {
            mode: MockAdapterMode::SuccessAll,
        }
    }

    pub fn permission_denied() -> Self {
        Self {
            mode: MockAdapterMode::PermissionDenied,
        }
    }

    pub fn unsupported_platform() -> Self {
        Self {
            mode: MockAdapterMode::UnsupportedPlatform,
        }
    }

    pub fn wifi_with_credential() -> Self {
        Self {
            mode: MockAdapterMode::WifiWithCredential,
        }
    }
}

pub struct MockNetworkConnectionAdapter {
    config: MockAdapterConfig,
}

impl MockNetworkConnectionAdapter {
    pub fn new(config: MockAdapterConfig) -> Self {
        Self { config }
    }

    fn all_supported_caps(
        platform: &str,
        level: PlatformSupportLevel,
    ) -> NetworkConnectionCapabilities {
        NetworkConnectionCapabilities {
            platform: platform.to_string(),
            support_level: level,
            wifi_connect: level != PlatformSupportLevel::NotSupported,
            wifi_disconnect: level != PlatformSupportLevel::NotSupported,
            ethernet_connect: level != PlatformSupportLevel::NotSupported,
            ethernet_disconnect: level != PlatformSupportLevel::NotSupported,
            bluetooth_pair: level != PlatformSupportLevel::NotSupported,
            bluetooth_unpair: level != PlatformSupportLevel::NotSupported,
            bluetooth_connect: level != PlatformSupportLevel::NotSupported,
            bluetooth_disconnect: level != PlatformSupportLevel::NotSupported,
            unavailable_reason: if level == PlatformSupportLevel::NotSupported {
                Some("Plateforme simulée non supportée".to_string())
            } else {
                None
            },
        }
    }
}

impl NetworkConnectionAdapter for MockNetworkConnectionAdapter {
    fn platform_name(&self) -> &str {
        match self.config.mode {
            MockAdapterMode::UnsupportedPlatform => "mock-unsupported",
            _ => "mock-network-adapter",
        }
    }

    fn get_capabilities(&self) -> NetworkConnectionCapabilities {
        match self.config.mode {
            MockAdapterMode::UnsupportedPlatform => {
                Self::all_supported_caps("mock-unsupported", PlatformSupportLevel::NotSupported)
            }
            _ => Self::all_supported_caps("mock-network-adapter", PlatformSupportLevel::Full),
        }
    }

    fn check_permission(
        &self,
        _action: NetworkConnectionAction,
        _target: &NetworkConnectionTarget,
    ) -> PermissionCheckResult {
        match self.config.mode {
            MockAdapterMode::PermissionDenied => PermissionCheckResult {
                granted: false,
                detail: Some("Permission réseau refusée par le système (simulation)".to_string()),
            },
            MockAdapterMode::UnsupportedPlatform => PermissionCheckResult {
                granted: false,
                detail: Some("Plateforme non supportée".to_string()),
            },
            _ => PermissionCheckResult {
                granted: true,
                detail: None,
            },
        }
    }

    fn is_action_supported(&self, _action: NetworkConnectionAction) -> bool {
        !matches!(self.config.mode, MockAdapterMode::UnsupportedPlatform)
    }

    fn preview_description(
        &self,
        action: NetworkConnectionAction,
        target: &NetworkConnectionTarget,
    ) -> String {
        format!(
            "Confirmer {} sur {} ({})",
            action.as_str(),
            target.display_name,
            target.target_id
        )
    }

    fn credential_reference(
        &self,
        _action: NetworkConnectionAction,
        target: &NetworkConnectionTarget,
    ) -> Option<CredentialStoreReference> {
        if matches!(self.config.mode, MockAdapterMode::WifiWithCredential)
            && target.target_kind == super::types::NetworkTargetKind::Wifi
        {
            Some(CredentialStoreReference {
                store_id: "gaia-network-wifi".to_string(),
                key_id: format!("wifi:{}", target.target_id),
            })
        } else {
            None
        }
    }

    fn execute(
        &self,
        action: NetworkConnectionAction,
        target: &NetworkConnectionTarget,
    ) -> Result<(), AdapterError> {
        match self.config.mode {
            MockAdapterMode::PermissionDenied => Err(AdapterError::PermissionDenied(
                "Permission refusée".to_string(),
            )),
            MockAdapterMode::UnsupportedPlatform => Err(AdapterError::Unsupported(
                "Plateforme non supportée".to_string(),
            )),
            MockAdapterMode::WifiWithCredential => {
                // Internal secret used only during execution, never logged
                let _secret = "SuperSecretPassword123";
                let _ = (action, target);
                Ok(())
            }
            MockAdapterMode::SuccessAll => Ok(()),
        }
    }
}
