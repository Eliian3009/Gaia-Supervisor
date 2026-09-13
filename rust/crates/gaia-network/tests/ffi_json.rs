//! Contrat JSON FFI télémétrie réseau — enveloppe {ok, telemetry|snapshot|diagnostic}.

use gaia_network::service::NetworkTelemetrySummary;
use gaia_network::types::{
    AdapterState, ConnectivityKind, NetworkSnapshot,
};
use gaia_network::{
    network_diagnostic_json, network_snapshot_json, network_telemetry_json,
};

#[test]
fn telemetry_json_marks_ok_and_embeds_summary() {
    let summary = NetworkTelemetrySummary {
        interfaces_count: 2,
        active_interfaces_count: 1,
        primary_ip: Some("10.0.0.1".into()),
        connectivity: ConnectivityKind::LocalOnly,
        wifi_state: AdapterState::Available,
        bluetooth_state: AdapterState::Unavailable,
        total_rx_bytes: 100,
        total_tx_bytes: 50,
        is_simulated: false,
        source: "test".into(),
    };
    let v: serde_json::Value = serde_json::from_str(&network_telemetry_json(&summary)).unwrap();
    assert_eq!(v["ok"], true);
    assert_eq!(v["telemetry"]["primary_ip"], "10.0.0.1");
    assert_eq!(v["telemetry"]["connectivity"], "local_only");
    assert_eq!(v["telemetry"]["is_simulated"], false);
    assert_eq!(v["telemetry"]["source"], "test");
}

#[test]
fn snapshot_and_diagnostic_json_are_ok_envelopes() {
    let snap = NetworkSnapshot::default();
    let s: serde_json::Value = serde_json::from_str(&network_snapshot_json(&snap)).unwrap();
    assert_eq!(s["ok"], true);
    assert!(s.get("snapshot").is_some());

    let diag = gaia_network::evaluate_network_health(&snap);
    let d: serde_json::Value = serde_json::from_str(&network_diagnostic_json(&diag)).unwrap();
    assert_eq!(d["ok"], true);
    assert!(d.get("diagnostic").is_some());
    assert!(d["diagnostic"].get("status").is_some());
}
