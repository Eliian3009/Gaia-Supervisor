//! FFI layer — C ABI bridge for Python ctypes.
//! All functions return JSON strings that must be freed with `knowledge_free_string`.

use std::ffi::{c_char, CStr, CString};

use crate::search_path;

fn to_raw(s: String) -> *mut c_char {
    CString::new(s.replace('\0', ""))
        .unwrap_or_else(|_| CString::new("{\"ok\":false,\"error\":\"nul\"}").expect("static"))
        .into_raw()
}

fn ptr_to_str(p: *const c_char) -> Option<String> {
    if p.is_null() {
        return None;
    }
    Some(unsafe { CStr::from_ptr(p) }.to_string_lossy().into_owned())
}

/// Free a string previously allocated by this crate.
#[no_mangle]
pub extern "C" fn knowledge_free_string(s: *mut c_char) {
    if !s.is_null() {
        unsafe {
            let _ = CString::from_raw(s);
        }
    }
}

/// Index a folder then search. Returns `{ok, hits, summary, workspace}`.
#[no_mangle]
pub extern "C" fn knowledge_search_path_ffi(
    root: *const c_char,
    query: *const c_char,
) -> *mut c_char {
    let root = match ptr_to_str(root) {
        Some(r) if !r.trim().is_empty() => r,
        _ => {
            return to_raw(serde_json::json!({"ok": false, "error": "chemin requis"}).to_string())
        }
    };
    let query = match ptr_to_str(query) {
        Some(q) => q,
        None => {
            return to_raw(serde_json::json!({"ok": false, "error": "requête vide"}).to_string())
        }
    };
    match search_path(&root, &query) {
        Ok(report) => to_raw(
            serde_json::json!({
                "ok": true,
                "hits": report.hits,
                "summary": report.summary,
                "workspace": report.workspace,
            })
            .to_string(),
        ),
        Err(e) => to_raw(serde_json::json!({"ok": false, "error": e.to_string()}).to_string()),
    }
}
