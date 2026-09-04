use crate::types::{
    AdapterState, ConnectivityKind, NetworkHealthDiagnostic, NetworkHealthIssue,
    NetworkHealthStatus, NetworkRemediationGuidance, NetworkSnapshot, NetworkSubsystemKind,
};
use chrono::Utc;

pub fn evaluate_network_health(snapshot: &NetworkSnapshot) -> NetworkHealthDiagnostic {
    let mut issues = Vec::new();
    let mut guidance = Vec::new();

    // 1. Check Connectivity
    match snapshot.connectivity.status {
        ConnectivityKind::Offline => {
            issues.push(NetworkHealthIssue {
                subsystem: NetworkSubsystemKind::Connectivity,
                severity: NetworkHealthStatus::Critical,
                message: "Aucune connectivité réseau active détectée".to_string(),
                metric_value: Some("Offline".to_string()),
                threshold: Some("Online / LocalOnly requis".to_string()),
            });
            guidance.push(NetworkRemediationGuidance {
                subsystem: NetworkSubsystemKind::Connectivity,
                suggestion: "Vérifier le branchement du câble Ethernet ou la disponibilité de la passerelle locale.".to_string(),
                is_safe_read_only: true,
            });
        }
        ConnectivityKind::LocalOnly => {
            issues.push(NetworkHealthIssue {
                subsystem: NetworkSubsystemKind::Connectivity,
                severity: NetworkHealthStatus::Degraded,
                message: "Connectivité réseau restreinte au réseau local".to_string(),
                metric_value: Some("LocalOnly".to_string()),
                threshold: Some("Online recommandé pour les liaisons sortantes".to_string()),
            });
            guidance.push(NetworkRemediationGuidance {
                subsystem: NetworkSubsystemKind::Connectivity,
                suggestion: "Vérifier la configuration de la passerelle réseau par défaut."
                    .to_string(),
                is_safe_read_only: true,
            });
        }
        ConnectivityKind::Unknown => {
            issues.push(NetworkHealthIssue {
                subsystem: NetworkSubsystemKind::Collector,
                severity: NetworkHealthStatus::Degraded,
                message: "État de connectivité non déterminé par le collecteur".to_string(),
                metric_value: None,
                threshold: None,
            });
        }
        ConnectivityKind::Online => {}
    }

    // 2. Check Interfaces
    if snapshot.interfaces.is_empty() {
        issues.push(NetworkHealthIssue {
            subsystem: NetworkSubsystemKind::Interface,
            severity: NetworkHealthStatus::Degraded,
            message: "Aucune interface réseau déclarée sur le système".to_string(),
            metric_value: Some("0".to_string()),
            threshold: Some(">= 1 requis".to_string()),
        });
        guidance.push(NetworkRemediationGuidance {
            subsystem: NetworkSubsystemKind::Interface,
            suggestion:
                "Vérifier les pilotes réseau ou les permissions de détection matérielle de l'hôte."
                    .to_string(),
            is_safe_read_only: true,
        });
    } else {
        let active_count = snapshot
            .interfaces
            .iter()
            .filter(|i| i.is_up && !i.is_loopback)
            .count();
        if active_count == 0 {
            issues.push(NetworkHealthIssue {
                subsystem: NetworkSubsystemKind::Interface,
                severity: NetworkHealthStatus::Degraded,
                message: "Aucune interface réseau physique ou active (hors boucle locale)"
                    .to_string(),
                metric_value: Some("0 actives".to_string()),
                threshold: Some(">= 1 interface active".to_string()),
            });
            guidance.push(NetworkRemediationGuidance {
                subsystem: NetworkSubsystemKind::Interface,
                suggestion: "Activer une interface réseau physique (Ethernet ou Wi-Fi) dans les paramètres du système hôte.".to_string(),
                is_safe_read_only: true,
            });
        }

        // Check for high interface errors
        for iface in &snapshot.interfaces {
            if iface.errors_on_receive > 0 || iface.errors_on_transmit > 0 {
                issues.push(NetworkHealthIssue {
                    subsystem: NetworkSubsystemKind::Interface,
                    severity: NetworkHealthStatus::Degraded,
                    message: format!(
                        "Erreurs de paquets détectées sur {} (RX: {}, TX: {})",
                        iface.name, iface.errors_on_receive, iface.errors_on_transmit
                    ),
                    metric_value: Some(format!(
                        "RX:{}/TX:{}",
                        iface.errors_on_receive, iface.errors_on_transmit
                    )),
                    threshold: Some("0 erreurs attendues".to_string()),
                });
            }
        }
    }

    // 3. Check DNS
    if (matches!(snapshot.connectivity.status, ConnectivityKind::Online)
        || matches!(snapshot.connectivity.status, ConnectivityKind::Offline))
        && snapshot.connectivity.dns_servers.is_empty()
    {
        issues.push(NetworkHealthIssue {
            subsystem: NetworkSubsystemKind::Dns,
            severity: NetworkHealthStatus::Degraded,
            message: "Aucun serveur DNS configuré ou résolu".to_string(),
            metric_value: Some("0".to_string()),
            threshold: Some(">= 1 serveur DNS".to_string()),
        });
        guidance.push(NetworkRemediationGuidance {
            subsystem: NetworkSubsystemKind::Dns,
            suggestion:
                "Vérifier la configuration du résolveur DNS dans les paramètres réseau de l'hôte."
                    .to_string(),
            is_safe_read_only: true,
        });
    }

    // 4. Check Wi-Fi & Bluetooth state without simulating fake failures
    if matches!(snapshot.wifi.state, AdapterState::Disabled) {
        issues.push(NetworkHealthIssue {
            subsystem: NetworkSubsystemKind::Wifi,
            severity: NetworkHealthStatus::Degraded,
            message: "Adaptateur Wi-Fi désactivé matériellement ou logiciellement".to_string(),
            metric_value: Some("Disabled".to_string()),
            threshold: None,
        });
    }

    // Overall Status
    let overall_status = if issues
        .iter()
        .any(|i| i.severity == NetworkHealthStatus::Critical)
    {
        NetworkHealthStatus::Critical
    } else if issues
        .iter()
        .any(|i| i.severity == NetworkHealthStatus::Degraded)
    {
        NetworkHealthStatus::Degraded
    } else {
        NetworkHealthStatus::Normal
    };

    NetworkHealthDiagnostic {
        source: snapshot.source.clone(),
        evaluated_at: Utc::now().to_rfc3339(),
        status: overall_status,
        issues,
        remediation_guidance: guidance,
        snapshot: snapshot.clone(),
    }
}
