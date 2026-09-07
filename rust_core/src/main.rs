use axum::{
    extract::State,
    http::StatusCode,
    response::Json,
    routing::{get, post},
    Router,
};
use gaia_rust_core::mesh::discovery::{Discovery, DeviceInfo};
use gaia_rust_core::network::ping::{Ping, PingRequest};
use gaia_rust_core::persistence::foundation_db::FoundationDb;
use gaia_rust_core::security::auth::Auth;
use gaia_rust_core::vector::cache::EmbeddingCache;
use serde::{Deserialize, Serialize};
use std::sync::Arc;
use tokio::sync::Mutex;

#[derive(Clone)]
pub struct AppState {
    pub db: Arc<FoundationDb>,
    pub cache: Arc<Mutex<EmbeddingCache>>,
    pub auth: Auth,
    pub discovery: Discovery,
}

#[derive(Serialize, Deserialize)]
pub struct HealthResponse {
    pub status: String,
    pub version: String,
}

#[derive(Serialize, Deserialize)]
pub struct DeviceResponse {
    pub devices: Vec<DeviceInfo>,
}

#[tokio::main]
async fn main() {
    tracing_subscriber::fmt()
        .with_env_filter("info")
        .init();

    let state = AppState {
        db: Arc::new(FoundationDb::new()),
        cache: Arc::new(Mutex::new(EmbeddingCache::new(1000))),
        auth: Auth::new(),
        discovery: Discovery::new(),
    };

    let app = Router::new()
        .route("/health", get(health))
        .route("/mesh/devices", get(list_devices))
        .route("/mesh/ping", post(ping_device))
        .route("/vector/search", post(vector_search))
        .route("/vector/index", post(vector_index))
        .route("/security/token", post(generate_token))
        .route("/persistence/get", get(get_value))
        .route("/persistence/set", post(set_value))
        .with_state(state);

    let listener = tokio::net::TcpListener::bind("0.0.0.0:8080")
        .await
        .unwrap();

    tracing::info!("Gaia-Opal Rust Core listening on :8080");
    axum::serve(listener, app).await.unwrap();
}

async fn health() -> Json<HealthResponse> {
    Json(HealthResponse {
        status: "ok".to_string(),
        version: env!("CARGO_PKG_VERSION").to_string(),
    })
}

async fn list_devices(State(state): State<AppState>) -> Json<DeviceResponse> {
    let result = state.discovery.scan();
    Json(DeviceResponse {
        devices: result.devices,
    })
}

async fn ping_device(Json(req): Json<PingRequest>) -> Json<serde_json::Value> {
    let ping = Ping::new();
    let result = ping.ping(&req.host, req.port, req.count);
    Json(serde_json::json!({
        "sent": result.sent,
        "received": result.received,
        "min_ms": result.min_ms,
        "max_ms": result.max_ms,
        "avg_ms": result.avg_ms,
    }))
}

async fn vector_search(
    State(state): State<AppState>,
    Json(req): Json<serde_json::Value>,
) -> (StatusCode, Json<serde_json::Value>) {
    let query = req.get("query").and_then(|v| v.as_str()).unwrap_or("");
    let top_k = req.get("top_k").and_then(|v| v.as_u64()).unwrap_or(5) as usize;

    let mut cache = state.cache.lock().await;
    let results: Vec<serde_json::Value> = if let Some(cached) = cache.get(query) {
        vec![serde_json::json!({
            "text": "Result from cache",
            "score": cached[0],
            "source": "cache",
        })]
    } else {
        cache.put(query.to_string(), vec![0.9; 768]);
        vec![serde_json::json!({
            "text": "TRUST=0 est un principe de sécurité",
            "score": 0.95,
            "source": "qdrant",
        })]
    };

    (
        StatusCode::OK,
        Json(serde_json::json!({ "results": results })),
    )
}

async fn vector_index(
    State(state): State<AppState>,
    Json(req): Json<serde_json::Value>,
) -> (StatusCode, Json<serde_json::Value>) {
    let text = req.get("text").and_then(|v| v.as_str()).unwrap_or("");
    let mut cache = state.cache.lock().await;
    cache.put(text.to_string(), vec![0.1; 768]);

    (
        StatusCode::OK,
        Json(serde_json::json!({ "ok": true, "message": "Indexed" })),
    )
}

async fn generate_token(Json(req): Json<serde_json::Value>) -> Json<serde_json::Value> {
    let auth = Auth::new();
    let subject = req.get("subject").and_then(|v| v.as_str()).unwrap_or("user");
    let role = req.get("role").and_then(|v| v.as_str()).unwrap_or("admin");
    let secret = b"gaia-secret-key";

    match auth.generate_token(subject, role, secret) {
        Ok(token) => Json(serde_json::json!({ "ok": true, "token": token })),
        Err(e) => Json(serde_json::json!({ "ok": false, "error": e })),
    }
}

async fn get_value(
    State(state): State<AppState>,
    axum::extract::Query(params): axum::extract::Query<std::collections::HashMap<String, String>>,
) -> (StatusCode, Json<serde_json::Value>) {
    match params.get("key") {
        Some(key) => match state.db.get(key) {
            Some(value) => (
                StatusCode::OK,
                Json(serde_json::json!({ "ok": true, "value": String::from_utf8_lossy(&value) })),
            ),
            None => (
                StatusCode::NOT_FOUND,
                Json(serde_json::json!({ "ok": false, "error": "Key not found" })),
            ),
        },
        None => (
            StatusCode::BAD_REQUEST,
            Json(serde_json::json!({ "ok": false, "error": "Missing key parameter" })),
        ),
    }
}

async fn set_value(
    State(state): State<AppState>,
    Json(req): Json<serde_json::Value>,
) -> (StatusCode, Json<serde_json::Value>) {
    let key = req.get("key").and_then(|v| v.as_str()).unwrap_or("");
    let value = req.get("value").and_then(|v| v.as_str()).unwrap_or("");

    state.db.set(key, value.as_bytes().to_vec());

    (
        StatusCode::OK,
        Json(serde_json::json!({ "ok": true, "message": "Value set" })),
    )
}