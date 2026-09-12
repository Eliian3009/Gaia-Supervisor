//! Contrat JSON FFI télémétrie — enveloppe {ok, telemetry|snapshot|diagnostic}.

use gaia_system::service::SystemTelemetrySummary;
use gaia_system::{diagnostic_json, snapshot_json, telemetry_json};
use gaia_system::types::SystemSnapshot;

#[test]
fn telemetry_json_marks_ok_and_embeds_summary() {
    let summary = SystemTelemetrySummary {
        cpu_usage_percent: 12.5,
        used_memory_mb: 1024,
        total_memory_mb: 8192,
        memory_usage_percent: 12.5,
        host_name: "gaia".into(),
        os_name: "Linux".into(),
        uptime_seconds: 42,
        is_simulated: false,
        source: "test".into(),
    };
    let v: serde_json::Value = serde_json::from_str(&telemetry_json(&summary)).unwrap();
    assert_eq!(v["ok"], true);
    assert_eq!(v["telemetry"]["host_name"], "gaia");
    assert_eq!(v["telemetry"]["is_simulated"], false);
}

#[test]
fn snapshot_and_diagnostic_json_are_ok_envelopes() {
    let snap = SystemSnapshot::default();
    let s: serde_json::Value = serde_json::from_str(&snapshot_json(&snap)).unwrap();
    assert_eq!(s["ok"], true);
    assert!(s.get("snapshot").is_some());

    let diag = gaia_system::evaluator::evaluate_health(&snap);
    let d: serde_json::Value = serde_json::from_str(&diagnostic_json(&diag)).unwrap();
    assert_eq!(d["ok"], true);
    assert!(d.get("diagnostic").is_some());
}
