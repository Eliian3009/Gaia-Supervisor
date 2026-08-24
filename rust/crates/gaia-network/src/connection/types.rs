use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum NetworkConnectionAction {
    WifiConnect,
    WifiDisconnect,
    EthernetConnect,
    EthernetDisconnect,
    BluetoothPair,
    BluetoothUnpair,
    BluetoothConnect,
    BluetoothDisconnect,
}

impl NetworkConnectionAction {
    pub fn as_str(&self) -> &'static str {
        match self {
            Self::WifiConnect => "wifi_connect",
            Self::WifiDisconnect => "wifi_disconnect",
            Self::EthernetConnect => "ethernet_connect",
            Self::EthernetDisconnect => "ethernet_disconnect",
            Self::BluetoothPair => "bluetooth_pair",
            Self::BluetoothUnpair => "bluetooth_unpair",
            Self::BluetoothConnect => "bluetooth_connect",
            Self::BluetoothDisconnect => "bluetooth_disconnect",
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum NetworkTargetKind {
    Wifi,
    Ethernet,
    Bluetooth,
}

impl NetworkTargetKind {
    pub fn as_str(&self) -> &'static str {
        match self {
            Self::Wifi => "wifi",
            Self::Ethernet => "ethernet",
            Self::Bluetooth => "bluetooth",
        }
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct NetworkConnectionTarget {
    pub target_id: String,
    pub target_kind: NetworkTargetKind,
    pub display_name: String,
    pub interface_name: Option<String>,
    pub mac_address: Option<String>,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum PlatformSupportLevel {
    Full,
    Partial,
    NotSupported,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct NetworkConnectionCapabilities {
    pub platform: String,
    pub support_level: PlatformSupportLevel,
    pub wifi_connect: bool,
    pub wifi_disconnect: bool,
    pub ethernet_connect: bool,
    pub ethernet_disconnect: bool,
    pub bluetooth_pair: bool,
    pub bluetooth_unpair: bool,
    pub bluetooth_connect: bool,
    pub bluetooth_disconnect: bool,
    pub unavailable_reason: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CredentialStoreReference {
    pub store_id: String,
    pub key_id: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct NetworkConnectionPreview {
    pub action: NetworkConnectionAction,
    pub target: NetworkConnectionTarget,
    pub description: String,
    pub action_digest: String,
    pub is_supported: bool,
    pub permission_granted: bool,
    pub permission_detail: Option<String>,
    pub is_confirmable: bool,
    pub credential_ref: Option<CredentialStoreReference>,
    pub risk_summary: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct NetworkConnectionDraftRequest {
    pub action: NetworkConnectionAction,
    pub target: NetworkConnectionTarget,
    pub action_digest: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct NetworkConnectionDraft {
    pub token: String,
    pub action: NetworkConnectionAction,
    pub target: NetworkConnectionTarget,
    pub action_digest: String,
    pub description: String,
    pub created_at: String,
    pub expires_at: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct NetworkConnectionDecision {
    pub token: String,
    pub action: NetworkConnectionAction,
    pub target: NetworkConnectionTarget,
    pub action_digest: String,
    pub confirmed: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct NetworkConnectionResult {
    pub success: bool,
    pub action: NetworkConnectionAction,
    pub target: NetworkConnectionTarget,
    pub message: String,
    pub audit_outcome: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PermissionCheckResult {
    pub granted: bool,
    pub detail: Option<String>,
}
