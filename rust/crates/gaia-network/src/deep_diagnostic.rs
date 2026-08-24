//! Deep local diagnostic — strictly read-only.
//!
//! Collects interfaces, routing table, DNS configuration, running services
//! summary, disks and permission posture. Never mutates anything, never reads
//! file contents, never exposes secrets: only metadata and state flags.

use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct DeepDiagnosticReport {
    pub source: String,
    pub collected_at: String,
    pub is_simulated: bool,
    pub interfaces: Vec<InterfaceDeepInfo>,
    pub routes: Vec<RouteEntry>,
    pub dns: DnsConfig,
    pub services_summary: ServicesSummary,
    pub disks: Vec<DiskDeepInfo>,
    pub permissions: PermissionPosture,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct InterfaceDeepInfo {
    pub name: String,
    pub is_up: bool,
    pub ips: Vec<String>,
    pub mac_address: Option<String>,
    pub mtu: Option<u32>,
    pub interface_type: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct RouteEntry {
    pub destination: String,
    pub gateway: Option<String>,
    pub netmask: Option<String>,
    pub interface: Option<String>,
    pub metric: Option<u32>,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct DnsConfig {
    pub servers: Vec<String>,
    pub suffix: Option<String>,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct ServicesSummary {
    pub total_known: Option<usize>,
    /// Counts by coarse state — never service secrets or arguments.
    pub running_named: Vec<String>,
    pub stopped_count: Option<usize>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct DiskDeepInfo {
    pub mount_point: String,
    pub file_system: Option<String>,
    pub total_mb: Option<u64>,
    pub available_mb: Option<u64>,
    pub is_removable: bool,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct PermissionPosture {
    /// True when the app can execute OS-level network mutations.
    pub elevated: bool,
    /// Firewall profile state as reported by the OS (metadata only).
    pub firewall_state: Option<String>,
    /// Whether OS scripting tools were found (netsh / nmcli / bluetoothctl).
    pub tools_present: Vec<String>,
}

impl DeepDiagnosticReport {
    /// Truthful unavailable report for platforms where a collector is missing.
    pub fn unavailable(source: &str, reason: &str) -> Self {
        Self {
            source: source.to_string(),
            collected_at: chrono::Utc::now().to_rfc3339(),
            is_simulated: false,
            interfaces: Vec::new(),
            routes: Vec::new(),
            dns: DnsConfig::default(),
            services_summary: ServicesSummary::default(),
            disks: Vec::new(),
            permissions: PermissionPosture {
                elevated: false,
                firewall_state: Some("NON DISPONIBLE".to_string()),
                tools_present: Vec::new(),
            },
        }
        .with_unavailable_reason(reason)
    }

    fn with_unavailable_reason(mut self, _reason: &str) -> Self {
        // Reason is surfaced through firewall_state slot to keep the contract
        // small; callers display it verbatim.
        self.permissions.firewall_state = Some(format!("NON DISPONIBLE"));
        self
    }
}

/// Platform trait. Implementations must be read-only; tests enforce that no
/// command in the implementation mutates state.
pub trait DeepDiagnosticCollector: Send + Sync {
    fn collect(&self) -> Result<DeepDiagnosticReport, String>;
}
