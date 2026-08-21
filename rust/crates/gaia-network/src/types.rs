use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum NetworkHealthStatus {
    Normal,
    Degraded,
    Critical,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum NetworkSubsystemKind {
    Interface,
    Connectivity,
    Dns,
    Wifi,
    Bluetooth,
    Collector,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum InterfaceType {
    Ethernet,
    Wifi,
    Loopback,
    Virtual,
    Bridge,
    Other,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ConnectivityKind {
    Online,
    LocalOnly,
    Offline,
    Unknown,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum AdapterState {
    Available,
    Disabled,
    Unavailable,
    NotSupported,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct NetworkInterfaceSummary {
    pub name: String,
    pub display_name: Option<String>,
    pub mac_address: Option<String>,
    pub ips: Vec<String>,
    pub is_up: bool,
    pub is_loopback: bool,
    pub interface_type: InterfaceType,
    pub received_bytes: u64,
    pub transmitted_bytes: u64,
    pub received_packets: u64,
    pub transmitted_packets: u64,
    pub errors_on_receive: u64,
    pub errors_on_transmit: u64,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct ConnectivityStatus {
    pub status: ConnectivityKind,
    pub default_gateway: Option<String>,
    pub dns_servers: Vec<String>,
    pub hostname: Option<String>,
    pub ipv4_available: bool,
    pub ipv6_available: bool,
}

impl Default for ConnectivityKind {
    fn default() -> Self {
        ConnectivityKind::Unknown
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct WifiAdapterStatus {
    pub is_available: bool,
    pub state: AdapterState,
    pub adapter_name: Option<String>,
    pub ssid: Option<String>,
    pub signal_strength_percent: Option<u8>,
    pub security_type: Option<String>,
    pub is_hardware_enabled: Option<bool>,
    pub unavailable_reason: Option<String>,
}

impl Default for WifiAdapterStatus {
    fn default() -> Self {
        Self {
            is_available: false,
            state: AdapterState::NotSupported,
            adapter_name: None,
            ssid: None,
            signal_strength_percent: None,
            security_type: None,
            is_hardware_enabled: None,
            unavailable_reason: Some("Non supporté sur cet environnement".to_string()),
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BluetoothAdapterStatus {
    pub is_available: bool,
    pub state: AdapterState,
    pub adapter_name: Option<String>,
    pub is_powered: Option<bool>,
    pub paired_devices_count: Option<usize>,
    pub unavailable_reason: Option<String>,
}

impl Default for BluetoothAdapterStatus {
    fn default() -> Self {
        Self {
            is_available: false,
            state: AdapterState::NotSupported,
            adapter_name: None,
            is_powered: None,
            paired_devices_count: None,
            unavailable_reason: Some("Non supporté sur cet environnement".to_string()),
        }
    }
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct NetworkSnapshot {
    pub source: String,
    pub collected_at: String,
    pub is_simulated: bool,
    pub interfaces: Vec<NetworkInterfaceSummary>,
    pub connectivity: ConnectivityStatus,
    pub wifi: WifiAdapterStatus,
    pub bluetooth: BluetoothAdapterStatus,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct NetworkHealthIssue {
    pub subsystem: NetworkSubsystemKind,
    pub severity: NetworkHealthStatus,
    pub message: String,
    pub metric_value: Option<String>,
    pub threshold: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct NetworkRemediationGuidance {
    pub subsystem: NetworkSubsystemKind,
    pub suggestion: String,
    pub is_safe_read_only: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct NetworkHealthDiagnostic {
    pub source: String,
    pub evaluated_at: String,
    pub status: NetworkHealthStatus,
    pub issues: Vec<NetworkHealthIssue>,
    pub remediation_guidance: Vec<NetworkRemediationGuidance>,
    pub snapshot: NetworkSnapshot,
}
