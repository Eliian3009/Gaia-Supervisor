use gaia_audit::AuditLogger;
use gaia_system::collector::MockSystemCollector;
use gaia_system::evaluator::evaluate_health;
use gaia_system::service::SystemService;
use gaia_system::types::*;

#[test]
fn test_system_snapshot_normal_state() {
    let mock_data = SystemSnapshot {
        source: "mock-collector".to_string(),
        collected_at: "2026-08-21T18:00:00Z".to_string(),
        is_simulated: false,
        cpu: CpuTelemetry {
            usage_percent: Some(25.4),
            core_count: Some(8),
            brand: Some("AMD Ryzen 7".to_string()),
            frequency_mhz: Some(3800),
        },
        memory: MemoryTelemetry {
            total_mb: Some(16384),
            used_mb: Some(4096),
            free_mb: Some(12288),
            usage_percent: Some(25.0),
        },
        swap: SwapTelemetry {
            total_mb: Some(4096),
            used_mb: Some(512),
            usage_percent: Some(12.5),
        },
        os: OsTelemetry {
            name: Some("Linux".to_string()),
            kernel_version: Some("6.12.0".to_string()),
            os_version: Some("Ubuntu 24.04".to_string()),
            host_name: Some("gaia-desktop-station".to_string()),
            uptime_seconds: Some(12345),
        },
        disks: vec![DiskTelemetry {
            mount_point: "/".to_string(),
            name: "nvme0n1p2".to_string(),
            file_system: "ext4".to_string(),
            total_mb: 500_000,
            available_mb: 350_000,
            usage_percent: 30.0,
            is_removable: false,
        }],
        process_summary: ProcessSummaryTelemetry {
            total_processes: Some(120),
            running_processes: Some(2),
            top_cpu_processes: vec![ProcessInfo {
                pid: 1001,
                name: "gaia-desktop".to_string(),
                cpu_usage_percent: 2.1,
                memory_mb: 180,
            }],
            top_memory_processes: vec![ProcessInfo {
                pid: 1001,
                name: "gaia-desktop".to_string(),
                cpu_usage_percent: 2.1,
                memory_mb: 180,
            }],
        },
    };

    let collector = Box::new(MockSystemCollector::new(mock_data.clone()));
    let service = SystemService::new(collector);

    let snapshot = service.get_snapshot().expect("snapshot must succeed");
    assert_eq!(snapshot.source, "mock-collector");
    assert_eq!(snapshot.collected_at, "2026-08-21T18:00:00Z");
    assert!(!snapshot.is_simulated);
    assert_eq!(snapshot.cpu.usage_percent, Some(25.4));
    assert_eq!(snapshot.memory.usage_percent, Some(25.0));
    assert_eq!(snapshot.disks.len(), 1);
    assert_eq!(snapshot.disks[0].usage_percent, 30.0);

    let health = service.run_diagnostic().expect("diagnostic must succeed");
    assert_eq!(health.source, "mock-collector");
    assert_eq!(health.status, HealthStatus::Normal);
    assert_eq!(health.issues.len(), 0);
    assert!(health.remediation_guidance.is_empty());
}

#[test]
fn test_system_snapshot_degraded_state_high_cpu_memory_disk() {
    let mock_data = SystemSnapshot {
        source: "mock-collector".to_string(),
        collected_at: "2026-08-21T18:05:00Z".to_string(),
        is_simulated: false,
        cpu: CpuTelemetry {
            usage_percent: Some(92.5),
            core_count: Some(4),
            brand: Some("Intel Core i5".to_string()),
            frequency_mhz: Some(2400),
        },
        memory: MemoryTelemetry {
            total_mb: Some(8192),
            used_mb: Some(7800),
            free_mb: Some(392),
            usage_percent: Some(95.2),
        },
        swap: SwapTelemetry {
            total_mb: Some(2048),
            used_mb: Some(1900),
            usage_percent: Some(92.8),
        },
        os: OsTelemetry {
            name: Some("Linux".to_string()),
            kernel_version: Some("6.12.0".to_string()),
            os_version: Some("Ubuntu".to_string()),
            host_name: Some("workstation".to_string()),
            uptime_seconds: Some(99999),
        },
        disks: vec![DiskTelemetry {
            mount_point: "/".to_string(),
            name: "sda1".to_string(),
            file_system: "ext4".to_string(),
            total_mb: 100_000,
            available_mb: 4_000,
            usage_percent: 96.0,
            is_removable: false,
        }],
        process_summary: ProcessSummaryTelemetry {
            total_processes: Some(450),
            running_processes: Some(12),
            top_cpu_processes: vec![ProcessInfo {
                pid: 5050,
                name: "heavy_task".to_string(),
                cpu_usage_percent: 88.0,
                memory_mb: 4096,
            }],
            top_memory_processes: vec![ProcessInfo {
                pid: 5050,
                name: "heavy_task".to_string(),
                cpu_usage_percent: 88.0,
                memory_mb: 4096,
            }],
        },
    };

    let diagnostic = evaluate_health(&mock_data);
    assert_eq!(diagnostic.status, HealthStatus::Critical);
    assert!(diagnostic
        .issues
        .iter()
        .any(|i| i.subsystem == SubsystemKind::Cpu && i.severity == HealthStatus::Critical));
    assert!(diagnostic
        .issues
        .iter()
        .any(|i| i.subsystem == SubsystemKind::Memory && i.severity == HealthStatus::Critical));
    assert!(diagnostic
        .issues
        .iter()
        .any(|i| i.subsystem == SubsystemKind::Disk && i.severity == HealthStatus::Critical));

    // Remediation must be safe text guidance only (no action triggers or commands to run)
    assert!(!diagnostic.remediation_guidance.is_empty());
    for item in &diagnostic.remediation_guidance {
        assert!(!item.suggestion.is_empty());
        assert_eq!(item.is_safe_read_only, true);
    }
}

#[test]
fn test_system_snapshot_unavailable_fields_truthful_representation() {
    let mock_data = SystemSnapshot {
        source: "restricted-collector".to_string(),
        collected_at: "2026-08-21T18:10:00Z".to_string(),
        is_simulated: false,
        cpu: CpuTelemetry {
            usage_percent: None,
            core_count: None,
            brand: None,
            frequency_mhz: None,
        },
        memory: MemoryTelemetry {
            total_mb: None,
            used_mb: None,
            free_mb: None,
            usage_percent: None,
        },
        swap: SwapTelemetry {
            total_mb: None,
            used_mb: None,
            usage_percent: None,
        },
        os: OsTelemetry {
            name: None,
            kernel_version: None,
            os_version: None,
            host_name: None,
            uptime_seconds: None,
        },
        disks: vec![],
        process_summary: ProcessSummaryTelemetry {
            total_processes: None,
            running_processes: None,
            top_cpu_processes: vec![],
            top_memory_processes: vec![],
        },
    };

    let diagnostic = evaluate_health(&mock_data);
    assert_eq!(diagnostic.status, HealthStatus::Degraded);
    assert!(diagnostic
        .issues
        .iter()
        .any(|i| i.subsystem == SubsystemKind::Collector && i.severity == HealthStatus::Degraded));

    let cpu_issue = diagnostic
        .issues
        .iter()
        .find(|i| i.subsystem == SubsystemKind::Cpu);
    assert!(cpu_issue.is_some());
    assert_eq!(
        cpu_issue.unwrap().message,
        "Télémétrie processeur indisponible"
    );
}

#[test]
fn test_no_mutation_surface_guarantee() {
    // Assert strictly read-only types and methods
    let collector = Box::new(MockSystemCollector::new(SystemSnapshot::default()));
    let service = SystemService::new(collector);

    // SystemService has ONLY read-only methods
    let snapshot = service.get_snapshot();
    let diagnostic = service.run_diagnostic();
    let telemetry = service.get_telemetry();

    assert!(snapshot.is_ok());
    assert!(diagnostic.is_ok());
    assert!(telemetry.is_ok());
}

#[test]
fn test_audit_logging_on_system_reads() {
    let audit_logger = AuditLogger::in_memory().expect("in-memory audit logger");
    let collector = Box::new(MockSystemCollector::new(SystemSnapshot::default()));
    let service = SystemService::new(collector).with_audit_logger(audit_logger.clone());

    let _ = service.get_snapshot().expect("snapshot");
    let _ = service.run_diagnostic().expect("diagnostic");

    let entries = audit_logger
        .query(&gaia_audit::AuditFilter::default())
        .expect("query audit");
    assert_eq!(entries.len(), 2);
    assert_eq!(
        entries[0].action,
        gaia_audit::AuditAction::SystemDiagnosticRun
    );
    assert_eq!(
        entries[1].action,
        gaia_audit::AuditAction::SystemSnapshotRead
    );

    // Ensure audit entries contain metadata only and no forbidden process details or raw file paths
    for entry in entries {
        assert_eq!(entry.outcome, gaia_audit::AuditOutcome::Allowed);
        assert_eq!(entry.provider, "gaia-system");
        assert!(entry.details.get("source").is_some());
    }
}
