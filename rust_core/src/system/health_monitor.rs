//! Module Health Monitor pour Gaia-Opal.
//!
//! Collecte les métriques système :
/// - CPU usage
/// - RAM usage
/// - Disk usage
/// - Network latency

use std::time::SystemTime;

#[derive(Debug, Clone, serde::Serialize, serde::Deserialize)]
pub struct SystemMetrics {
    pub cpu_percent: f32,
    pub ram_percent: f32,
    pub disk_percent: f32,
    pub network_ms: Option<f64>,
    pub timestamp: u64,
}

pub struct HealthMonitor;

impl HealthMonitor {
    pub fn new() -> Self {
        Self
    }

    /// Collecte toutes les métriques
    pub fn collect(&self) -> SystemMetrics {
        SystemMetrics {
            cpu_percent: self.cpu_usage(),
            ram_percent: self.ram_usage(),
            disk_percent: self.disk_usage(),
            network_ms: None,
            timestamp: SystemTime::now()
                .duration_since(SystemTime::UNIX_EPOCH)
                .map(|d| d.as_secs())
                .unwrap_or(0),
        }
    }

    /// Usage CPU via sysinfo (ou 0.0 si indisponible)
    pub fn cpu_usage(&self) -> f32 {
        // Utilise sysinfo si disponible, sinon estimation via /proc/stat (Linux) ou 0.0
        #[cfg(feature = "sysinfo")]
        {
            use sysinfo::System;
            let mut sys = System::new_all();
            sys.refresh_cpu();
            sys.global_cpu_info().cpu_usage()
        }
        #[cfg(not(feature = "sysinfo"))]
        {
            // Fallback : lecture /proc/stat sous Linux
            #[cfg(target_os = "linux")]
            {
                if let Ok(contents) = std::fs::read_to_string("/proc/stat") {
                    if let Some(line) = contents.lines().next() {
                        let parts: Vec<&str> = line.split_whitespace().collect();
                        if parts.len() >= 5 && parts[0] == "cpu" {
                            let user: f32 = parts[1].parse().unwrap_or(0.0);
                            let nice: f32 = parts[2].parse().unwrap_or(0.0);
                            let system: f32 = parts[3].parse().unwrap_or(0.0);
                            let idle: f32 = parts[4].parse().unwrap_or(0.0);
                            let total = user + nice + system + idle;
                            if total > 0.0 {
                                return ((user + nice + system) / total) * 100.0;
                            }
                        }
                    }
                }
            }
            0.0
        }
    }

    /// Usage RAM via sysinfo (ou 0.0 si indisponible)
    pub fn ram_usage(&self) -> f32 {
        #[cfg(feature = "sysinfo")]
        {
            use sysinfo::System;
            let mut sys = System::new_all();
            sys.refresh_memory();
            let total = sys.total_memory() as f32;
            let used = sys.used_memory() as f32;
            if total > 0.0 {
                (used / total) * 100.0
            } else {
                0.0
            }
        }
        #[cfg(not(feature = "sysinfo"))]
        {
            #[cfg(target_os = "linux")]
            {
                if let Ok(contents) = std::fs::read_to_string("/proc/meminfo") {
                    let mut total = 0u64;
                    let mut available = 0u64;
                    for line in contents.lines() {
                        if line.starts_with("MemTotal:") {
                            total = line.split_whitespace().nth(1).and_then(|s| s.parse().ok()).unwrap_or(0);
                        } else if line.starts_with("MemAvailable:") {
                            available = line.split_whitespace().nth(1).and_then(|s| s.parse().ok()).unwrap_or(0);
                        }
                    }
                    if total > 0 {
                        return (((total - available) as f32) / (total as f32)) * 100.0;
                    }
                }
            }
            0.0
        }
    }

    /// Usage disque via sysinfo (ou 0.0 si indisponible)
    pub fn disk_usage(&self) -> f32 {
        #[cfg(feature = "sysinfo")]
        {
            use sysinfo::System;
            let mut sys = System::new_all();
            sys.refresh_disks();
            let disks = sys.disks();
            if let Some(disk) = disks.first() {
                let total = disk.total_space() as f32;
                let available = disk.available_space() as f32;
                if total > 0.0 {
                    return ((total - available) / total) * 100.0;
                }
            }
            0.0
        }
        #[cfg(not(feature = "sysinfo"))]
        {
            #[cfg(target_os = "linux")]
            {
                if let Ok(output) = std::process::Command::new("df").arg("/").output() {
                    if let Ok(text) = String::from_utf8(output.stdout) {
                        if let Some(line) = text.lines().nth(1) {
                            let parts: Vec<&str> = line.split_whitespace().collect();
                            if parts.len() >= 5 {
                                if let Ok(used) = parts[2].parse::<f32>() {
                                    if let Ok(total) = parts[1].parse::<f32>() {
                                        if total > 0.0 {
                                            return (used / total) * 100.0;
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
            0.0
        }
    }
}

impl Default for HealthMonitor {
    fn default() -> Self {
        Self::new()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_health_monitor_new() {
        let monitor = HealthMonitor::new();
        let metrics = monitor.collect();
        assert!(metrics.cpu_percent >= 0.0);
        assert!(metrics.ram_percent >= 0.0);
        assert!(metrics.disk_percent >= 0.0);
    }

    #[test]
    fn test_metrics_serialization() {
        let metrics = SystemMetrics {
            cpu_percent: 45.5,
            ram_percent: 62.3,
            disk_percent: 78.0,
            network_ms: Some(12.5),
            timestamp: 1725000000,
        };
        let json = serde_json::to_string(&metrics).unwrap();
        assert!(json.contains("45.5"));
        assert!(json.contains("62.3"));
    }

    #[test]
    fn test_metrics_default() {
        let monitor: HealthMonitor = Default::default();
        let _ = monitor.collect();
    }
}
