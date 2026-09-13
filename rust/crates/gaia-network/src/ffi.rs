//! FFI layer — C ABI bridge for Python ctypes.
//! All functions return JSON strings that must be freed with `free_string`.

use std::ffi::{c_char, CStr, CString};
use std::sync::OnceLock;

use crate::bluetooth::{bt_scan, bt_status, bt_pair, bt_connect, bt_disconnect, bt_sync};
use crate::collector::SysinfoNetworkCollector;
use crate::service::NetworkService;
use crate::usb::usb_scan;
use crate::wifi::{wifi_scan, wifi_status, wifi_connect, wifi_disconnect};
use crate::{network_diagnostic_json, network_snapshot_json, network_telemetry_json};

fn to_raw(s: String) -> *mut c_char {
    CString::new(s.replace('\0', ""))
        .unwrap_or_else(|_| CString::new("{\"ok\":false,\"error\":\"nul\"}").expect("static"))
        .into_raw()
}

fn service() -> &'static NetworkService {
    static SVC: OnceLock<NetworkService> = OnceLock::new();
    SVC.get_or_init(|| {
        NetworkService::new(Box::new(
            SysinfoNetworkCollector::new().with_source("rust-sysinfo-ffi"),
        ))
    })
}

/// Free a string previously allocated by Rust.
#[no_mangle]
pub extern "C" fn free_string(s: *mut c_char) {
    if !s.is_null() {
        unsafe {
            let _ = CString::from_raw(s);
        }
    }
}

/// Scan Wi-Fi networks. Returns JSON string.
#[no_mangle]
pub extern "C" fn wifi_scan_ffi() -> *mut c_char {
    match wifi_scan() {
        Ok(networks) => {
            let json = serde_json::json!({"ok": true, "networks": networks});
            CString::new(json.to_string()).unwrap().into_raw()
        }
        Err(e) => {
            // Return empty networks array instead of error - allows UI to show "scan completed, no networks"
            let json = serde_json::json!({"ok": true, "networks": [], "warning": e.to_string()});
            CString::new(json.to_string()).unwrap().into_raw()
        }
    }
}

/// Get Wi-Fi connection status. Returns JSON string.
#[no_mangle]
pub extern "C" fn wifi_status_ffi() -> *mut c_char {
    match wifi_status() {
        Ok(status) => {
            let json = serde_json::json!({
                "ok": true,
                "connected": status.connected,
                "ssid": status.ssid,
                "signal": status.signal,
                "state": status.state
            });
            CString::new(json.to_string()).unwrap().into_raw()
        }
        Err(e) => {
            let json = serde_json::json!({"ok": false, "error": e.to_string()});
            CString::new(json.to_string()).unwrap().into_raw()
        }
    }
}

/// Connect to a Wi-Fi network. Returns JSON string.
#[no_mangle]
pub extern "C" fn wifi_connect_ffi(ssid: *const c_char, password: *const c_char) -> *mut c_char {
    let ssid = unsafe { CStr::from_ptr(ssid).to_string_lossy().to_string() };
    let password = if password.is_null() {
        None
    } else {
        Some(unsafe { CStr::from_ptr(password).to_string_lossy().to_string() })
    };

    match wifi_connect(&ssid, password.as_deref()) {
        Ok(detail) => {
            let json = serde_json::json!({"ok": true, "detail": detail});
            CString::new(json.to_string()).unwrap().into_raw()
        }
        Err(e) => {
            let json = serde_json::json!({"ok": false, "error": e.to_string()});
            CString::new(json.to_string()).unwrap().into_raw()
        }
    }
}

/// Disconnect from Wi-Fi. Returns JSON string.
#[no_mangle]
pub extern "C" fn wifi_disconnect_ffi() -> *mut c_char {
    match wifi_disconnect() {
        Ok(detail) => {
            let json = serde_json::json!({"ok": true, "detail": detail});
            CString::new(json.to_string()).unwrap().into_raw()
        }
        Err(e) => {
            let json = serde_json::json!({"ok": false, "error": e.to_string()});
            CString::new(json.to_string()).unwrap().into_raw()
        }
    }
}

/// Scan Bluetooth devices. Returns JSON string.
#[no_mangle]
pub extern "C" fn bt_scan_ffi() -> *mut c_char {
    match bt_scan() {
        Ok(devices) => {
            let json = serde_json::json!({"ok": true, "devices": devices});
            CString::new(json.to_string()).unwrap().into_raw()
        }
        Err(e) => {
            let json = serde_json::json!({"ok": false, "error": e.to_string()});
            CString::new(json.to_string()).unwrap().into_raw()
        }
    }
}

/// Get Bluetooth status. Returns JSON string.
#[no_mangle]
pub extern "C" fn bt_status_ffi() -> *mut c_char {
    match bt_status() {
        Ok(status) => {
            let json = serde_json::json!({
                "ok": true,
                "powered": status.powered,
                "connected": status.connected,
                "connected_devices": status.connected_devices,
                "paired_count": status.paired_count
            });
            CString::new(json.to_string()).unwrap().into_raw()
        }
        Err(e) => {
            let json = serde_json::json!({"ok": false, "error": e.to_string()});
            CString::new(json.to_string()).unwrap().into_raw()
        }
    }
}

/// Pair a Bluetooth device. Returns JSON string.
#[no_mangle]
pub extern "C" fn bt_pair_ffi(addr: *const c_char) -> *mut c_char {
    let addr = unsafe { CStr::from_ptr(addr).to_string_lossy().to_string() };
    match bt_pair(&addr, false) {
        Ok(device) => {
            let json = serde_json::json!({"ok": true, "device": device});
            CString::new(json.to_string()).unwrap().into_raw()
        }
        Err(e) => {
            let json = serde_json::json!({"ok": false, "error": e.to_string()});
            CString::new(json.to_string()).unwrap().into_raw()
        }
    }
}

/// Connect to a Bluetooth device. Returns JSON string.
#[no_mangle]
pub extern "C" fn bt_connect_ffi(addr: *const c_char) -> *mut c_char {
    let addr = unsafe { CStr::from_ptr(addr).to_string_lossy().to_string() };
    match bt_connect(&addr, false) {
        Ok(device) => {
            let json = serde_json::json!({"ok": true, "device": device});
            CString::new(json.to_string()).unwrap().into_raw()
        }
        Err(e) => {
            let json = serde_json::json!({"ok": false, "error": e.to_string()});
            CString::new(json.to_string()).unwrap().into_raw()
        }
    }
}

/// Disconnect a Bluetooth device. Returns JSON string.
/// If addr is null, disconnect all.
#[no_mangle]
pub extern "C" fn bt_disconnect_ffi(addr: *const c_char) -> *mut c_char {
    let addr = if addr.is_null() {
        None
    } else {
        Some(unsafe { CStr::from_ptr(addr).to_string_lossy().to_string() })
    };

    match bt_disconnect(addr.as_deref(), false) {
        Ok(devices) => {
            let json = serde_json::json!({"ok": true, "devices": devices});
            CString::new(json.to_string()).unwrap().into_raw()
        }
        Err(e) => {
            let json = serde_json::json!({"ok": false, "error": e.to_string()});
            CString::new(json.to_string()).unwrap().into_raw()
        }
    }
}

/// Sync a Bluetooth device. Returns JSON string.
#[no_mangle]
pub extern "C" fn bt_sync_ffi(addr: *const c_char) -> *mut c_char {
    let addr = unsafe { CStr::from_ptr(addr).to_string_lossy().to_string() };
    match bt_sync(&addr, false) {
        Ok(device) => {
            let json = serde_json::json!({"ok": true, "device": device});
            CString::new(json.to_string()).unwrap().into_raw()
        }
        Err(e) => {
            let json = serde_json::json!({"ok": false, "error": e.to_string()});
            CString::new(json.to_string()).unwrap().into_raw()
        }
    }
}

/// Scan USB devices. Returns JSON string.
#[no_mangle]
pub extern "C" fn usb_scan_ffi() -> *mut c_char {
    match usb_scan() {
        Ok(result) => {
            let json = serde_json::json!({"ok": true, "result": result});
            CString::new(json.to_string()).unwrap().into_raw()
        }
        Err(e) => {
            let json = serde_json::json!({"ok": false, "error": e.to_string()});
            CString::new(json.to_string()).unwrap().into_raw()
        }
    }
}

/// Télémétrie réseau (interfaces, connectivité, Wi-Fi / BT). Lecture seule.
#[no_mangle]
pub extern "C" fn network_telemetry_ffi() -> *mut c_char {
    match service().get_telemetry() {
        Ok(summary) => to_raw(network_telemetry_json(&summary)),
        Err(e) => to_raw(serde_json::json!({"ok": false, "error": e.to_string()}).to_string()),
    }
}

/// Snapshot réseau complet. Lecture seule.
#[no_mangle]
pub extern "C" fn network_snapshot_ffi() -> *mut c_char {
    match service().get_snapshot() {
        Ok(snap) => to_raw(network_snapshot_json(&snap)),
        Err(e) => to_raw(serde_json::json!({"ok": false, "error": e.to_string()}).to_string()),
    }
}

/// Diagnostic santé réseau (issues + remédiations lecture seule).
#[no_mangle]
pub extern "C" fn network_diagnostic_ffi() -> *mut c_char {
    match service().run_diagnostic() {
        Ok(diag) => to_raw(network_diagnostic_json(&diag)),
        Err(e) => to_raw(serde_json::json!({"ok": false, "error": e.to_string()}).to_string()),
    }
}
