use std::process::Command;

use super::adapter::{AdapterError, NetworkConnectionAdapter};
use super::types::{
    NetworkConnectionAction, NetworkConnectionCapabilities, NetworkConnectionTarget,
    PermissionCheckResult, PlatformSupportLevel,
};

/// Real Windows adapter.
///
/// - Wi-Fi connect/disconnect: `netsh wlan connect|disconnect` (no elevation).
///   Connect requires an existing WLAN profile matching the target SSID/name.
/// - Ethernet enable/disable: `netsh interface set interface ... enable|disable`
///   (requires administrator privileges; probed honestly at runtime).
/// - Bluetooth: Windows ships no scriptable pairing CLI that is reliable across
///   builds; WinRT device-picker flows cannot be driven headless from a service.
///   We report Bluetooth as NOT SUPPORTED rather than simulate success.
pub struct WindowsNetworkConnectionAdapter {
    has_netsh: bool,
    is_elevated: bool,
    has_wlan_service: bool,
}

impl WindowsNetworkConnectionAdapter {
    pub fn detect() -> Self {
        Self {
            has_netsh: command_exists("netsh"),
            is_elevated: probe_elevation(),
            has_wlan_service: probe_wlan_service(),
        }
    }

    fn wifi_supported(&self) -> bool {
        self.has_netsh && self.has_wlan_service
    }

    fn ethernet_supported(&self) -> bool {
        self.has_netsh && self.is_elevated
    }
}

fn command_exists(cmd: &str) -> bool {
    Command::new("where")
        .arg(cmd)
        .output()
        .map(|o| o.status.success())
        .unwrap_or(false)
}

/// Elevation probe: `net session` succeeds only when elevated.
fn probe_elevation() -> bool {
    Command::new("net")
        .args(["session"])
        .output()
        .map(|o| o.status.success())
        .unwrap_or(false)
}

/// WLAN AutoConfig service probe: listing profiles only works when the
/// service runs and a wireless card is present.
fn probe_wlan_service() -> bool {
    Command::new("netsh")
        .args(["wlan", "show", "profiles"])
        .output()
        .map(|o| o.status.success())
        .unwrap_or(false)
}

impl NetworkConnectionAdapter for WindowsNetworkConnectionAdapter {
    fn platform_name(&self) -> &str {
        "windows-netsh"
    }

    fn get_capabilities(&self) -> NetworkConnectionCapabilities {
        let wifi = self.wifi_supported();
        let eth = self.ethernet_supported();

        let any = wifi || eth;
        let level = if any {
            PlatformSupportLevel::Partial
        } else {
            PlatformSupportLevel::NotSupported
        };

        let mut reasons: Vec<String> = Vec::new();
        if !self.has_netsh {
            reasons.push("netsh introuvable".to_string());
        }
        if self.has_netsh && !self.has_wlan_service {
            reasons
                .push("service WLAN AutoConfig indisponible ou pas de carte sans fil".to_string());
        }
        if !self.is_elevated {
            reasons.push(
                "privilèges administrateur requis pour l'Ethernet (netsh interface)".to_string(),
            );
        }
        reasons.push(
            "Bluetooth non supporté : Windows n'expose pas d'appairage scriptable fiable hors WinRT interactif — aucun succès simulé"
                .to_string(),
        );

        NetworkConnectionCapabilities {
            platform: "windows".to_string(),
            support_level: level,
            wifi_connect: wifi,
            wifi_disconnect: wifi,
            ethernet_connect: eth,
            ethernet_disconnect: eth,
            bluetooth_pair: false,
            bluetooth_unpair: false,
            bluetooth_connect: false,
            bluetooth_disconnect: false,
            unavailable_reason: if any { None } else { Some(reasons.join(" ; ")) },
        }
    }

    fn check_permission(
        &self,
        action: NetworkConnectionAction,
        _target: &NetworkConnectionTarget,
    ) -> PermissionCheckResult {
        match action {
            NetworkConnectionAction::WifiConnect | NetworkConnectionAction::WifiDisconnect => {
                PermissionCheckResult {
                    granted: self.wifi_supported(),
                    detail: if self.wifi_supported() {
                        None
                    } else {
                        Some("WLAN AutoConfig indisponible ou carte sans fil absente".to_string())
                    },
                }
            }
            NetworkConnectionAction::EthernetConnect | NetworkConnectionAction::EthernetDisconnect => {
                PermissionCheckResult {
                    granted: self.ethernet_supported(),
                    detail: if self.ethernet_supported() {
                        None
                    } else if !self.is_elevated {
                        Some("Privilèges administrateur requis (netsh interface set interface)".to_string())
                    } else {
                        Some("netsh indisponible".to_string())
                    },
                }
            }
            NetworkConnectionAction::BluetoothPair
            | NetworkConnectionAction::BluetoothUnpair
            | NetworkConnectionAction::BluetoothConnect
            | NetworkConnectionAction::BluetoothDisconnect => PermissionCheckResult {
                granted: false,
                detail: Some(
                    "Appairage Bluetooth scriptable non supporté sur Windows dans cette version — NON DISPONIBLE"
                        .to_string(),
                ),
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
            NetworkConnectionAction::BluetoothPair
            | NetworkConnectionAction::BluetoothUnpair
            | NetworkConnectionAction::BluetoothConnect
            | NetworkConnectionAction::BluetoothDisconnect => false,
        }
    }

    fn preview_description(
        &self,
        action: NetworkConnectionAction,
        target: &NetworkConnectionTarget,
    ) -> String {
        format!(
            "Exécuter {} sur {} via netsh (Windows)",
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
                "Action non supportée sur Windows dans cette version — échec véridique".to_string(),
            ));
        }

        let perm = self.check_permission(action, target);
        if !perm.granted {
            return Err(AdapterError::PermissionDenied(
                perm.detail
                    .unwrap_or_else(|| "Permission refusée".to_string()),
            ));
        }

        match action {
            NetworkConnectionAction::WifiConnect => {
                // Requires an existing WLAN profile named after the target id/SSID.
                let profile = target.target_id.trim();
                let mut cmd = Command::new("netsh");
                cmd.args(["wlan", "connect", &format!("name={profile}")]);
                if let Some(iface) = target.interface_name.as_deref() {
                    cmd.arg(&format!("interface={iface}"));
                }
                let out = cmd
                    .output()
                    .map_err(|e| AdapterError::Execution(e.to_string()))?;
                if out.status.success() {
                    Ok(())
                } else {
                    Err(AdapterError::Execution(format!(
                        "netsh wlan connect '{profile}' a échoué (profil WLAN absent ?)"
                    )))
                }
            }
            NetworkConnectionAction::WifiDisconnect => {
                let iface = target.interface_name.as_deref().unwrap_or("Wi-Fi");
                let status = Command::new("netsh")
                    .args(["wlan", "disconnect", &format!("interface={iface}")])
                    .status()
                    .map_err(|e| AdapterError::Execution(e.to_string()))?;
                if status.success() {
                    Ok(())
                } else {
                    Err(AdapterError::Execution(format!(
                        "netsh wlan disconnect '{iface}' a échoué"
                    )))
                }
            }
            NetworkConnectionAction::EthernetConnect
            | NetworkConnectionAction::EthernetDisconnect => {
                let iface = target
                    .interface_name
                    .as_deref()
                    .unwrap_or(&target.display_name);
                let state = if action == NetworkConnectionAction::EthernetConnect {
                    "enable"
                } else {
                    "disable"
                };
                let status = Command::new("netsh")
                    .args(["interface", "set", "interface", iface, state])
                    .status()
                    .map_err(|e| AdapterError::Execution(e.to_string()))?;
                if status.success() {
                    Ok(())
                } else {
                    Err(AdapterError::Execution(format!(
                        "netsh interface set interface '{iface}' {state} a échoué"
                    )))
                }
            }
            NetworkConnectionAction::BluetoothPair
            | NetworkConnectionAction::BluetoothUnpair
            | NetworkConnectionAction::BluetoothConnect
            | NetworkConnectionAction::BluetoothDisconnect => Err(AdapterError::Unsupported(
                "Bluetooth non supporté sur Windows dans cette version".to_string(),
            )),
        }
    }
}
