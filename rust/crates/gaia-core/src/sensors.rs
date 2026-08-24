//! Vision / Sense / World — capteurs locaux en lecture seule.
//!
//! Vision : inventaire des périphériques de capture détectés (noms, pas de
//! flux, aucune image capturée sans Trust=0).
//! Sense : périphériques d'entrée et batteries présents.
//! World : état de connectivité sortante factuel (DNS public joignable ou non)
//! sans envoyer aucune donnée.

use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct CaptureDevice {
    pub name: String,
    pub kind: String, // "camera" | "micro"
    pub status: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct SensorsReport {
    pub source: String,
    pub collected_at: String,
    pub capture_devices: Vec<CaptureDevice>,
    pub input_devices_count: Option<u32>,
    pub battery_present: bool,
    pub battery_percent: Option<f32>,
    /// Connectivité monde : true seulement si un DNS public a répondu.
    pub world_reachable: bool,
    pub world_detail: Option<String>,
}

#[cfg(target_os = "windows")]
pub fn collect_sensors() -> SensorsReport {
    use std::process::Command;

    let mut capture_devices = Vec::new();

    // Cameras via PnP (lecture seule) : Get-PnpDevice classe Camera/Image
    if let Ok(out) = Command::new("powershell")
        .args([
            "-NoProfile",
            "-Command",
            "Get-PnpDevice -Class Camera,Image -ErrorAction SilentlyContinue | Select-Object -ExpandProperty FriendlyName",
        ])
        .output()
    {
        if out.status.success() {
            for line in String::from_utf8_lossy(&out.stdout).lines() {
                let l = line.trim();
                if !l.is_empty() {
                    capture_devices.push(CaptureDevice {
                        name: l.to_string(),
                        kind: "camera".to_string(),
                        status: "détectée (aucun flux actif)".to_string(),
                    });
                }
            }
        }
    }

    let input_devices_count = Command::new("powershell")
        .args([
            "-NoProfile",
            "-Command",
            "(Get-PnpDevice -Class Keyboard,Mouse -PresentOnly -ErrorAction SilentlyContinue | Measure-Object).Count",
        ])
        .output()
        .ok()
        .filter(|o| o.status.success())
        .and_then(|o| String::from_utf8_lossy(&o.stdout).trim().parse().ok());

    // Batterie via sysinfo-like probe : WMIC est déprécié mais reste un sondeur.
    let (battery_present, battery_percent) = Command::new("powershell")
        .args([
            "-NoProfile",
            "-Command",
            "$b=Get-WmiObject Win32_Battery -ErrorAction SilentlyContinue; if($b){\"$($b.EstimatedChargeRemaining)\"} else {\"none\"}",
        ])
        .output()
        .ok()
        .map(|o| {
            let s = String::from_utf8_lossy(&o.stdout).trim().to_string();
            if s == "none" || s.is_empty() {
                (false, None)
            } else {
                (true, s.parse::<f32>().ok())
            }
        })
        .unwrap_or((false, None));

    // World : requête DNS vers 1.1.1.1 (aucune donnée utilisateur envoyée).
    let world_reachable = Command::new("nslookup")
        .args(["-timeout=2", "example.com", "1.1.1.1"])
        .output()
        .map(|o| o.status.success())
        .unwrap_or(false);

    SensorsReport {
        source: "windows-sensors".to_string(),
        collected_at: chrono::Utc::now().to_rfc3339(),
        capture_devices,
        input_devices_count,
        battery_present,
        battery_percent,
        world_reachable,
        world_detail: Some(if world_reachable {
            "DNS public 1.1.1.1 a répondu".to_string()
        } else {
            "NON DISPONIBLE : DNS public injoignable".to_string()
        }),
    }
}

#[cfg(not(target_os = "windows"))]
pub fn collect_sensors() -> SensorsReport {
    use std::process::Command;

    let mut capture_devices = Vec::new();
    if let Ok(entries) = std::fs::read_dir("/dev") {
        for e in entries.flatten() {
            let n = e.file_name().to_string_lossy().to_string();
            if n.starts_with("video") {
                capture_devices.push(CaptureDevice {
                    name: format!("/dev/{n}"),
                    kind: "camera".to_string(),
                    status: "détectée (aucun flux actif)".to_string(),
                });
            }
        }
    }

    let world_reachable = Command::new("nslookup")
        .args(["-timeout=2", "example.com", "1.1.1.1"])
        .output()
        .map(|o| o.status.success())
        .unwrap_or(false);

    SensorsReport {
        source: "linux-sensors".to_string(),
        collected_at: chrono::Utc::now().to_rfc3339(),
        capture_devices,
        input_devices_count: None,
        battery_present: false,
        battery_percent: None,
        world_reachable,
        world_detail: Some(if world_reachable {
            "DNS public 1.1.1.1 a répondu".to_string()
        } else {
            "NON DISPONIBLE : DNS public injoignable".to_string()
        }),
    }
}
