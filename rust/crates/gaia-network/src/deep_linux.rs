//! Read-only Linux collector: ip, resolv.conf, systemctl list-units (no root
//! needed for listing), lsblk. Nothing here mutates state.

use super::deep_diagnostic::{
    DeepDiagnosticCollector, DeepDiagnosticReport, DiskDeepInfo, DnsConfig, PermissionPosture,
    RouteEntry, ServicesSummary,
};
use std::process::Command;

pub struct LinuxDeepCollector;

impl LinuxDeepCollector {
    pub fn new() -> Self {
        Self
    }

    fn run(cmd: &mut Command) -> Option<String> {
        cmd.output()
            .ok()
            .map(|o| String::from_utf8_lossy(&o.stdout).to_string())
    }
}

impl Default for LinuxDeepCollector {
    fn default() -> Self {
        Self::new()
    }
}

fn parse_routes_linux(out: &str) -> Vec<RouteEntry> {
    out.lines()
        .filter_map(|l| {
            let cols: Vec<&str> = l.split_whitespace().collect();
            if cols.len() >= 3 && cols[0] != "default" && !cols[0].contains("kernel") {
                Some(RouteEntry {
                    destination: cols[0].to_string(),
                    gateway: None,
                    netmask: Some(cols[0].rsplit('/').next().unwrap_or("").to_string()),
                    interface: cols.get(2).map(|s| s.to_string()),
                    metric: None,
                })
            } else if cols.first() == Some(&"default") {
                let gw = cols
                    .iter()
                    .position(|c| *c == "via")
                    .and_then(|i| cols.get(i + 1));
                let iface = cols
                    .iter()
                    .position(|c| *c == "dev")
                    .and_then(|i| cols.get(i + 1));
                Some(RouteEntry {
                    destination: "default".to_string(),
                    gateway: gw.map(|s| s.to_string()),
                    netmask: None,
                    interface: iface.map(|s| s.to_string()),
                    metric: None,
                })
            } else {
                None
            }
        })
        .collect()
}

impl DeepDiagnosticCollector for LinuxDeepCollector {
    fn collect(&self) -> Result<DeepDiagnosticReport, String> {
        let mut disks_sys = sysinfo::Disks::new();
        disks_sys.refresh(true);

        let routes = Self::run(Command::new("ip").args(["route", "show"]))
            .map(|out| parse_routes_linux(&out))
            .unwrap_or_default();

        let dns = std::fs::read_to_string("/etc/resolv.conf")
            .map(|content| {
                let mut cfg = DnsConfig::default();
                for line in content.lines() {
                    let l = line.trim();
                    if let Some(rest) = l.strip_prefix("nameserver ") {
                        cfg.servers.push(rest.trim().to_string());
                    } else if let Some(rest) = l.strip_prefix("search ") {
                        cfg.suffix = rest.split_whitespace().next().map(|s| s.to_string());
                    }
                }
                cfg
            })
            .unwrap_or_default();

        let running_named = Self::run(Command::new("systemctl").args([
            "list-units",
            "--type=service",
            "--state=running",
            "--no-legend",
            "--plain",
        ]))
        .map(|out| {
            out.lines()
                .filter_map(|l| l.split_whitespace().next())
                .take(20)
                .map(|s| s.to_string())
                .collect()
        })
        .unwrap_or_default();

        let elevated = Command::new("id")
            .arg("-u")
            .output()
            .ok()
            .map(|o| String::from_utf8_lossy(&o.stdout).trim().to_string())
            .map(|uid| uid == "0")
            .unwrap_or(false);

        let mut tools = Vec::new();
        for t in ["ip", "nmcli", "bluetoothctl", "systemctl"] {
            if Command::new("which")
                .arg(t)
                .output()
                .map(|o| o.status.success())
                .unwrap_or(false)
            {
                tools.push(t.to_string());
            }
        }

        let disks = disks_sys
            .list()
            .iter()
            .map(|d| DiskDeepInfo {
                mount_point: d.mount_point().display().to_string(),
                file_system: Some(d.file_system().to_string_lossy().to_string()),
                total_mb: Some(d.total_space() / 1_048_576),
                available_mb: Some(d.available_space() / 1_048_576),
                is_removable: d.is_removable(),
            })
            .collect();

        Ok(DeepDiagnosticReport {
            source: "linux-deep-collector".to_string(),
            collected_at: chrono::Utc::now().to_rfc3339(),
            is_simulated: false,
            interfaces: Vec::new(), // sysinfo networks merged at service level if needed
            routes,
            dns,
            services_summary: ServicesSummary {
                total_known: None,
                running_named,
                stopped_count: None,
            },
            disks,
            permissions: PermissionPosture {
                elevated,
                firewall_state: Self::run(Command::new("sh").args([
                    "-c",
                    "command -v ufw >/dev/null && sudo -n ufw status || true",
                ]))
                .map(|_| "ufw présent".to_string()),
                tools_present: tools,
            },
        })
    }
}
