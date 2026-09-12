pub mod collector;
pub mod evaluator;
pub mod ffi;
pub mod service;
pub mod types;

pub use collector::{MockSystemCollector, SysinfoCollector, SystemCollector};
pub use evaluator::evaluate_health;
pub use service::{SystemService, SystemTelemetrySummary};
pub use types::*;

/// Enveloppe JSON télémétrie pour le pont ctypes.
pub fn telemetry_json(summary: &SystemTelemetrySummary) -> String {
    serde_json::json!({"ok": true, "telemetry": summary}).to_string()
}

/// Enveloppe JSON snapshot pour le pont ctypes.
pub fn snapshot_json(snapshot: &SystemSnapshot) -> String {
    serde_json::json!({"ok": true, "snapshot": snapshot}).to_string()
}

/// Enveloppe JSON diagnostic pour le pont ctypes.
pub fn diagnostic_json(diagnostic: &HealthDiagnostic) -> String {
    serde_json::json!({"ok": true, "diagnostic": diagnostic}).to_string()
}
