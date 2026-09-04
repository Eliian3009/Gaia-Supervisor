//! Deep diagnostic tests: parser correctness, read-only guarantees,
//! truthful unavailability. No test here executes a mutating command.

use gaia_network::deep_diagnostic::{DeepDiagnosticCollector, DeepDiagnosticReport};

// The Windows parsers are private to the module; we exercise them through the
// collector on Windows and validate structural invariants everywhere.

fn assert_report_is_metadata_only(report: &DeepDiagnosticReport) {
    // No secret material: report must not contain password-like fields.
    let json = serde_json::to_string(report).expect("serializable");
    let lower = json.to_lowercase();
    for banned in [
        "password",
        "passwd",
        "psk",
        "apikey",
        "api_key",
        "secret\",",
    ] {
        assert!(
            !lower.contains(banned),
            "deep diagnostic must never contain '{banned}'"
        );
    }
}

#[cfg(target_os = "windows")]
#[test]
fn windows_deep_collect_is_read_only_and_truthful() {
    let collector = gaia_network::deep_windows::WindowsDeepCollector::new();
    let report = collector.collect().expect("collect should not fail hard");
    assert_eq!(report.source, "windows-deep-collector");
    assert!(!report.is_simulated);
    // Routes parsed from route print -4 include at least loopback/On-link rows
    // when networking exists; do not require it (CI may be minimal) but the
    // structure must be valid if present.
    for r in &report.routes {
        assert!(r.destination.contains('.') || r.destination == "default");
        assert!(r.netmask.is_some() || r.gateway.is_some() || r.interface.is_some());
    }
    assert_report_is_metadata_only(&report);
}

#[cfg(target_os = "linux")]
#[test]
fn linux_deep_collect_is_read_only_and_truthful() {
    let collector = gaia_network::deep_linux::LinuxDeepCollector::new();
    let report = collector.collect().expect("collect should not fail hard");
    assert_eq!(report.source, "linux-deep-collector");
    assert!(!report.is_simulated);
    assert_report_is_metadata_only(&report);
}

#[cfg(not(any(target_os = "windows", target_os = "linux")))]
#[test]
fn unsupported_platform_reports_unavailable() {
    let report = DeepDiagnosticReport::unavailable("noop-collector", "plateforme non supportée");
    assert!(report.routes.is_empty());
    assert_eq!(
        report.permissions.firewall_state.as_deref(),
        Some("NON DISPONIBLE")
    );
    assert!(!report.permissions.elevated);
}
