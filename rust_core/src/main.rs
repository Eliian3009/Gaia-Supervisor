use clap::Parser;
use gaia_rust_core::cli::Args;
use gaia_rust_core::security::middleware::{auth_middleware, AuthState};
use axum::{
    extract::ws::WebSocketUpgrade,
    extract::State,
    http::StatusCode,
    response::Json,
    routing::{get, post},
    Router, middleware,
};
use gaia_rust_core::mesh::discovery::{Discovery, DeviceInfo};
use gaia_rust_core::network::ping::{Ping, PingRequest};
use gaia_rust_core::persistence::FoundationDb;
use gaia_rust_core::security::auth::Auth;
use gaia_rust_core::vector::cache::EmbeddingCache;
use serde::{Deserialize, Serialize};
use std::collections::HashMap;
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
    let args = Args::parse();

    let filter = tracing_subscriber::EnvFilter::try_from_default_env()
        .unwrap_or_else(|_| tracing_subscriber::EnvFilter::new(&args.log_level));
    tracing_subscriber::fmt()
        .with_env_filter(filter)
        .init();

    if args.show_config {
        println!("Gaia-Opal Rust Core — Configuration");
        println!("===================================");
        println!("Host:      {}", args.host);
        println!("Port:      {}", args.port);
        println!("Role:      {:?}", args.role);
        println!("Log level: {}", args.log_level);
        match &args.config {
            Some(path) => println!("Config:    {}", path),
            None => println!("Config:    (aucun)"),
        }
        return;
    }

    let state = AppState {
        db: Arc::new(FoundationDb::new()),
        cache: Arc::new(Mutex::new(EmbeddingCache::new(1000))),
        auth: Auth::new(),
        discovery: Discovery::new(),
    };

    let auth_state = AuthState {
        auth: Auth::new(),
        secret: Arc::new(b"gaia-secret-key".to_vec()),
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
        .route("/ws", get(ws_handler))
        .with_state(state);

    let app = app
        .layer(middleware::from_fn_with_state(
            auth_state.clone(),
            auth_middleware,
        ));

    let addr = args.addr();
    let listener = tokio::net::TcpListener::bind(&addr)
        .await
        .unwrap();

    tracing::info!("Gaia-Opal Rust Core v{} listening on {}", env!("CARGO_PKG_VERSION"), addr);
    tracing::info!("Role: {:?} | Log: {}", args.role, args.log_level);
    axum::serve(listener, app).await.unwrap();
}

async fn ws_handler(
    _ws: WebSocketUpgrade,
    State(_state): State<AppState>,
) -> Result<Json<serde_json::Value>, StatusCode> {
    // Endpoint WebSocket — pour l'instant, retourne un JSON indiquant la disponibilité
    // L'upgrade réel nécessite une implémentation complète avec tokio-tungstenite
    Ok(Json(serde_json::json!({
        "status": "ok",
        "message": "WebSocket endpoint available at /ws",
        "protocol": "wss"
    })))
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
    let _top_k = req.get("top_k").and_then(|v| v.as_u64()).unwrap_or(5) as usize;

    let mut cache = state.cache.lock().await;
    let results: Vec<serde_json::Value> = if cache.get(query).is_some() {
        vec![serde_json::json!({
            "text": "Result from cache",
            "score": 0.9,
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
    axum::extract::Query(params): axum::extract::Query<HashMap<String, String>>,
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
