//! FFI layer — C ABI bridge for Python ctypes.
//! All functions return JSON strings that must be freed with `system_free_string`.

use std::ffi::{c_char, CString};
use std::sync::OnceLock;

use crate::collector::SysinfoCollector;
use crate::service::SystemService;
use crate::{diagnostic_json, snapshot_json, telemetry_json};

fn to_raw(s: String) -> *mut c_char {
    CString::new(s.replace('\0', ""))
        .unwrap_or_else(|_| CString::new("{\"ok\":false,\"error\":\"nul\"}").expect("static"))
        .into_raw()
}

fn service() -> &'static SystemService {
    static SVC: OnceLock<SystemService> = OnceLock::new();
    SVC.get_or_init(|| {
        SystemService::new(Box::new(
            SysinfoCollector::new().with_source("rust-sysinfo-ffi"),
        ))
    })
}

/// Free a string previously allocated by this crate.
#[no_mangle]
pub extern "C" fn system_free_string(s: *mut c_char) {
    if !s.is_null() {
        unsafe {
            let _ = CString::from_raw(s);
        }
    }
}

#[no_mangle]
pub extern "C" fn system_telemetry_ffi() -> *mut c_char {
    match service().get_telemetry() {
        Ok(summary) => to_raw(telemetry_json(&summary)),
        Err(e) => to_raw(serde_json::json!({"ok": false, "error": e.to_string()}).to_string()),
    }
}

#[no_mangle]
pub extern "C" fn system_snapshot_ffi() -> *mut c_char {
    match service().get_snapshot() {
        Ok(snap) => to_raw(snapshot_json(&snap)),
        Err(e) => to_raw(serde_json::json!({"ok": false, "error": e.to_string()}).to_string()),
    }
}

#[no_mangle]
pub extern "C" fn system_diagnostic_ffi() -> *mut c_char {
    match service().run_diagnostic() {
        Ok(diag) => to_raw(diagnostic_json(&diag)),
        Err(e) => to_raw(serde_json::json!({"ok": false, "error": e.to_string()}).to_string()),
    }
}
