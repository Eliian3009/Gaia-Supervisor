//! gaia-create — local creative studios (Images via ComfyUI, Rêves queue,
//! Voix via TTS/STT local endpoints).
//!
//! Truthfulness contract: every capability reports real availability by
//! probing the local service. When a service is absent the studio reports
//! NON DISPONIBLE — no simulated generation, ever.

pub mod ffi;

use serde::{Deserialize, Serialize};
use std::time::Duration;

const HTTP_TIMEOUT: Duration = Duration::from_secs(10);
/// Probe rapide (create_status) : échouer vite si ComfyUI est down.
const PROBE_TIMEOUT: Duration = Duration::from_millis(250);
const PROBE_CONNECT_TIMEOUT: Duration = Duration::from_millis(100);

fn http_client() -> Result<reqwest::Client, CreateError> {
    reqwest::Client::builder()
        .timeout(HTTP_TIMEOUT)
        .build()
        .map_err(|e| CreateError::Backend(e.to_string()))
}

fn http_client_probe() -> Result<reqwest::Client, CreateError> {
    reqwest::Client::builder()
        .connect_timeout(PROBE_CONNECT_TIMEOUT)
        .timeout(PROBE_TIMEOUT)
        .build()
        .map_err(|e| CreateError::Backend(e.to_string()))
}

/// Enveloppe JSON succès pour le pont ctypes (`{"ok": true, ...}`).
pub fn json_ok(payload: serde_json::Value) -> String {
    match payload {
        serde_json::Value::Object(mut map) => {
            map.insert("ok".into(), serde_json::Value::Bool(true));
            serde_json::Value::Object(map).to_string()
        }
        other => serde_json::json!({"ok": true, "value": other}).to_string(),
    }
}

/// Enveloppe JSON échec pour le pont ctypes.
pub fn json_err(error: impl ToString) -> String {
    serde_json::json!({"ok": false, "error": error.to_string()}).to_string()
}

/// Réponse JSON déterministe pour `dream_seed` (contrat FFI).
pub fn dream_seed_json(prompt: &str) -> String {
    if prompt.trim().is_empty() {
        return json_err("Prompt vide");
    }
    json_ok(serde_json::json!({"dream": dream_seed(prompt)}))
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ServiceKind {
    ComfyUi,
    TtsLocal,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct ServiceStatus {
    pub kind: ServiceKind,
    pub endpoint: String,
    pub available: bool,
    pub detail: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct ImageGenerationRequest {
    pub prompt: String,
    pub width: u32,
    pub height: u32,
    pub steps: u32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct ImageGenerationResult {
    pub success: bool,
    /// ComfyUI prompt id for polling /status — None on refusal.
    pub job_id: Option<String>,
    pub refusal_reason: Option<String>,
}

#[derive(Debug, thiserror::Error)]
pub enum CreateError {
    #[error("Service NON DISPONIBLE : {0}")]
    Unavailable(String),
    #[error("Requête invalide : {0}")]
    Invalid(String),
    #[error("Erreur service : {0}")]
    Backend(String),
}

/// Probes a ComfyUI instance at `endpoint` (e.g. http://127.0.0.1:8188).
pub async fn probe_comfyui(endpoint: &str) -> ServiceStatus {
    let url = format!("{endpoint}/system_stats");
    let client = match http_client_probe() {
        Ok(c) => c,
        Err(e) => {
            return ServiceStatus {
                kind: ServiceKind::ComfyUi,
                endpoint: endpoint.to_string(),
                available: false,
                detail: Some(format!("NON DISPONIBLE : {e}")),
            };
        }
    };
    match client.get(&url).send().await {
        Ok(resp) if resp.status().is_success() => ServiceStatus {
            kind: ServiceKind::ComfyUi,
            endpoint: endpoint.to_string(),
            available: true,
            detail: None,
        },
        Ok(resp) => ServiceStatus {
            kind: ServiceKind::ComfyUi,
            endpoint: endpoint.to_string(),
            available: false,
            detail: Some(format!("Réponse HTTP {}", resp.status())),
        },
        Err(e) => ServiceStatus {
            kind: ServiceKind::ComfyUi,
            endpoint: endpoint.to_string(),
            available: false,
            detail: Some(format!("NON DISPONIBLE : {e}")),
        },
    }
}

/// Submits an image generation workflow to ComfyUI. The workflow is the
/// standard txt2img graph; ComfyUI queues it and returns a prompt id.
pub async fn generate_image(
    endpoint: &str,
    request: &ImageGenerationRequest,
) -> Result<ImageGenerationResult, CreateError> {
    if request.prompt.trim().is_empty() {
        return Err(CreateError::Invalid("Prompt vide".to_string()));
    }
    let status = probe_comfyui(endpoint).await;
    if !status.available {
        return Err(CreateError::Unavailable(
            status
                .detail
                .unwrap_or_else(|| "ComfyUI injoignable".to_string()),
        ));
    }

    // Minimal txt2img API-format workflow. Checkpoint name is discovered from
    // /object_info/CheckpointLoaderSimple at submit time.
    let client = http_client()?;
    let models: serde_json::Value = client
        .get(format!("{endpoint}/object_info/CheckpointLoaderSimple"))
        .send()
        .await
        .map_err(|e| CreateError::Backend(e.to_string()))?
        .json()
        .await
        .map_err(|e| CreateError::Backend(e.to_string()))?;

    let ckpt = models["CheckpointLoaderSimple"]["input"]["required"]["ckpt_name"][0]
        .as_array()
        .and_then(|a| a.first())
        .and_then(|v| v.as_str())
        .ok_or_else(|| CreateError::Backend("Aucun checkpoint ComfyUI trouvé".to_string()))?
        .to_string();

    let workflow = serde_json::json!({
        "prompt": {
            "1": { "class_type": "CheckpointLoaderSimple", "inputs": { "ckpt_name": ckpt } },
            "2": { "class_type": "CLIPTextEncode", "inputs": { "text": request.prompt, "clip": ["1", 1] } },
            "3": { "class_type": "CLIPTextEncode", "inputs": { "text": "", "clip": ["1", 1] } },
            "4": { "class_type": "EmptyLatentImage", "inputs": {
                "width": request.width, "height": request.height, "batch_size": 1 } },
            "5": { "class_type": "KSampler", "inputs": {
                "seed": rand_seed(), "steps": request.steps, "cfg": 7.0,
                "sampler_name": "euler", "scheduler": "normal",
                "model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0],
                "latent_image": ["4", 0] } },
            "6": { "class_type": "VAEDecode", "inputs": { "samples": ["5", 0], "vae": ["1", 2] } },
            "7": { "class_type": "SaveImage", "inputs": { "images": ["6", 0], "filename_prefix": "gaia-create" } }
        }
    });

    let resp: serde_json::Value = client
        .post(format!("{endpoint}/prompt"))
        .json(&workflow)
        .send()
        .await
        .map_err(|e| CreateError::Backend(e.to_string()))?
        .json()
        .await
        .map_err(|e| CreateError::Backend(e.to_string()))?;

    let job_id = resp["prompt_id"].as_str().map(|s| s.to_string());
    if let Some(id) = job_id {
        Ok(ImageGenerationResult {
            success: true,
            job_id: Some(id),
            refusal_reason: None,
        })
    } else {
        let err = resp["error"]
            .as_str()
            .unwrap_or("Rejet ComfyUI sans message")
            .to_string();
        Ok(ImageGenerationResult {
            success: false,
            job_id: None,
            refusal_reason: Some(err),
        })
    }
}

fn rand_seed() -> u64 {
    use std::time::{SystemTime, UNIX_EPOCH};
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_nanos() as u64)
        .unwrap_or(42)
}

// ---- Rêves (Dreams) : file de générations imaginaires locales ----

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct DreamEntry {
    pub id: String,
    pub seed_prompt: String,
    pub created_at: String,
    pub status: String, // "reve" | "en_cours" | "materialise"
}

/// Génère une "grève de rêve" : variation onirique déterministe du prompt
/// (local, sans IA distante — le rêve est composé par des règles locales).
pub fn dream_seed(prompt: &str) -> DreamEntry {
    let motifs = [
        "cuivre patiné",
        "brume lente",
        "racines de bronze",
        "aube terreuse",
        "mousses électriques",
        "sable magnétique",
        "pluie tiède",
        "lichens lumineux",
    ];
    let mut acc: u64 = 7;
    for b in prompt.bytes() {
        acc = acc.wrapping_mul(31).wrapping_add(b as u64);
    }
    let m1 = motifs[(acc % motifs.len() as u64) as usize];
    let m2 = motifs[((acc / 13) % motifs.len() as u64) as usize];
    DreamEntry {
        id: format!("reve-{acc:016x}"),
        seed_prompt: format!("{prompt}, {m1}, {m2}"),
        created_at: chrono::Utc::now().to_rfc3339(),
        status: "reve".to_string(),
    }
}

// ---- Voix : TTS/STT local via endpoints standards (Piper/whisper.cpp) ----

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct VoiceStatus {
    pub tts_available: bool,
    pub stt_available: bool,
    pub detail: Option<String>,
}

/// Polls ComfyUI `/history/{job_id}` — truthful empty history if unknown.
pub async fn poll_image_job(
    endpoint: &str,
    job_id: &str,
) -> Result<serde_json::Value, CreateError> {
    if job_id.trim().is_empty() {
        return Err(CreateError::Invalid("job_id vide".to_string()));
    }
    let client = http_client()?;
    let resp = client
        .get(format!("{endpoint}/history/{job_id}"))
        .send()
        .await
        .map_err(|e| CreateError::Backend(e.to_string()))?;
    if !resp.status().is_success() {
        return Err(CreateError::Backend(format!(
            "HTTP {} sur /history",
            resp.status()
        )));
    }
    resp.json()
        .await
        .map_err(|e| CreateError::Backend(e.to_string()))
}

pub async fn probe_voice(tts_endpoint: &str, stt_endpoint: &str) -> VoiceStatus {
    let client = match http_client_probe() {
        Ok(c) => c,
        Err(e) => {
            return VoiceStatus {
                tts_available: false,
                stt_available: false,
                detail: Some(format!("NON DISPONIBLE : {e}")),
            };
        }
    };
    let tts = client
        .get(tts_endpoint)
        .send()
        .await
        .map(|r| r.status().is_success())
        .unwrap_or(false);
    let stt = client
        .get(stt_endpoint)
        .send()
        .await
        .map(|r| r.status().is_success())
        .unwrap_or(false);
    VoiceStatus {
        tts_available: tts,
        stt_available: stt,
        detail: if !tts && !stt {
            Some("NON DISPONIBLE : aucun serveur vocal local détecté".to_string())
        } else {
            None
        },
    }
}
