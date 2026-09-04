use crate::types::{
    HealthDiagnostic, HealthIssue, HealthStatus, RemediationGuidance, SubsystemKind, SystemSnapshot,
};
use chrono::Utc;

pub fn evaluate_health(snapshot: &SystemSnapshot) -> HealthDiagnostic {
    let mut issues = Vec::new();
    let mut guidance = Vec::new();

    // Check CPU
    if let Some(cpu_usage) = snapshot.cpu.usage_percent {
        if cpu_usage >= 90.0 {
            issues.push(HealthIssue {
                subsystem: SubsystemKind::Cpu,
                severity: HealthStatus::Critical,
                message: format!("Charge processeur critique ({cpu_usage:.1}%)"),
                metric_value: Some(format!("{cpu_usage:.1}%")),
                threshold: Some(">= 90.0%".to_string()),
            });
            guidance.push(RemediationGuidance {
                subsystem: SubsystemKind::Cpu,
                suggestion: "Identifier les tâches gourmandes en arrière-plan et réduire la charge de calcul locale."
                    .to_string(),
                is_safe_read_only: true,
            });
        } else if cpu_usage >= 75.0 {
            issues.push(HealthIssue {
                subsystem: SubsystemKind::Cpu,
                severity: HealthStatus::Degraded,
                message: format!("Charge processeur élevée ({cpu_usage:.1}%)"),
                metric_value: Some(format!("{cpu_usage:.1}%")),
                threshold: Some(">= 75.0%".to_string()),
            });
            guidance.push(RemediationGuidance {
                subsystem: SubsystemKind::Cpu,
                suggestion: "Surveiller les processus actifs dans le tableau de bord.".to_string(),
                is_safe_read_only: true,
            });
        }
    } else {
        issues.push(HealthIssue {
            subsystem: SubsystemKind::Cpu,
            severity: HealthStatus::Degraded,
            message: "Télémétrie processeur indisponible".to_string(),
            metric_value: None,
            threshold: None,
        });
    }

    // Check Memory
    if let Some(mem_usage) = snapshot.memory.usage_percent {
        if mem_usage >= 90.0 {
            issues.push(HealthIssue {
                subsystem: SubsystemKind::Memory,
                severity: HealthStatus::Critical,
                message: format!("Saturation de la mémoire vive ({mem_usage:.1}%)"),
                metric_value: Some(format!("{mem_usage:.1}%")),
                threshold: Some(">= 90.0%".to_string()),
            });
            guidance.push(RemediationGuidance {
                subsystem: SubsystemKind::Memory,
                suggestion:
                    "Fermer les applications inutilisées pour libérer la mémoire vive locale."
                        .to_string(),
                is_safe_read_only: true,
            });
        } else if mem_usage >= 80.0 {
            issues.push(HealthIssue {
                subsystem: SubsystemKind::Memory,
                severity: HealthStatus::Degraded,
                message: format!("Consommation mémoire élevée ({mem_usage:.1}%)"),
                metric_value: Some(format!("{mem_usage:.1}%")),
                threshold: Some(">= 80.0%".to_string()),
            });
            guidance.push(RemediationGuidance {
                subsystem: SubsystemKind::Memory,
                suggestion: "Vérifier la consommation des modules locaux dans l'inspecteur."
                    .to_string(),
                is_safe_read_only: true,
            });
        }
    } else {
        issues.push(HealthIssue {
            subsystem: SubsystemKind::Memory,
            severity: HealthStatus::Degraded,
            message: "Télémétrie mémoire indisponible".to_string(),
            metric_value: None,
            threshold: None,
        });
    }

    // Check Disks
    if snapshot.disks.is_empty() {
        issues.push(HealthIssue {
            subsystem: SubsystemKind::Disk,
            severity: HealthStatus::Degraded,
            message: "Aucun disque détecté ou télémétrie stockage indisponible".to_string(),
            metric_value: None,
            threshold: None,
        });
    } else {
        for disk in &snapshot.disks {
            if disk.usage_percent >= 95.0 {
                issues.push(HealthIssue {
                    subsystem: SubsystemKind::Disk,
                    severity: HealthStatus::Critical,
                    message: format!(
                        "Espace disque critique sur {} ({:.1}%)",
                        disk.mount_point, disk.usage_percent
                    ),
                    metric_value: Some(format!("{:.1}%", disk.usage_percent)),
                    threshold: Some(">= 95.0%".to_string()),
                });
                guidance.push(RemediationGuidance {
                    subsystem: SubsystemKind::Disk,
                    suggestion: format!(
                        "Nettoyer manuellement les fichiers temporaires sur la partition {}.",
                        disk.mount_point
                    ),
                    is_safe_read_only: true,
                });
            } else if disk.usage_percent >= 85.0 {
                issues.push(HealthIssue {
                    subsystem: SubsystemKind::Disk,
                    severity: HealthStatus::Degraded,
                    message: format!(
                        "Espace disque restreint sur {} ({:.1}%)",
                        disk.mount_point, disk.usage_percent
                    ),
                    metric_value: Some(format!("{:.1}%", disk.usage_percent)),
                    threshold: Some(">= 85.0%".to_string()),
                });
            }
        }
    }

    // Check Collector completeness
    let has_missing_os = snapshot.os.name.is_none() && snapshot.os.uptime_seconds.is_none();
    let has_missing_cpu = snapshot.cpu.usage_percent.is_none();
    let has_missing_mem = snapshot.memory.usage_percent.is_none();

    if has_missing_os && has_missing_cpu && has_missing_mem {
        issues.push(HealthIssue {
            subsystem: SubsystemKind::Collector,
            severity: HealthStatus::Degraded,
            message: "Collecteur en mode restreint ou données télémétriques partielles".to_string(),
            metric_value: None,
            threshold: None,
        });
        guidance.push(RemediationGuidance {
            subsystem: SubsystemKind::Collector,
            suggestion: "Vérifier les permissions d'accès au système hôte.".to_string(),
            is_safe_read_only: true,
        });
    }

    // Overall Status
    let overall_status = if issues.iter().any(|i| i.severity == HealthStatus::Critical) {
        HealthStatus::Critical
    } else if issues.iter().any(|i| i.severity == HealthStatus::Degraded) {
        HealthStatus::Degraded
    } else {
        HealthStatus::Normal
    };

    HealthDiagnostic {
        source: snapshot.source.clone(),
        evaluated_at: Utc::now().to_rfc3339(),
        status: overall_status,
        issues,
        remediation_guidance: guidance,
        snapshot: snapshot.clone(),
    }
}
