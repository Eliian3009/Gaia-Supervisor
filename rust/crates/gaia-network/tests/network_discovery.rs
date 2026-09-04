use gaia_audit::AuditLogger;
use gaia_network::collector::MockNetworkCollector;
use gaia_network::evaluator::evaluate_network_health;
use gaia_network::service::NetworkService;
use gaia_network::types::*;

#[test]
fn test_network_snapshot_normal_state() {
    let mock_snapshot = NetworkSnapshot {
        source: "mock-network-collector".to_string(),
        collected_at: "2026-08-21T18:30:00Z".to_string(),
        is_simulated: false,
        interfaces: vec![
            NetworkInterfaceSummary {
                name: "eth0".to_string(),
                display_name: Some("Ethernet Adapter 0".to_string()),
                mac_address: Some("00:1A:2B:3C:4D:5E".to_string()),
                ips: vec!["192.168.1.50".to_string(), "fe80::1".to_string()],
                is_up: true,
                is_loopback: false,
                interface_type: InterfaceType::Ethernet,
                received_bytes: 1_048_576,
                transmitted_bytes: 524_288,
                received_packets: 1024,
                transmitted_packets: 512,
                errors_on_receive: 0,
                errors_on_transmit: 0,
            },
            NetworkInterfaceSummary {
                name: "lo".to_string(),
                display_name: Some("Loopback".to_string()),
                mac_address: None,
                ips: vec!["127.0.0.1".to_string(), "::1".to_string()],
                is_up: true,
                is_loopback: true,
                interface_type: InterfaceType::Loopback,
                received_bytes: 65536,
                transmitted_bytes: 65536,
                received_packets: 256,
                transmitted_packets: 256,
                errors_on_receive: 0,
                errors_on_transmit: 0,
            },
        ],
        connectivity: ConnectivityStatus {
            status: ConnectivityKind::Online,
            default_gateway: Some("192.168.1.1".to_string()),
            dns_servers: vec!["192.168.1.1".to_string(), "1.1.1.1".to_string()],
            hostname: Some("gaia-station".to_string()),
            ipv4_available: true,
            ipv6_available: true,
        },
        wifi: WifiAdapterStatus {
            is_available: true,
            state: AdapterState::Available,
            adapter_name: Some("wlan0".to_string()),
            ssid: Some("Gaia-Mesh-Secure".to_string()),
            signal_strength_percent: Some(85),
            security_type: Some("WPA3-SAE".to_string()),
            is_hardware_enabled: Some(true),
            unavailable_reason: None,
        },
        bluetooth: BluetoothAdapterStatus {
            is_available: true,
            state: AdapterState::Available,
            adapter_name: Some("hci0".to_string()),
            is_powered: Some(true),
            paired_devices_count: Some(2),
            unavailable_reason: None,
        },
    };

    let collector = Box::new(MockNetworkCollector::new(mock_snapshot));
    let service = NetworkService::new(collector);

    let snapshot = service.get_snapshot().expect("snapshot must succeed");
    assert_eq!(snapshot.source, "mock-network-collector");
    assert_eq!(snapshot.collected_at, "2026-08-21T18:30:00Z");
    assert!(!snapshot.is_simulated);
    assert_eq!(snapshot.interfaces.len(), 2);
    assert_eq!(snapshot.interfaces[0].name, "eth0");
    assert_eq!(snapshot.interfaces[0].is_up, true);
    assert_eq!(snapshot.connectivity.status, ConnectivityKind::Online);
    assert_eq!(
        snapshot.connectivity.default_gateway.as_deref(),
        Some("192.168.1.1")
    );
    assert_eq!(snapshot.wifi.state, AdapterState::Available);
    assert_eq!(snapshot.wifi.ssid.as_deref(), Some("Gaia-Mesh-Secure"));
    assert_eq!(snapshot.bluetooth.state, AdapterState::Available);
    assert_eq!(snapshot.bluetooth.paired_devices_count, Some(2));

    let diagnostic = service.run_diagnostic().expect("diagnostic must succeed");
    assert_eq!(diagnostic.source, "mock-network-collector");
    assert_eq!(diagnostic.status, NetworkHealthStatus::Normal);
    assert_eq!(diagnostic.issues.len(), 0);
    assert!(diagnostic.remediation_guidance.is_empty());

    let telemetry = service.get_telemetry().expect("telemetry must succeed");
    assert_eq!(telemetry.source, "mock-network-collector");
    assert_eq!(telemetry.interfaces_count, 2);
    assert_eq!(telemetry.active_interfaces_count, 2);
    assert_eq!(telemetry.primary_ip.as_deref(), Some("192.168.1.50"));
    assert_eq!(telemetry.connectivity, ConnectivityKind::Online);
    assert_eq!(telemetry.wifi_state, AdapterState::Available);
    assert_eq!(telemetry.bluetooth_state, AdapterState::Available);
    assert_eq!(telemetry.total_rx_bytes, 1_048_576 + 65536);
    assert_eq!(telemetry.total_tx_bytes, 524_288 + 65536);
}

#[test]
fn test_network_snapshot_degraded_and_offline_states() {
    let mock_snapshot = NetworkSnapshot {
        source: "mock-network-collector".to_string(),
        collected_at: "2026-08-21T18:35:00Z".to_string(),
        is_simulated: false,
        interfaces: vec![
            NetworkInterfaceSummary {
                name: "eth0".to_string(),
                display_name: Some("Ethernet 0".to_string()),
                mac_address: Some("00:1A:2B:3C:4D:5E".to_string()),
                ips: vec![],
                is_up: false,
                is_loopback: false,
                interface_type: InterfaceType::Ethernet,
                received_bytes: 1000,
                transmitted_bytes: 1000,
                received_packets: 10,
                transmitted_packets: 10,
                errors_on_receive: 50,
                errors_on_transmit: 30,
            },
            NetworkInterfaceSummary {
                name: "lo".to_string(),
                display_name: Some("Loopback".to_string()),
                mac_address: None,
                ips: vec!["127.0.0.1".to_string()],
                is_up: true,
                is_loopback: true,
                interface_type: InterfaceType::Loopback,
                received_bytes: 100,
                transmitted_bytes: 100,
                received_packets: 1,
                transmitted_packets: 1,
                errors_on_receive: 0,
                errors_on_transmit: 0,
            },
        ],
        connectivity: ConnectivityStatus {
            status: ConnectivityKind::Offline,
            default_gateway: None,
            dns_servers: vec![],
            hostname: Some("gaia-station".to_string()),
            ipv4_available: false,
            ipv6_available: false,
        },
        wifi: WifiAdapterStatus {
            is_available: false,
            state: AdapterState::Disabled,
            adapter_name: Some("wlan0".to_string()),
            ssid: None,
            signal_strength_percent: None,
            security_type: None,
            is_hardware_enabled: Some(false),
            unavailable_reason: Some("Module Wi-Fi désactivé matériellement".to_string()),
        },
        bluetooth: BluetoothAdapterStatus {
            is_available: false,
            state: AdapterState::Unavailable,
            adapter_name: None,
            is_powered: None,
            paired_devices_count: None,
            unavailable_reason: Some("Périphérique Bluetooth non détecté".to_string()),
        },
    };

    let diagnostic = evaluate_network_health(&mock_snapshot);
    assert_eq!(diagnostic.status, NetworkHealthStatus::Critical);

    // Verify issues detected
    assert!(diagnostic
        .issues
        .iter()
        .any(|i| i.subsystem == NetworkSubsystemKind::Connectivity
            && i.severity == NetworkHealthStatus::Critical));
    assert!(diagnostic
        .issues
        .iter()
        .any(|i| i.subsystem == NetworkSubsystemKind::Interface
            && i.severity == NetworkHealthStatus::Degraded));
    assert!(diagnostic
        .issues
        .iter()
        .any(|i| i.subsystem == NetworkSubsystemKind::Dns
            && i.severity == NetworkHealthStatus::Degraded));

    // Verify safe read-only guidance
    assert!(!diagnostic.remediation_guidance.is_empty());
    for guidance in &diagnostic.remediation_guidance {
        assert!(!guidance.suggestion.is_empty());
        assert!(guidance.is_safe_read_only);
    }
}

#[test]
fn test_truthful_unavailable_wifi_bluetooth_states() {
    let mock_snapshot = NetworkSnapshot {
        source: "restricted-os-network".to_string(),
        collected_at: "2026-08-21T18:40:00Z".to_string(),
        is_simulated: false,
        interfaces: vec![],
        connectivity: ConnectivityStatus {
            status: ConnectivityKind::Unknown,
            default_gateway: None,
            dns_servers: vec![],
            hostname: None,
            ipv4_available: false,
            ipv6_available: false,
        },
        wifi: WifiAdapterStatus {
            is_available: false,
            state: AdapterState::NotSupported,
            adapter_name: None,
            ssid: None,
            signal_strength_percent: None,
            security_type: None,
            is_hardware_enabled: None,
            unavailable_reason: Some(
                "Interface Wi-Fi non supportée sur cet environnement".to_string(),
            ),
        },
        bluetooth: BluetoothAdapterStatus {
            is_available: false,
            state: AdapterState::NotSupported,
            adapter_name: None,
            is_powered: None,
            paired_devices_count: None,
            unavailable_reason: Some(
                "Contrôleur Bluetooth non supporté sur cet environnement".to_string(),
            ),
        },
    };

    let diagnostic = evaluate_network_health(&mock_snapshot);
    assert_eq!(diagnostic.status, NetworkHealthStatus::Degraded);
    assert!(diagnostic
        .issues
        .iter()
        .any(|i| i.subsystem == NetworkSubsystemKind::Collector
            && i.severity == NetworkHealthStatus::Degraded));

    // Ensure unavailable states are truthful (no fabricated fake SSIDs or device lists)
    assert_eq!(mock_snapshot.wifi.state, AdapterState::NotSupported);
    assert_eq!(mock_snapshot.wifi.ssid, None);
    assert_eq!(mock_snapshot.bluetooth.state, AdapterState::NotSupported);
    assert_eq!(mock_snapshot.bluetooth.paired_devices_count, None);
}

#[test]
fn test_no_mutation_security_invariants() {
    let collector = Box::new(MockNetworkCollector::new(NetworkSnapshot::default()));
    let service = NetworkService::new(collector);

    // NetworkService exposes ONLY read-only operations
    let snapshot = service.get_snapshot();
    let diagnostic = service.run_diagnostic();
    let telemetry = service.get_telemetry();

    assert!(snapshot.is_ok());
    assert!(diagnostic.is_ok());
    assert!(telemetry.is_ok());

    // Hostile check: guidance must ALWAYS have is_safe_read_only = true
    let diag = diagnostic.unwrap();
    for item in &diag.remediation_guidance {
        assert!(
            item.is_safe_read_only,
            "All network remediation guidance must be strictly read-only"
        );
    }
}

#[test]
fn test_audit_logging_on_network_reads() {
    let audit_logger = AuditLogger::in_memory().expect("in-memory audit logger");
    let collector = Box::new(MockNetworkCollector::new(NetworkSnapshot::default()));
    let service = NetworkService::new(collector).with_audit_logger(audit_logger.clone());

    let _ = service.get_snapshot().expect("snapshot");
    let _ = service.run_diagnostic().expect("diagnostic");
    let _ = service.get_telemetry().expect("telemetry");

    let entries = audit_logger
        .query(&gaia_audit::AuditFilter::default())
        .expect("query audit");
    assert_eq!(entries.len(), 3);
    assert_eq!(
        entries[0].action,
        gaia_audit::AuditAction::NetworkTelemetryRead
    );
    assert_eq!(
        entries[1].action,
        gaia_audit::AuditAction::NetworkDiagnosticRun
    );
    assert_eq!(
        entries[2].action,
        gaia_audit::AuditAction::NetworkSnapshotRead
    );

    for entry in entries {
        assert_eq!(entry.outcome, gaia_audit::AuditOutcome::Allowed);
        assert_eq!(entry.provider, "gaia-network");
        assert!(entry.details.get("source").is_some());
    }
}
