use crate::types::{
    AdapterState, BluetoothAdapterStatus, ConnectivityKind, ConnectivityStatus, InterfaceType,
    NetworkInterfaceSummary, NetworkSnapshot, WifiAdapterStatus,
};
use chrono::Utc;
use sysinfo::{Networks, System};
use thiserror::Error;

#[derive(Debug, Error)]
pub enum NetworkError {
    #[error("Collection failed: {0}")]
    Collection(String),
    #[error("Audit error: {0}")]
    Audit(String),
    #[error("Lock error: {0}")]
    Lock(String),
}

pub trait NetworkCollector: Send + Sync {
    fn collect(&mut self) -> Result<NetworkSnapshot, NetworkError>;
}

#[derive(Clone)]
pub struct MockNetworkCollector {
    snapshot: NetworkSnapshot,
}

impl MockNetworkCollector {
    pub fn new(snapshot: NetworkSnapshot) -> Self {
        Self { snapshot }
    }
}

impl NetworkCollector for MockNetworkCollector {
    fn collect(&mut self) -> Result<NetworkSnapshot, NetworkError> {
        Ok(self.snapshot.clone())
    }
}

pub struct SysinfoNetworkCollector {
    networks: Networks,
    source_name: String,
}

impl Default for SysinfoNetworkCollector {
    fn default() -> Self {
        Self::new()
    }
}

impl SysinfoNetworkCollector {
    pub fn new() -> Self {
        let mut networks = Networks::new();
        networks.refresh(true);

        Self {
            networks,
            source_name: "sysinfo-network".to_string(),
        }
    }

    pub fn with_source(mut self, source: impl Into<String>) -> Self {
        self.source_name = source.into();
        self
    }
}

impl NetworkCollector for SysinfoNetworkCollector {
    fn collect(&mut self) -> Result<NetworkSnapshot, NetworkError> {
        self.networks.refresh(true);

        let mut interface_summaries = Vec::new();
        let mut has_ipv4 = false;
        let mut has_ipv6 = false;
        let mut has_active_non_loopback = false;
        let mut detected_wifi_name: Option<String> = None;

        for (name, data) in &self.networks {
            let is_loopback = name.starts_with("lo") || name.contains("loopback");
            let is_wifi = name.starts_with("wl")
                || name.starts_with("wlan")
                || name.contains("wifi")
                || name.contains("wi-fi");
            let is_eth = name.starts_with("en") || name.starts_with("eth");
            let is_bridge = name.starts_with("br") || name.starts_with("docker");

            let if_type = if is_loopback {
                InterfaceType::Loopback
            } else if is_wifi {
                detected_wifi_name = Some(name.clone());
                InterfaceType::Wifi
            } else if is_eth {
                InterfaceType::Ethernet
            } else if is_bridge {
                InterfaceType::Bridge
            } else {
                InterfaceType::Other
            };

            let mac_str = data.mac_address().to_string();
            let mac = if !mac_str.is_empty() && mac_str != "00:00:00:00:00:00" {
                Some(mac_str)
            } else {
                None
            };

            let mut ip_strings = Vec::new();
            for ip_net in data.ip_networks() {
                let ip_str = ip_net.addr.to_string();
                if ip_net.addr.is_ipv4() {
                    has_ipv4 = true;
                } else if ip_net.addr.is_ipv6() {
                    has_ipv6 = true;
                }
                ip_strings.push(ip_str);
            }

            // sysinfo packets count or total traffic check
            let rx_bytes = data.total_received();
            let tx_bytes = data.total_transmitted();
            let rx_packets = data.total_packets_received();
            let tx_packets = data.total_packets_transmitted();
            let rx_errors = data.total_errors_on_received();
            let tx_errors = data.total_errors_on_transmitted();

            let is_up = !ip_strings.is_empty() || rx_bytes > 0 || tx_bytes > 0;
            if is_up && !is_loopback {
                has_active_non_loopback = true;
            }

            interface_summaries.push(NetworkInterfaceSummary {
                name: name.clone(),
                display_name: Some(name.clone()),
                mac_address: mac,
                ips: ip_strings,
                is_up,
                is_loopback,
                interface_type: if_type,
                received_bytes: rx_bytes,
                transmitted_bytes: tx_bytes,
                received_packets: rx_packets,
                transmitted_packets: tx_packets,
                errors_on_receive: rx_errors,
                errors_on_transmit: tx_errors,
            });
        }

        let hostname = System::host_name();

        let connectivity_kind = if has_active_non_loopback {
            ConnectivityKind::Online
        } else if has_ipv4 || has_ipv6 {
            ConnectivityKind::LocalOnly
        } else if interface_summaries.is_empty() {
            ConnectivityKind::Unknown
        } else {
            ConnectivityKind::Offline
        };

        let connectivity = ConnectivityStatus {
            status: connectivity_kind,
            default_gateway: None,
            dns_servers: vec![],
            hostname,
            ipv4_available: has_ipv4,
            ipv6_available: has_ipv6,
        };

        // For Wi-Fi: if OS/sysinfo exposes a wifi interface, reflect it truthfully
        let wifi = if let Some(wlan_name) = detected_wifi_name {
            WifiAdapterStatus {
                is_available: true,
                state: AdapterState::Available,
                adapter_name: Some(wlan_name),
                ssid: None,
                signal_strength_percent: None,
                security_type: None,
                is_hardware_enabled: Some(true),
                unavailable_reason: None,
            }
        } else {
            WifiAdapterStatus {
                is_available: false,
                state: AdapterState::Unavailable,
                adapter_name: None,
                ssid: None,
                signal_strength_percent: None,
                security_type: None,
                is_hardware_enabled: None,
                unavailable_reason: Some(
                    "Aucune interface Wi-Fi matérielle détectée par le système".to_string(),
                ),
            }
        };

        // For Bluetooth: Sysinfo does not probe Bluetooth devices directly, so truthfully report Unavailable without fake simulation
        let bluetooth = BluetoothAdapterStatus {
            is_available: false,
            state: AdapterState::Unavailable,
            adapter_name: None,
            is_powered: None,
            paired_devices_count: None,
            unavailable_reason: Some(
                "Contrôleur Bluetooth indisponible ou non exposé via l'adaptateur local"
                    .to_string(),
            ),
        };

        Ok(NetworkSnapshot {
            source: self.source_name.clone(),
            collected_at: Utc::now().to_rfc3339(),
            is_simulated: false,
            interfaces: interface_summaries,
            connectivity,
            wifi,
            bluetooth,
        })
    }
}
