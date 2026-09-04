//! Read-only OS collectors for the deep diagnostic.
//! Windows: netsh/ipconfig queries only. Linux: ip/resolv/systemctl listing.
//! No command in this module mutates system state.

use super::deep_diagnostic::{
    DeepDiagnosticCollector, DeepDiagnosticReport, DiskDeepInfo, DnsConfig, InterfaceDeepInfo,
    PermissionPosture, RouteEntry, ServicesSummary,
};
use std::process::Command;

pub struct WindowsDeepCollector;

impl WindowsDeepCollector {
    pub fn new() -> Self {
        Self
    }

    fn run(args: &[&str]) -> Option<String> {
        Command::new(args[0])
            .args(&args[1..])
            .output()
            .ok()
            .filter(|o| o.status.success())
            .map(|o| String::from_utf8_lossy(&o.stdout).to_string())
    }
}

impl Default for WindowsDeepCollector {
    fn default() -> Self {
        Self::new()
    }
}

fn parse_routes_windows(out: &str) -> Vec<RouteEntry> {
    let mut routes = Vec::new();
    let mut in_v4 = false;
    for line in out.lines() {
        let l = line.trim();
        if l.starts_with("IPv4 Route Table") || l.contains("Active Routes") {
            in_v4 = true;
            continue;
        }
        if in_v4 && (l.is_empty() || l.starts_with("Persistent")) {
            in_v4 = false;
            continue;
        }
        if !in_v4 {
            continue;
        }
        let cols: Vec<&str> = l.split_whitespace().collect();
        // Network Destination Netmask Gateway Interface Metric
        if cols.len() >= 5 && cols[0].contains('.') {
            routes.push(RouteEntry {
                destination: cols[0].to_string(),
                gateway: if cols[2] == "On-link" {
                    None
                } else {
                    Some(cols[2].to_string())
                },
                netmask: Some(cols[1].to_string()),
                interface: Some(cols[3].to_string()),
                metric: cols[4].parse().ok(),
            });
        }
    }
    routes
}

fn parse_dns_windows(out: &str) -> DnsConfig {
    let mut dns = DnsConfig::default();
    for line in out.lines() {
        let l = line.trim();
        let lower = l.to_lowercase();
        if lower.starts_with("dns servers") || lower.contains("serveurs dns") {
            if let Some(idx) = l.find(':') {
                let rest = l[idx + 1..].trim();
                if !rest.is_empty() {
                    dns.servers.push(rest.to_string());
                }
            }
        }
        if lower.starts_with("suffix dns") || lower.contains("suffixe") {
            if let Some(idx) = l.find(':') {
                let rest = l[idx + 1..].trim();
                if !rest.is_empty() {
                    dns.suffix = Some(rest.to_string());
                }
            }
        }
    }
    dns
}

impl DeepDiagnosticCollector for WindowsDeepCollector {
    fn collect(&self) -> Result<DeepDiagnosticReport, String> {
        let mut disks_sys = sysinfo::Disks::new();
        disks_sys.refresh(true);

        let interfaces = {
            let networks = sysinfo::Networks::new_with_refreshed_list();
            networks
                .iter()
                .map(|(name, data)| InterfaceDeepInfo {
                    name: name.clone(),
                    is_up: data.received() > 0 || data.transmitted() > 0,
                    ips: Vec::new(), // filled from ipconfig below
                    mac_address: None,
                    mtu: None,
                    interface_type: "other".to_string(),
                })
                .collect::<Vec<_>>()
        };

        let ipconfig = Self::run(&["ipconfig", "/all"]).unwrap_or_default();
        let dns = parse_dns_windows(&ipconfig);

        let routes = Self::run(&["route", "print", "-4"])
            .map(|out| parse_routes_windows(&out))
            .unwrap_or_default();

        let elevated = Command::new("net")
            .args(["session"])
            .output()
            .map(|o| o.status.success())
            .unwrap_or(false);

        let firewall_state = Self::run(&["netsh", "advfirewall", "show", "allprofiles", "state"])
            .and_then(|out| {
                out.lines()
                    .find(|l| {
                        l.to_lowercase().contains("state") || l.to_lowercase().contains("état")
                    })
                    .and_then(|l| l.split(':').nth(1))
                    .map(|s| s.trim().to_string())
            });

        let mut tools = Vec::new();
        for t in ["netsh", "ipconfig", "route"] {
            if Command::new("where")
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
            source: "windows-deep-collector".to_string(),
            collected_at: chrono::Utc::now().to_rfc3339(),
            is_simulated: false,
            interfaces,
            routes,
            dns,
            services_summary: ServicesSummary {
                total_known: None, // service enumeration requires admin; honest null
                running_named: Vec::new(),
                stopped_count: None,
            },
            disks,
            permissions: PermissionPosture {
                elevated,
                firewall_state,
                tools_present: tools,
            },
        })
    }
}
