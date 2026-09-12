//! FFI layer — C ABI bridge for Python ctypes.
//! All functions return JSON strings that must be freed with `create_free_string`.

use std::ffi::{c_char, CStr, CString};

use crate::{
    dream_seed_json, generate_image, json_err, json_ok, poll_image_job, probe_comfyui, probe_voice,
    ImageGenerationRequest,
};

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

fn block_on<F: std::future::Future>(fut: F) -> F::Output {
    tokio::runtime::Builder::new_current_thread()
        .enable_all()
        .build()
        .expect("tokio runtime")
        .block_on(fut)
}

/// Free a string previously allocated by this crate.
#[no_mangle]
pub extern "C" fn create_free_string(s: *mut c_char) {
    if !s.is_null() {
        unsafe {
            let _ = CString::from_raw(s);
        }
    }
}

/// Probe ComfyUI. `endpoint` may be null → http://127.0.0.1:8188
#[no_mangle]
pub extern "C" fn create_probe_comfyui_ffi(endpoint: *const c_char) -> *mut c_char {
    let endpoint = ptr_to_str(endpoint).unwrap_or_else(|| "http://127.0.0.1:8188".into());
    let status = block_on(probe_comfyui(&endpoint));
    to_raw(json_ok(serde_json::json!({
        "kind": status.kind,
        "endpoint": status.endpoint,
        "available": status.available,
        "detail": status.detail,
    })))
}

/// Submit txt2img to ComfyUI. Returns job_id or truthful refusal.
#[no_mangle]
pub extern "C" fn create_generate_image_ffi(
    endpoint: *const c_char,
    prompt: *const c_char,
    width: u32,
    height: u32,
    steps: u32,
) -> *mut c_char {
    let endpoint = ptr_to_str(endpoint).unwrap_or_else(|| "http://127.0.0.1:8188".into());
    let prompt = match ptr_to_str(prompt) {
        Some(p) => p,
        None => return to_raw(json_err("Prompt vide")),
    };
    let req = ImageGenerationRequest {
        prompt,
        width: if width == 0 { 512 } else { width },
        height: if height == 0 { 512 } else { height },
        steps: if steps == 0 { 8 } else { steps },
    };
    match block_on(generate_image(&endpoint, &req)) {
        Ok(r) => to_raw(json_ok(serde_json::json!({
            "success": r.success,
            "job_id": r.job_id,
            "refusal_reason": r.refusal_reason,
        }))),
        Err(e) => to_raw(json_err(e)),
    }
}

/// Poll ComfyUI history for a prompt id.
#[no_mangle]
pub extern "C" fn create_poll_job_ffi(endpoint: *const c_char, job_id: *const c_char) -> *mut c_char {
    let endpoint = ptr_to_str(endpoint).unwrap_or_else(|| "http://127.0.0.1:8188".into());
    let job_id = match ptr_to_str(job_id) {
        Some(id) => id,
        None => return to_raw(json_err("job_id vide")),
    };
    match block_on(poll_image_job(&endpoint, &job_id)) {
        Ok(history) => to_raw(json_ok(serde_json::json!({"history": history}))),
        Err(e) => to_raw(json_err(e)),
    }
}

/// Local dream seed (no network).
#[no_mangle]
pub extern "C" fn create_dream_seed_ffi(prompt: *const c_char) -> *mut c_char {
    let prompt = ptr_to_str(prompt).unwrap_or_default();
    to_raw(dream_seed_json(&prompt))
}

/// Probe local TTS/STT endpoints.
#[no_mangle]
pub extern "C" fn create_probe_voice_ffi(
    tts_endpoint: *const c_char,
    stt_endpoint: *const c_char,
) -> *mut c_char {
    let tts = ptr_to_str(tts_endpoint).unwrap_or_else(|| "http://127.0.0.1:5000".into());
    let stt = ptr_to_str(stt_endpoint).unwrap_or_else(|| "http://127.0.0.1:8080".into());
    let status = block_on(probe_voice(&tts, &stt));
    to_raw(json_ok(serde_json::json!({
        "tts_available": status.tts_available,
        "stt_available": status.stt_available,
        "detail": status.detail,
    })))
}
