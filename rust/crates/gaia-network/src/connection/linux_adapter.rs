use std::process::Command;

use super::adapter::{AdapterError, NetworkConnectionAdapter};
use super::types::{
    NetworkConnectionAction, NetworkConnectionCapabilities, NetworkConnectionTarget,
    PermissionCheckResult, PlatformSupportLevel,
};

pub struct LinuxNetworkConnectionAdapter {
    has_nmcli: bool,
    has_bluetoothctl: bool,
    nmcli_permission_ok: bool,
}

impl LinuxNetworkConnectionAdapter {
    pub fn detect() -> Self {
        let has_nmcli = command_exists("nmcli");
        let has_bluetoothctl = command_exists("bluetoothctl");
        let nmcli_permission_ok = has_nmcli && check_nmcli_permissions();

        Self {
            has_nmcli,
            has_bluetoothctl,
            nmcli_permission_ok,
        }
    }
}

fn command_exists(cmd: &str) -> bool {
    Command::new("which")
        .arg(cmd)
        .output()
        .map(|o| o.status.success())
        .unwrap_or(false)
}

fn check_nmcli_permissions() -> bool {
    Command::new("nmcli")
        .args(["general", "permissions"])
        .output()
        .map(|o| o.status.success())
        .unwrap_or(false)
}

impl NetworkConnectionAdapter for LinuxNetworkConnectionAdapter {
    fn platform_name(&self) -> &str {
        "linux-network-tools"
    }

    fn get_capabilities(&self) -> NetworkConnectionCapabilities {
        let wifi_supported = self.has_nmcli && self.nmcli_permission_ok;
        let eth_supported = self.has_nmcli && self.nmcli_permission_ok;
        let bt_supported = self.has_bluetoothctl;

        let any = wifi_supported || eth_supported || bt_supported;
        let level = if any {
            PlatformSupportLevel::Partial
        } else {
            PlatformSupportLevel::NotSupported
        };

        let reason = if !any {
            Some(format!(
                "Outils indisponibles ou permissions insuffisantes (nmcli={}, bluetoothctl={})",
                self.has_nmcli, self.has_bluetoothctl
            ))
        } else {
            None
        };

        NetworkConnectionCapabilities {
            platform: "linux".to_string(),
            support_level: level,
            wifi_connect: wifi_supported,
            wifi_disconnect: wifi_supported,
            ethernet_connect: eth_supported,
            ethernet_disconnect: eth_supported,
            bluetooth_pair: bt_supported,
            bluetooth_unpair: bt_supported,
            bluetooth_connect: bt_supported,
            bluetooth_disconnect: bt_supported,
            unavailable_reason: reason,
        }
    }

    fn check_permission(
        &self,
        action: NetworkConnectionAction,
        _target: &NetworkConnectionTarget,
    ) -> PermissionCheckResult {
        let caps = self.get_capabilities();
        if !self.is_action_supported(action) {
            return PermissionCheckResult {
                granted: false,
                detail: caps.unavailable_reason.clone(),
            };
        }

        match action {
            NetworkConnectionAction::WifiConnect
            | NetworkConnectionAction::WifiDisconnect
            | NetworkConnectionAction::EthernetConnect
            | NetworkConnectionAction::EthernetDisconnect => PermissionCheckResult {
                granted: self.nmcli_permission_ok,
                detail: if self.nmcli_permission_ok {
                    None
                } else {
                    Some("Permissions NetworkManager insuffisantes (nmcli)".to_string())
                },
            },
            NetworkConnectionAction::BluetoothPair
            | NetworkConnectionAction::BluetoothUnpair
            | NetworkConnectionAction::BluetoothConnect
            | NetworkConnectionAction::BluetoothDisconnect => PermissionCheckResult {
                granted: self.has_bluetoothctl,
                detail: if self.has_bluetoothctl {
                    None
                } else {
                    Some("bluetoothctl indisponible sur ce système".to_string())
                },
            },
        }
    }

    fn is_action_supported(&self, action: NetworkConnectionAction) -> bool {
        let caps = self.get_capabilities();
        match action {
            NetworkConnectionAction::WifiConnect => caps.wifi_connect,
            NetworkConnectionAction::WifiDisconnect => caps.wifi_disconnect,
            NetworkConnectionAction::EthernetConnect => caps.ethernet_connect,
            NetworkConnectionAction::EthernetDisconnect => caps.ethernet_disconnect,
            NetworkConnectionAction::BluetoothPair => caps.bluetooth_pair,
            NetworkConnectionAction::BluetoothUnpair => caps.bluetooth_unpair,
            NetworkConnectionAction::BluetoothConnect => caps.bluetooth_connect,
            NetworkConnectionAction::BluetoothDisconnect => caps.bluetooth_disconnect,
        }
    }

    fn preview_description(
        &self,
        action: NetworkConnectionAction,
        target: &NetworkConnectionTarget,
    ) -> String {
        format!(
            "Exécuter {} sur {} via outils Linux",
            action.as_str(),
            target.display_name
        )
    }

    fn execute(
        &self,
        action: NetworkConnectionAction,
        target: &NetworkConnectionTarget,
    ) -> Result<(), AdapterError> {
        if !self.is_action_supported(action) {
            return Err(AdapterError::Unsupported(
                self.get_capabilities()
                    .unavailable_reason
                    .unwrap_or_else(|| "Action non supportée".to_string()),
            ));
        }

        let perm = self.check_permission(action, target);
        if !perm.granted {
            return Err(AdapterError::PermissionDenied(
                perm.detail.unwrap_or_else(|| "Permission refusée".to_string()),
            ));
        }

        match action {
            NetworkConnectionAction::WifiConnect => {
                let iface = target
                    .interface_name
                    .as_deref()
                    .unwrap_or("wlan0");
                let status = Command::new("nmcli")
                    .args(["device", "connect", iface])
                    .status()
                    .map_err(|e| AdapterError::Execution(e.to_string()))?;
                if status.success() {
                    Ok(())
                } else {
                    Err(AdapterError::Execution(format!(
                        "nmcli device connect {iface} a échoué"
                    )))
                }
            }
            NetworkConnectionAction::WifiDisconnect => {
                let iface = target
                    .interface_name
                    .as_deref()
                    .unwrap_or("wlan0");
                let status = Command::new("nmcli")
                    .args(["device", "disconnect", iface])
                    .status()
                    .map_err(|e| AdapterError::Execution(e.to_string()))?;
                if status.success() {
                    Ok(())
                } else {
                    Err(AdapterError::Execution(format!(
                        "nmcli device disconnect {iface} a échoué"
                    )))
                }
            }
            NetworkConnectionAction::EthernetConnect | NetworkConnectionAction::EthernetDisconnect => {
                let iface = target
                    .interface_name
                    .as_deref()
                    .unwrap_or("eth0");
                let sub = if action == NetworkConnectionAction::EthernetConnect {
                    "connect"
                } else {
                    "disconnect"
                };
                let status = Command::new("nmcli")
                    .args(["device", sub, iface])
                    .status()
                    .map_err(|e| AdapterError::Execution(e.to_string()))?;
                if status.success() {
                    Ok(())
                } else {
                    Err(AdapterError::Execution(format!(
                        "nmcli device {sub} {iface} a échoué"
                    )))
                }
            }
            NetworkConnectionAction::BluetoothPair => {
                let mac = target.mac_address.as_deref().ok_or_else(|| {
                    AdapterError::TargetNotFound("Adresse MAC Bluetooth requise".to_string())
                })?;
                let status = Command::new("bluetoothctl")
                    .args(["pair", mac])
                    .status()
                    .map_err(|e| AdapterError::Execution(e.to_string()))?;
                if status.success() {
                    Ok(())
                } else {
                    Err(AdapterError::Execution(format!("bluetoothctl pair {mac} a échoué")))
                }
            }
            NetworkConnectionAction::BluetoothUnpair => {
                let mac = target.mac_address.as_deref().ok_or_else(|| {
                    AdapterError::TargetNotFound("Adresse MAC Bluetooth requise".to_string())
                })?;
                let status = Command::new("bluetoothctl")
                    .args(["remove", mac])
                    .status()
                    .map_err(|e| AdapterError::Execution(e.to_string()))?;
                if status.success() {
                    Ok(())
                } else {
                    Err(AdapterError::Execution(format!("bluetoothctl remove {mac} a échoué")))
                }
            }
            NetworkConnectionAction::BluetoothConnect => {
                let mac = target.mac_address.as_deref().ok_or_else(|| {
                    AdapterError::TargetNotFound("Adresse MAC Bluetooth requise".to_string())
                })?;
                let status = Command::new("bluetoothctl")
                    .args(["connect", mac])
                    .status()
                    .map_err(|e| AdapterError::Execution(e.to_string()))?;
                if status.success() {
                    Ok(())
                } else {
                    Err(AdapterError::Execution(format!(
                        "bluetoothctl connect {mac} a échoué"
                    )))
                }
            }
            NetworkConnectionAction::BluetoothDisconnect => {
                let mac = target.mac_address.as_deref().ok_or_else(|| {
                    AdapterError::TargetNotFound("Adresse MAC Bluetooth requise".to_string())
                })?;
                let status = Command::new("bluetoothctl")
                    .args(["disconnect", mac])
                    .status()
                    .map_err(|e| AdapterError::Execution(e.to_string()))?;
                if status.success() {
                    Ok(())
                } else {
                    Err(AdapterError::Execution(format!(
                        "bluetoothctl disconnect {mac} a échoué"
                    )))
                }
            }
        }
    }
}
