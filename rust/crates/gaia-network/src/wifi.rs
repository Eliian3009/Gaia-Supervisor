//! Wi-Fi scan multi-plateforme.
//! - Windows : netsh + PowerShell (nécessite localisation/élévation)
//! - Linux   : nmcli (NetworkManager) - sans élévation
//! 
//! Le code est compilé conditionnellement selon la cible.

use crate::types::WifiAdapterStatus;
use serde::{Deserialize, Serialize};
use std::process::Command;
use thiserror::Error;

#[derive(Debug, Error)]
pub enum WifiError {
    #[error("scan failed: {0}")]
    Scan(String),
    #[error("invalid SSID")]
    InvalidSsid,
    #[error("invalid MAC")]
    InvalidMac,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct WifiNetwork {
    pub ssid: String,
    pub signal: u8,
    pub auth: String,
    pub security: String,
    pub bssid: String,
    pub channel: u32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct WifiStatus {
    pub connected: bool,
    pub ssid: Option<String>,
    pub signal: Option<u8>,
    pub state: Option<String>,
}

fn _mac_re() -> regex::Regex {
    regex::Regex::new(r"^([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}$").unwrap()
}

fn normalize_mac(mac: &str) -> String {
    mac.trim().replace('-', ":").to_lowercase()
}

fn is_valid_mac(mac: &str) -> bool {
    _mac_re().is_match(mac)
}

fn is_valid_ssid(ssid: &str) -> bool {
    let ssid = ssid.trim();
    !ssid.is_empty() && ssid.len() <= 32
}

fn parse_signal(raw: &str) -> u8 {
    let digits: String = raw.chars().filter(|c| c.is_ascii_digit()).collect();
    digits.parse::<u8>().unwrap_or(0).clamp(0, 100)
}

// ============================================================================
// LINUX (Omarchy, Ubuntu, Fedora, etc.)
// ============================================================================

#[cfg(target_os = "linux")]
pub fn wifi_scan() -> Result<Vec<WifiNetwork>, WifiError> {
    // Essayer nmcli d'abord (NetworkManager)
    match wifi_scan_nmcli() {
        Ok(networks) if !networks.is_empty() => Ok(networks),
        _ => wifi_scan_iwlist(),
    }
}

#[cfg(target_os = "linux")]
fn wifi_scan_nmcli() -> Result<Vec<WifiNetwork>, WifiError> {
    // nmcli -t : format tabulaire (séparateur ':')
    // Champs : SSID, SIGNAL, SECURITY, BSSID, CHAN
    let output = Command::new("nmcli")
        .args(&["-t", "-f", "SSID,SIGNAL,SECURITY,BSSID,CHAN", "dev", "wifi", "list"])
        .output()
        .map_err(|e| WifiError::Scan(format!("nmcli not found: {}", e)))?;

    if !output.status.success() {
        let err = String::from_utf8_lossy(&output.stderr);
        return Err(WifiError::Scan(err.to_string()));
    }

    let out = String::from_utf8_lossy(&output.stdout);
    let mut networks = Vec::new();

    for line in out.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }

        // nmcli -t utilise ':' comme séparateur
        // SSID peut contenir ':' (encodé en \:, mais rare)
        let parts: Vec<&str> = line.splitn(5, ':').collect();
        if parts.len() >= 2 {
            let ssid = parts[0].trim().to_string();
            let signal = parts[1].trim().parse::<u8>().unwrap_or(0);
            let auth = if parts.len() >= 3 {
                parts[2].trim().to_string()
            } else {
                "Unknown".to_string()
            };
            let bssid = if parts.len() >= 4 && is_valid_mac(parts[3]) {
                normalize_mac(parts[3])
            } else {
                "00:00:00:00:00:00".to_string()
            };
            let channel = if parts.len() >= 5 {
                parts[4].trim().parse::<u32>().unwrap_or(0)
            } else {
                0
            };

            if is_valid_ssid(&ssid) {
                networks.push(WifiNetwork {
                    ssid,
                    signal,
                    auth: auth.clone(),
                    security: auth,
                    bssid,
                    channel,
                });
            }
        }
    }

    Ok(networks)
}

#[cfg(target_os = "linux")]
fn wifi_scan_iwlist() -> Result<Vec<WifiNetwork>, WifiError> {
    // Trouver l'interface Wi-Fi
    let iface = find_wifi_interface_linux().unwrap_or_else(|| "wlan0".to_string());

    let output = Command::new("iwlist")
        .args(&[iface.as_str(), "scan"])
        .output()
        .map_err(|e| WifiError::Scan(format!("iwlist not found: {}", e)))?;

    if !output.status.success() {
        let err = String::from_utf8_lossy(&output.stderr);
        return Err(WifiError::Scan(err.to_string()));
    }

    let out = String::from_utf8_lossy(&output.stdout);
    let mut networks = Vec::new();
    let mut cur_ssid = String::new();
    let mut cur_signal = 0u8;
    let mut cur_auth = String::new();
    let mut cur_bssid = "00:00:00:00:00:00".to_string();
    let mut cur_channel = 0u32;

    for line in out.lines() {
        let line = line.trim();

        if line.starts_with("Cell ") {
            // Nouvelle cellule = nouveau réseau
            if !cur_ssid.is_empty() {
                networks.push(WifiNetwork {
                    ssid: cur_ssid.clone(),
                    signal: cur_signal,
                    auth: cur_auth.clone(),
                    security: cur_auth.clone(),
                    bssid: cur_bssid.clone(),
                    channel: cur_channel,
                });
            }
            cur_ssid.clear();
            cur_signal = 0;
            cur_auth.clear();
            cur_bssid = "00:00:00:00:00:00".to_string();
            cur_channel = 0;

            // Extraire BSSID si présent
            if let Some(pos) = line.find("Address: ") {
                let mac = &line[pos + 9..];
                if is_valid_mac(mac) {
                    cur_bssid = normalize_mac(mac);
                }
            }
        }

        if let Some(pos) = line.find("ESSID:") {
            let ssid = line[pos + 6..].trim_matches('"');
            if !ssid.is_empty() && ssid.len() <= 32 {
                cur_ssid = ssid.to_string();
            }
        }

        if let Some(pos) = line.find("Signal level=") {
            let rest = &line[pos + 13..];
            let digits: String = rest.chars().take_while(|c| c.is_ascii_digit()).collect();
            cur_signal = digits.parse::<u8>().unwrap_or(0).clamp(0, 100);
        }

        if let Some(pos) = line.find("Channel:") {
            let rest = &line[pos + 8..];
            let digits: String = rest.chars().take_while(|c| c.is_ascii_digit()).collect();
            cur_channel = digits.parse::<u32>().unwrap_or(0);
        }

        if line.contains("WPA") || line.contains("WEP") {
            if !cur_auth.is_empty() {
                cur_auth.push_str(", ");
            }
            if line.contains("WPA3") {
                cur_auth.push_str("WPA3");
            } else if line.contains("WPA2") {
                cur_auth.push_str("WPA2");
            } else if line.contains("WPA") {
                cur_auth.push_str("WPA");
            }
            if line.contains("WEP") {
                cur_auth.push_str("WEP");
            }
        }
    }

    // Dernier réseau
    if !cur_ssid.is_empty() {
        networks.push(WifiNetwork {
            ssid: cur_ssid,
            signal: cur_signal,
            auth: cur_auth.clone(),
            security: cur_auth,
            bssid: cur_bssid,
            channel: cur_channel,
        });
    }

    Ok(networks)
}

#[cfg(target_os = "linux")]
fn find_wifi_interface_linux() -> Option<String> {
    // Lister les interfaces réseau
    if let Ok(output) = Command::new("ip").args(&["link", "show"]).output() {
        if output.status.success() {
            let out = String::from_utf8_lossy(&output.stdout);
            for line in out.lines() {
                // Chercher wlan, wlp, wlo (interfaces Wi-Fi courantes)
                if line.contains("wlan") || line.contains("wlp") || line.contains("wlo") {
                    if let Some(colon) = line.find(':') {
                        let iface = line[..colon].trim().to_string();
                        if !iface.is_empty() {
                            return Some(iface);
                        }
                    }
                }
            }
        }
    }

    // Fallback : lister /sys/class/net
    if let Ok(entries) = std::fs::read_dir("/sys/class/net") {
        for entry in entries.flatten() {
            if let Some(name) = entry.file_name().to_str() {
                if name.starts_with("wl") {
                    return Some(name.to_string());
                }
            }
        }
    }

    None
}

#[cfg(target_os = "linux")]
pub fn wifi_status() -> Result<WifiStatus, WifiError> {
    // Utiliser nmcli pour le statut
    let output = Command::new("nmcli")
        .args(&["-t", "-f", "GENERAL.CONNECTION,GENERAL.DEVICE dev show"])
        .output()
        .map_err(|e| WifiError::Scan(e.to_string()))?;

    let mut status = WifiStatus {
        connected: false,
        ssid: None,
        signal: None,
        state: Some("unknown".to_string()),
    };

    if output.status.success() {
        let out = String::from_utf8_lossy(&output.stdout);
        for line in out.lines() {
            if line.starts_with("GENERAL.CONNECTION:") {
                let ssid = line[17..].trim();
                if !ssid.is_empty() && ssid != "--" {
                    status.ssid = Some(ssid.to_string());
                    status.connected = true;
                    status.state = Some("connected".to_string());
                }
            }
            if line.starts_with("GENERAL.DEVICE:") {
                let iface = &line[15..];
                // Obtenir le signal si possible
                if let Ok(sig_output) = Command::new("nmcli")
                    .args(&["-t", "-f", "ACTIVE,SIGNAL dev wifi"])
                    .output()
                {
                    if sig_output.status.success() {
                        let sig_out = String::from_utf8_lossy(&sig_output.stdout);
                        for sig_line in sig_out.lines() {
                            if sig_line.starts_with("yes|") {
                                let signal = sig_line[4..].trim().parse::<u8>().unwrap_or(0);
                                status.signal = Some(signal);
                            }
                        }
                    }
                }
            }
        }
    }

    Ok(status)
}

#[cfg(target_os = "linux")]
pub fn wifi_connect(ssid: &str, password: Option<&str>) -> Result<String, WifiError> {
    if !is_valid_ssid(ssid) {
        return Err(WifiError::InvalidSsid);
    }

    let mut cmd = Command::new("nmcli");
    cmd.args(&["dev", "wifi", "connect", ssid]);

    if let Some(pwd) = password {
        cmd.args(&["password", pwd]);
    }

    let output = cmd
        .output()
        .map_err(|e| WifiError::Scan(e.to_string()))?;

    if !output.status.success() {
        let err = String::from_utf8_lossy(&output.stderr);
        return Err(WifiError::Scan(err.to_string()));
    }

    Ok(String::from_utf8_lossy(&output.stdout).trim().to_string())
}

#[cfg(target_os = "linux")]
pub fn wifi_disconnect() -> Result<String, WifiError> {
    let output = Command::new("nmcli")
        .args(&["dev", "wifi", "disconnect"])
        .output()
        .map_err(|e| WifiError::Scan(e.to_string()))?;

    if !output.status.success() {
        let err = String::from_utf8_lossy(&output.stderr);
        return Err(WifiError::Scan(err.to_string()));
    }

    Ok(String::from_utf8_lossy(&output.stdout).trim().to_string())
}

// ============================================================================
// WINDOWS (PC Puissance)
// ============================================================================

#[cfg(target_os = "windows")]
pub fn wifi_scan() -> Result<Vec<WifiNetwork>, WifiError> {
    wifi_scan_netsh()
}

#[cfg(target_os = "windows")]
fn wifi_scan_netsh() -> Result<Vec<WifiNetwork>, WifiError> {
    let output = Command::new("netsh")
        .args(&["wlan", "show", "networks", "mode=bssid"])
        .output()
        .map_err(|e| WifiError::Scan(e.to_string()))?;

    if !output.status.success() {
        let err = String::from_utf8_lossy(&output.stderr);
        return Err(WifiError::Scan(err.to_string()));
    }

    Ok(parse_networks_windows(&String::from_utf8_lossy(&output.stdout)))
}

#[cfg(target_os = "windows")]
fn parse_networks_windows(out: &str) -> Vec<WifiNetwork> {
    let mut networks: Vec<WifiNetwork> = Vec::new();
    let mut cur: Option<WifiNetwork> = None;

    for raw in out.replace("\r\n", "\n").lines() {
        let line = raw.trim();
        if line.is_empty() {
            continue;
        }

        // SSID line
        if line.to_uppercase().starts_with("SSID")
            && !line.to_uppercase().contains("BSSID")
            && line.contains(':')
        {
            if let Some(n) = cur.take() {
                if !n.ssid.is_empty() {
                    networks.push(n);
                }
            }
            let ssid = line.splitn(2, ':').nth(1).unwrap_or("").trim().to_string();
            cur = Some(WifiNetwork {
                ssid,
                signal: 0,
                auth: "N/D".to_string(),
                security: "N/D".to_string(),
                bssid: "-".to_string(),
                channel: 0,
            });
            continue;
        }

        let lower = line.to_lowercase();

        if lower.starts_with("authentication") || lower.starts_with("authentification") {
            if let Some(ref mut n) = cur {
                let val = line.splitn(2, ':').nth(1).unwrap_or("").trim().to_string();
                n.auth = val.clone();
                n.security = val;
            }
            continue;
        }

        if line.to_uppercase().starts_with("BSSID") && line.contains(':') {
            if let Some(ref mut n) = cur {
                let val = line.splitn(2, ':').nth(1).unwrap_or("").trim().to_string();
                if is_valid_mac(&val) {
                    n.bssid = normalize_mac(&val);
                }
            }
            continue;
        }

        if line.to_uppercase().starts_with("SIGNAL") && line.contains(':') {
            if let Some(ref mut n) = cur {
                n.signal = parse_signal(line.splitn(2, ':').nth(1).unwrap_or(""));
            }
            continue;
        }

        if line.to_uppercase().starts_with("CHANNEL") || line.to_uppercase().starts_with("CANAL") {
            if let Some(ref mut n) = cur {
                let val = line.splitn(2, ':').nth(1).unwrap_or("").trim();
                let digits: String = val.chars().filter(|c| c.is_ascii_digit()).collect();
                n.channel = digits.parse().unwrap_or(0);
            }
            continue;
        }
    }

    if let Some(n) = cur {
        if !n.ssid.is_empty() {
            networks.push(n);
        }
    }

    let mut seen = std::collections::HashSet::new();
    networks.retain(|n| seen.insert((n.ssid.clone(), n.bssid.clone())));
    networks.sort_by(|a, b| b.signal.cmp(&a.signal).then_with(|| a.ssid.cmp(&b.ssid)));
    networks
}

#[cfg(target_os = "windows")]
pub fn wifi_status() -> Result<WifiStatus, WifiError> {
    let output = Command::new("netsh")
        .args(&["wlan", "show", "interfaces"])
        .output()
        .map_err(|e| WifiError::Scan(e.to_string()))?;

    if !output.status.success() {
        let err = String::from_utf8_lossy(&output.stderr);
        return Err(WifiError::Scan(err.to_string()));
    }

    let mut status = WifiStatus {
        connected: false,
        ssid: None,
        signal: None,
        state: None,
    };

    let out = String::from_utf8_lossy(&output.stdout);
    for line in out.lines() {
        let s = line.trim();
        let lower = s.to_lowercase();
        if lower.starts_with("état") || lower.starts_with("etat") || lower.starts_with("state") {
            if s.contains(':') {
                let val = s.splitn(2, ':').nth(1).unwrap_or("").trim().to_string();
                status.state = Some(val.clone());
                status.connected = val.to_lowercase().contains("connecté")
                    || val.to_lowercase().contains("connected");
            }
        } else if s.to_uppercase().starts_with("SSID")
            && !s.to_uppercase().contains("BSSID")
            && s.contains(':')
        {
            let val = s.splitn(2, ':').nth(1).unwrap_or("").trim();
            if !val.is_empty() {
                status.ssid = Some(val.to_string());
            }
        } else if s.to_uppercase().contains("SIGNAL") && s.contains(':') {
            status.signal = Some(parse_signal(s.splitn(2, ':').nth(1).unwrap_or("")));
        }
    }

    Ok(status)
}

#[cfg(target_os = "windows")]
pub fn wifi_connect(ssid: &str, password: Option<&str>) -> Result<String, WifiError> {
    if !is_valid_ssid(ssid) {
        return Err(WifiError::InvalidSsid);
    }

    if let Some(pwd) = password {
        let auth = "WPA2PSK";
        let encryption = "AES";
        let safe_ssid = xml_escape(ssid);
        let safe_password = xml_escape(pwd);
        let profile = format!(
            r#"<?xml version="1.0"?>
<WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1">
  <name>{safe_ssid}</name>
  <SSIDConfig><SSID><name>{safe_ssid}</name></SSID></SSIDConfig>
  <connectionType>ESS</connectionType>
  <connectionMode>manual</connectionMode>
  <MSM><security>
    <authEncryption>
      <authentication>{auth}</authentication>
      <encryption>{encryption}</encryption>
      <useOneX>false</useOneX>
    </authEncryption>
    <sharedKey>
      <keyType>passPhrase</keyType>
      <protected>false</protected>
      <keyMaterial>{safe_password}</keyMaterial>
    </sharedKey>
  </security></MSM>
</WLANProfile>"#
        );

        let tmp_dir = std::env::temp_dir();
        let tmp_path = tmp_dir.join(format!("gaia_wifi_{}.xml", std::process::id()));
        std::fs::write(&tmp_path, &profile).map_err(|e| WifiError::Scan(e.to_string()))?;

        let out = Command::new("netsh")
            .args(&[
                "wlan",
                "add",
                "profile",
                &format!("filename={}", tmp_path.display()),
                "user=current",
            ])
            .output()
            .map_err(|e| WifiError::Scan(e.to_string()))?;

        let _ = std::fs::remove_file(&tmp_path);

        if !out.status.success() {
            let err = String::from_utf8_lossy(&out.stderr);
            return Err(WifiError::Scan(err.to_string()));
        }
    }

    let out = Command::new("netsh")
        .args(&[
            "wlan",
            "connect",
            &format!("name={}", ssid),
            &format!("ssid={}", ssid),
        ])
        .output()
        .map_err(|e| WifiError::Scan(e.to_string()))?;

    if !out.status.success() {
        let err = String::from_utf8_lossy(&out.stderr);
        return Err(WifiError::Scan(err.to_string()));
    }

    Ok(String::from_utf8_lossy(&out.stdout).trim().to_string())
}

#[cfg(target_os = "windows")]
pub fn wifi_disconnect() -> Result<String, WifiError> {
    let output = Command::new("netsh")
        .args(&["wlan", "disconnect"])
        .output()
        .map_err(|e| WifiError::Scan(e.to_string()))?;

    if !output.status.success() {
        let err = String::from_utf8_lossy(&output.stderr);
        return Err(WifiError::Scan(err.to_string()));
    }

    Ok(String::from_utf8_lossy(&output.stdout).trim().to_string())
}

// ============================================================================
// FALLBACK (plateforme non supportée)
// ============================================================================

#[cfg(not(any(target_os = "linux", target_os = "windows")))]
pub fn wifi_scan() -> Result<Vec<WifiNetwork>, WifiError> {
    Err(WifiError::Scan("Unsupported platform".to_string()))
}

#[cfg(not(any(target_os = "linux", target_os = "windows")))]
pub fn wifi_status() -> Result<WifiStatus, WifiError> {
    Err(WifiError::Scan("Unsupported platform".to_string()))
}

#[cfg(not(any(target_os = "linux", target_os = "windows")))]
pub fn wifi_connect(_ssid: &str, _password: Option<&str>) -> Result<String, WifiError> {
    Err(WifiError::Scan("Unsupported platform".to_string()))
}

#[cfg(not(any(target_os = "linux", target_os = "windows")))]
pub fn wifi_disconnect() -> Result<String, WifiError> {
    Err(WifiError::Scan("Unsupported platform".to_string()))
}

// ============================================================================
// COMMUN
// ============================================================================

fn xml_escape(s: &str) -> String {
    s.replace('&', "&amp;")
        .replace('<', "&lt;")
        .replace('>', "&gt;")
        .replace('"', "&quot;")
        .replace('\'', "&apos;")
}

/// Get Wi-Fi adapter status (multi-plateforme).
pub fn wifi_adapter_status() -> WifiAdapterStatus {
    match wifi_status() {
        Ok(status) => WifiAdapterStatus {
            is_available: true,
            state: crate::types::AdapterState::Available,
            adapter_name: status.ssid.clone(),
            ssid: status.ssid,
            signal_strength_percent: status.signal,
            security_type: None,
            is_hardware_enabled: Some(true),
            unavailable_reason: None,
        },
        Err(_) => WifiAdapterStatus {
            is_available: false,
            state: crate::types::AdapterState::Unavailable,
            adapter_name: None,
            ssid: None,
            signal_strength_percent: None,
            security_type: None,
            is_hardware_enabled: None,
            unavailable_reason: Some("Adaptateur Wi-Fi non disponible".to_string()),
        },
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[cfg(windows)]
    #[test]
    fn test_parse_networks_windows_empty() {
        let result = parse_networks_windows("");
        assert!(result.is_empty());
    }

    #[cfg(windows)]
    #[test]
    fn test_parse_networks_windows_with_data() {
        let sample = r#"
SSID 1 : TestNetwork
    Authentication : WPA2-Personal
    BSSID 1 : aa:bb:cc:dd:ee:ff
        Signal : 85%
        Channel : 6
"#;
        let result = parse_networks_windows(sample);
        assert_eq!(result.len(), 1);
        assert_eq!(result[0].ssid, "TestNetwork");
        assert_eq!(result[0].signal, 85);
        assert_eq!(result[0].bssid, "aa:bb:cc:dd:ee:ff");
    }

    #[test]
    fn test_is_valid_ssid() {
        assert!(is_valid_ssid("MyWiFi"));
        assert!(is_valid_ssid("Freebox-123"));
        assert!(!is_valid_ssid(""));
        assert!(!is_valid_ssid("   "));
    }

    #[test]
    fn test_is_valid_mac() {
        assert!(is_valid_mac("AA:BB:CC:DD:EE:FF"));
        assert!(is_valid_mac("aa-bb-cc-dd-ee-ff"));
        assert!(!is_valid_mac("not-a-mac"));
        assert!(!is_valid_mac("AA:BB:CC:DD:EE"));
    }

    #[test]
    fn test_normalize_mac() {
        assert_eq!(normalize_mac("AA-BB-CC-DD-EE-FF"), "aa:bb:cc:dd:ee:ff");
        assert_eq!(normalize_mac("aa:bb:cc:dd:ee:ff"), "aa:bb:cc:dd:ee:ff");
    }

    #[test]
    fn test_parse_signal() {
        assert_eq!(parse_signal("85%"), 85);
        assert_eq!(parse_signal("Signal: 75%"), 75);
        assert_eq!(parse_signal("no digits"), 0);
    }
}
