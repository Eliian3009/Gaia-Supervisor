use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum HealthStatus {
    Normal,
    Degraded,
    Critical,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum SubsystemKind {
    Cpu,
    Memory,
    Disk,
    Os,
    Process,
    Collector,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ProcessInfo {
    pub pid: u32,
    pub name: String,
    pub cpu_usage_percent: f32,
    pub memory_mb: u64,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct CpuTelemetry {
    pub usage_percent: Option<f32>,
    pub core_count: Option<usize>,
    pub brand: Option<String>,
    pub frequency_mhz: Option<u64>,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct MemoryTelemetry {
    pub total_mb: Option<u64>,
    pub used_mb: Option<u64>,
    pub free_mb: Option<u64>,
    pub usage_percent: Option<f32>,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct SwapTelemetry {
    pub total_mb: Option<u64>,
    pub used_mb: Option<u64>,
    pub usage_percent: Option<f32>,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct OsTelemetry {
    pub name: Option<String>,
    pub kernel_version: Option<String>,
    pub os_version: Option<String>,
    pub host_name: Option<String>,
    pub uptime_seconds: Option<u64>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DiskTelemetry {
    pub mount_point: String,
    pub name: String,
    pub file_system: String,
    pub total_mb: u64,
    pub available_mb: u64,
    pub usage_percent: f32,
    pub is_removable: bool,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct ProcessSummaryTelemetry {
    pub total_processes: Option<usize>,
    pub running_processes: Option<usize>,
    pub top_cpu_processes: Vec<ProcessInfo>,
    pub top_memory_processes: Vec<ProcessInfo>,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct SystemSnapshot {
    pub source: String,
    pub collected_at: String,
    pub is_simulated: bool,
    pub cpu: CpuTelemetry,
    pub memory: MemoryTelemetry,
    pub swap: SwapTelemetry,
    pub os: OsTelemetry,
    pub disks: Vec<DiskTelemetry>,
    pub process_summary: ProcessSummaryTelemetry,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct HealthIssue {
    pub subsystem: SubsystemKind,
    pub severity: HealthStatus,
    pub message: String,
    pub metric_value: Option<String>,
    pub threshold: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RemediationGuidance {
    pub subsystem: SubsystemKind,
    pub suggestion: String,
    pub is_safe_read_only: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct HealthDiagnostic {
    pub source: String,
    pub evaluated_at: String,
    pub status: HealthStatus,
    pub issues: Vec<HealthIssue>,
    pub remediation_guidance: Vec<RemediationGuidance>,
    pub snapshot: SystemSnapshot,
}
