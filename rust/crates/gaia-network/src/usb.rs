//! USB device detection via PowerShell Get-PnpDevice (Windows).
//! Trust=0: VID/PID validated, read-only enumeration.

use chrono::Utc;
use serde::{Deserialize, Serialize};
use std::process::Command;
use thiserror::Error;

#[derive(Debug, Error)]
pub enum UsbError {
    #[error("PowerShell failed: {0}")]
    PowerShell(String),
    #[error("parse error: {0}")]
    Parse(String),
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct UsbDevice {
    pub name: String,
    pub status: String,
    pub class: String,
    pub instance_id: String,
    pub vid: Option<String>,
    pub pid: Option<String>,
    pub is_camera: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct UsbScanResult {
    pub timestamp: String,
    pub devices: Vec<UsbDevice>,
    pub cameras: Vec<UsbDevice>,
    pub count: usize,
    pub camera_count: usize,
}

fn run_powershell(command: &str) -> Result<String, UsbError> {
    let output = Command::new("powershell")
        .args(&["-NoProfile", "-Command", command])
        .output()
        .map_err(|e| UsbError::PowerShell(e.to_string()))?;
    if !output.status.success() {
        let err = String::from_utf8_lossy(&output.stderr);
        return Err(UsbError::PowerShell(err.to_string()));
    }
    Ok(String::from_utf8_lossy(&output.stdout).to_string())
}

fn extract_vid_pid(instance_id: &str) -> (Option<String>, Option<String>) {
    let vid_re = regex::Regex::new(r"VID_([0-9A-Fa-f]{4})").ok();
    let pid_re = regex::Regex::new(r"PID_([0-9A-Fa-f]{4})").ok();

    let vid = vid_re.and_then(|re| {
        re.captures(instance_id)
            .and_then(|c| c.get(1))
            .map(|m| m.as_str().to_uppercase())
    });

    let pid = pid_re.and_then(|re| {
        re.captures(instance_id)
            .and_then(|c| c.get(1))
            .map(|m| m.as_str().to_uppercase())
    });

    (vid, pid)
}

fn is_camera(dev: &UsbDevice) -> bool {
    let cls = dev.class.to_lowercase();
    let name = dev.name.to_lowercase();
    cls == "camera"
        || cls == "image"
        || cls == "wpd"
        || name.contains("webcam")
        || name.contains("camera")
        || name.contains("usb video")
        || name.contains("uvc")
}

/// Scan all USB devices via PowerShell Get-PnpDevice.
pub fn usb_scan() -> Result<UsbScanResult, UsbError> {
    let command = "Get-PnpDevice -PresentOnly | Where-Object { $_.InstanceId -like 'USB\\*' -or $_.Class -eq 'USB' } | Select-Object FriendlyName,Status,Class,InstanceId | ConvertTo-Json -Depth 2";
    let out = run_powershell(command)?;

    if out.trim().is_empty() {
        return Ok(UsbScanResult {
            timestamp: Utc::now().to_rfc3339(),
            devices: Vec::new(),
            cameras: Vec::new(),
            count: 0,
            camera_count: 0,
        });
    }

    parse_usb_devices(&out)
}

fn parse_usb_devices(out: &str) -> Result<UsbScanResult, UsbError> {
    let data: serde_json::Value =
        serde_json::from_str(out).map_err(|e| UsbError::Parse(e.to_string()))?;

    let items = if data.is_array() {
        data.as_array().unwrap().clone()
    } else if data.is_object() {
        vec![data]
    } else {
        Vec::new()
    };

    let mut devices = Vec::new();
    for item in items {
        let name = item
            .get("FriendlyName")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .trim()
            .to_string();
        let status = item
            .get("Status")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .trim()
            .to_string();
        let class = item
            .get("Class")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .trim()
            .to_string();
        let instance_id = item
            .get("InstanceId")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .trim()
            .to_string();

        let (vid, pid) = extract_vid_pid(&instance_id);

        let dev = UsbDevice {
            name,
            status,
            class,
            instance_id,
            vid,
            pid,
            is_camera: false, // Will be set below
        };

        let mut dev = dev;
        dev.is_camera = is_camera(&dev);
        devices.push(dev);
    }

    let cameras: Vec<UsbDevice> = devices
        .iter()
        .filter(|d| d.is_camera && d.status == "OK")
        .cloned()
        .collect();

    Ok(UsbScanResult {
        timestamp: Utc::now().to_rfc3339(),
        count: devices.len(),
        camera_count: cameras.len(),
        devices,
        cameras,
    })
}

/// Detect changes between two USB scans.
pub fn usb_detect_changes(previous: &UsbScanResult, current: &UsbScanResult) -> UsbChanges {
    let prev_ids: std::collections::HashSet<String> = previous
        .devices
        .iter()
        .map(|d| d.instance_id.clone())
        .collect();
    let cur_ids: std::collections::HashSet<String> = current
        .devices
        .iter()
        .map(|d| d.instance_id.clone())
        .collect();

    let added: Vec<UsbDevice> = current
        .devices
        .iter()
        .filter(|d| !prev_ids.contains(&d.instance_id))
        .cloned()
        .collect();
    let removed: Vec<UsbDevice> = previous
        .devices
        .iter()
        .filter(|d| !cur_ids.contains(&d.instance_id))
        .cloned()
        .collect();

    UsbChanges {
        added,
        removed,
        unchanged: prev_ids.intersection(&cur_ids).count(),
        current: current.clone(),
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct UsbChanges {
    pub added: Vec<UsbDevice>,
    pub removed: Vec<UsbDevice>,
    pub unchanged: usize,
    pub current: UsbScanResult,
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_extract_vid_pid() {
        let instance_id = "USB\\VID_1D6C&PID_0103\\12345";
        let (vid, pid) = extract_vid_pid(instance_id);
        assert_eq!(vid, Some("1D6C".to_string()));
        assert_eq!(pid, Some("0103".to_string()));
    }

    #[test]
    fn test_extract_vid_pid_none() {
        let instance_id = "USB\\NOVID\\12345";
        let (vid, pid) = extract_vid_pid(instance_id);
        assert_eq!(vid, None);
        assert_eq!(pid, None);
    }

    #[test]
    fn test_is_camera() {
        let cam = UsbDevice {
            name: "USB HD Camera".to_string(),
            status: "OK".to_string(),
            class: "Camera".to_string(),
            instance_id: "USB\\VID_1234".to_string(),
            vid: Some("1234".to_string()),
            pid: Some("5678".to_string()),
            is_camera: false,
        };
        assert!(is_camera(&cam));

        let not_cam = UsbDevice {
            name: "USB Flash Drive".to_string(),
            status: "OK".to_string(),
            class: "DiskDrive".to_string(),
            instance_id: "USB\\VID_1234".to_string(),
            vid: Some("1234".to_string()),
            pid: Some("5678".to_string()),
            is_camera: false,
        };
        assert!(!is_camera(&not_cam));
    }

    #[test]
    fn test_parse_usb_devices_empty() {
        let result = parse_usb_devices("[]").unwrap();
        assert_eq!(result.count, 0);
        assert!(result.devices.is_empty());
    }

    #[test]
    fn test_parse_usb_devices_with_data() {
        let json = r#"[{"FriendlyName":"USB HD Camera","Status":"OK","Class":"Camera","InstanceId":"USB\\VID_1D6C&PID_0103\\12345"}]"#;
        let result = parse_usb_devices(json).unwrap();
        assert_eq!(result.count, 1);
        assert_eq!(result.devices[0].name, "USB HD Camera");
        assert_eq!(result.devices[0].vid, Some("1D6C".to_string()));
        assert!(result.devices[0].is_camera);
    }
}
