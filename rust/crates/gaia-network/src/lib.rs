pub mod authorized_decrypt;
pub mod authorized_decrypt_service;
pub mod bluetooth;
pub mod collector;
pub mod connection;
pub mod deep_diagnostic;
pub mod deep_linux;
pub mod deep_windows;
pub mod evaluator;
pub mod ffi;
pub mod secure_terminal;
pub mod service;
pub mod types;
pub mod usb;
pub mod wifi;

pub use collector::{
    MockNetworkCollector, NetworkCollector, NetworkError, SysinfoNetworkCollector,
};
pub use connection::{
    compute_action_digest, create_platform_connection_adapter, ConnectionServiceError,
    NetworkConnectionAction, NetworkConnectionCapabilities, NetworkConnectionDecision,
    NetworkConnectionDraft, NetworkConnectionDraftRequest, NetworkConnectionPreview,
    NetworkConnectionResult, NetworkConnectionService, NetworkConnectionTarget, NetworkTargetKind,
    PlatformSupportLevel,
};
pub use deep_diagnostic::{
    DeepDiagnosticCollector, DeepDiagnosticReport, DiskDeepInfo, DnsConfig, InterfaceDeepInfo,
    PermissionPosture, RouteEntry, ServicesSummary,
};
pub use evaluator::evaluate_network_health;
pub use service::{NetworkService, NetworkTelemetrySummary};
pub use types::*;
pub use wifi::{
    wifi_scan, wifi_status, wifi_connect, wifi_disconnect, wifi_adapter_status,
    WifiNetwork, WifiStatus, WifiError,
};
pub use bluetooth::{
    bt_scan, bt_status, bt_pair, bt_connect, bt_disconnect, bt_sync,
    BluetoothDevice, BluetoothStatus, BluetoothError,
};
pub use usb::{
    usb_scan, usb_detect_changes,
    UsbDevice, UsbScanResult, UsbChanges, UsbError,
};

/// Enveloppe JSON télémétrie réseau pour le pont ctypes.
pub fn network_telemetry_json(summary: &NetworkTelemetrySummary) -> String {
    serde_json::json!({"ok": true, "telemetry": summary}).to_string()
}

/// Enveloppe JSON snapshot réseau pour le pont ctypes.
pub fn network_snapshot_json(snapshot: &NetworkSnapshot) -> String {
    serde_json::json!({"ok": true, "snapshot": snapshot}).to_string()
}

/// Enveloppe JSON diagnostic réseau pour le pont ctypes.
pub fn network_diagnostic_json(diagnostic: &NetworkHealthDiagnostic) -> String {
    serde_json::json!({"ok": true, "diagnostic": diagnostic}).to_string()
}
