use crate::types::{
    CpuTelemetry, DiskTelemetry, MemoryTelemetry, OsTelemetry, ProcessInfo,
    ProcessSummaryTelemetry, SwapTelemetry, SystemSnapshot,
};
use chrono::Utc;
use sysinfo::{CpuRefreshKind, Disks, MemoryRefreshKind, ProcessRefreshKind, RefreshKind, System};
use thiserror::Error;

#[derive(Debug, Error)]
pub enum SystemError {
    #[error("Collection failed: {0}")]
    Collection(String),
    #[error("Audit error: {0}")]
    Audit(String),
    #[error("Lock error: {0}")]
    Lock(String),
}

pub trait SystemCollector: Send + Sync {
    fn collect(&mut self) -> Result<SystemSnapshot, SystemError>;
}

#[derive(Clone)]
pub struct MockSystemCollector {
    snapshot: SystemSnapshot,
}

impl MockSystemCollector {
    pub fn new(snapshot: SystemSnapshot) -> Self {
        Self { snapshot }
    }
}

impl SystemCollector for MockSystemCollector {
    fn collect(&mut self) -> Result<SystemSnapshot, SystemError> {
        Ok(self.snapshot.clone())
    }
}

pub struct SysinfoCollector {
    system: System,
    disks: Disks,
    source_name: String,
}

impl Default for SysinfoCollector {
    fn default() -> Self {
        Self::new()
    }
}

impl SysinfoCollector {
    pub fn new() -> Self {
        let refresh_kind = RefreshKind::nothing()
            .with_cpu(CpuRefreshKind::everything())
            .with_memory(MemoryRefreshKind::everything())
            .with_processes(ProcessRefreshKind::everything());
        let mut system = System::new_with_specifics(refresh_kind);
        system.refresh_cpu_all();
        system.refresh_memory();
        system.refresh_processes(sysinfo::ProcessesToUpdate::All, true);

        let disks = Disks::new_with_refreshed_list();

        Self {
            system,
            disks,
            source_name: "sysinfo-local".to_string(),
        }
    }

    pub fn with_source(mut self, source: impl Into<String>) -> Self {
        self.source_name = source.into();
        self
    }
}

impl SystemCollector for SysinfoCollector {
    fn collect(&mut self) -> Result<SystemSnapshot, SystemError> {
        self.system.refresh_cpu_all();
        self.system.refresh_memory();
        self.system
            .refresh_processes(sysinfo::ProcessesToUpdate::All, true);
        self.disks.refresh(true);

        let cpus = self.system.cpus();
        let cpu_usage = if !cpus.is_empty() {
            let sum: f32 = cpus.iter().map(|c| c.cpu_usage()).sum();
            Some(((sum / cpus.len() as f32) * 10.0).round() / 10.0)
        } else {
            let global = self.system.global_cpu_usage();
            if global > 0.0 {
                Some((global * 10.0).round() / 10.0)
            } else {
                None
            }
        };

        let core_count = if !cpus.is_empty() {
            Some(cpus.len())
        } else {
            System::physical_core_count()
        };

        let brand = cpus
            .first()
            .map(|c| c.brand().to_string())
            .filter(|s| !s.is_empty());
        let frequency_mhz = cpus.first().map(|c| c.frequency()).filter(|&f| f > 0);

        let total_mem_bytes = self.system.total_memory();
        let used_mem_bytes = self.system.used_memory();
        let free_mem_bytes = self.system.free_memory();

        let memory = if total_mem_bytes > 0 {
            let total_mb = total_mem_bytes / (1024 * 1024);
            let used_mb = used_mem_bytes / (1024 * 1024);
            let free_mb = free_mem_bytes / (1024 * 1024);
            let usage_percent =
                ((used_mem_bytes as f32 / total_mem_bytes as f32) * 1000.0).round() / 10.0;
            MemoryTelemetry {
                total_mb: Some(total_mb),
                used_mb: Some(used_mb),
                free_mb: Some(free_mb),
                usage_percent: Some(usage_percent),
            }
        } else {
            MemoryTelemetry::default()
        };

        let total_swap_bytes = self.system.total_swap();
        let used_swap_bytes = self.system.used_swap();
        let swap = if total_swap_bytes > 0 {
            let total_mb = total_swap_bytes / (1024 * 1024);
            let used_mb = used_swap_bytes / (1024 * 1024);
            let usage_percent =
                ((used_swap_bytes as f32 / total_swap_bytes as f32) * 1000.0).round() / 10.0;
            SwapTelemetry {
                total_mb: Some(total_mb),
                used_mb: Some(used_mb),
                usage_percent: Some(usage_percent),
            }
        } else {
            SwapTelemetry::default()
        };

        let os = OsTelemetry {
            name: System::name(),
            kernel_version: System::kernel_version(),
            os_version: System::os_version(),
            host_name: System::host_name(),
            uptime_seconds: Some(System::uptime()),
        };

        let mut disk_list = Vec::new();
        for disk in self.disks.list() {
            let total_b = disk.total_space();
            let avail_b = disk.available_space();
            let total_mb = total_b / (1024 * 1024);
            let available_mb = avail_b / (1024 * 1024);
            let usage_pct = if total_b > 0 {
                let used_b = total_b.saturating_sub(avail_b);
                ((used_b as f32 / total_b as f32) * 1000.0).round() / 10.0
            } else {
                0.0
            };

            disk_list.push(DiskTelemetry {
                mount_point: disk.mount_point().to_string_lossy().to_string(),
                name: disk.name().to_string_lossy().to_string(),
                file_system: disk.file_system().to_string_lossy().to_string(),
                total_mb,
                available_mb,
                usage_percent: usage_pct,
                is_removable: disk.is_removable(),
            });
        }

        let processes = self.system.processes();
        let total_processes = Some(processes.len());
        let running_processes = Some(
            processes
                .values()
                .filter(|p| matches!(p.status(), sysinfo::ProcessStatus::Run))
                .count(),
        );

        let mut process_list: Vec<ProcessInfo> = processes
            .iter()
            .map(|(&pid, p)| ProcessInfo {
                pid: pid.as_u32(),
                name: p.name().to_string_lossy().to_string(),
                cpu_usage_percent: ((p.cpu_usage() * 10.0).round() / 10.0),
                memory_mb: p.memory() / (1024 * 1024),
            })
            .collect();

        // Sort for top CPU (descending)
        process_list.sort_by(|a, b| {
            b.cpu_usage_percent
                .partial_cmp(&a.cpu_usage_percent)
                .unwrap_or(std::cmp::Ordering::Equal)
        });
        let top_cpu_processes: Vec<ProcessInfo> = process_list.iter().take(5).cloned().collect();

        // Sort for top memory (descending)
        process_list.sort_by(|a, b| b.memory_mb.cmp(&a.memory_mb));
        let top_memory_processes: Vec<ProcessInfo> = process_list.iter().take(5).cloned().collect();

        Ok(SystemSnapshot {
            source: self.source_name.clone(),
            collected_at: Utc::now().to_rfc3339(),
            is_simulated: false,
            cpu: CpuTelemetry {
                usage_percent: cpu_usage,
                core_count,
                brand,
                frequency_mhz,
            },
            memory,
            swap,
            os,
            disks: disk_list,
            process_summary: ProcessSummaryTelemetry {
                total_processes,
                running_processes,
                top_cpu_processes,
                top_memory_processes,
            },
        })
    }
}
