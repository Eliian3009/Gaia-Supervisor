use crate::collector::{SystemCollector, SystemError};
use crate::evaluator::evaluate_health;
use crate::types::{HealthDiagnostic, SystemSnapshot};
use gaia_audit::{AuditAction, AuditEntry, AuditLogger, AuditOutcome, RedactedDetails};
use serde::{Deserialize, Serialize};
use std::sync::{Arc, Mutex};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SystemTelemetrySummary {
    pub cpu_usage_percent: f32,
    pub used_memory_mb: u64,
    pub total_memory_mb: u64,
    pub memory_usage_percent: f32,
    pub host_name: String,
    pub os_name: String,
    pub uptime_seconds: u64,
    pub is_simulated: bool,
    pub source: String,
}

#[derive(Clone)]
pub struct SystemService {
    collector: Arc<Mutex<Box<dyn SystemCollector>>>,
    audit_logger: Option<AuditLogger>,
}

impl SystemService {
    pub fn new(collector: Box<dyn SystemCollector>) -> Self {
        Self {
            collector: Arc::new(Mutex::new(collector)),
            audit_logger: None,
        }
    }

    pub fn with_audit_logger(mut self, audit_logger: AuditLogger) -> Self {
        self.audit_logger = Some(audit_logger);
        self
    }

    pub fn set_audit_logger(&mut self, audit_logger: AuditLogger) {
        self.audit_logger = Some(audit_logger);
    }

    pub fn get_snapshot(&self) -> Result<SystemSnapshot, SystemError> {
        let mut collector = self
            .collector
            .lock()
            .map_err(|e| SystemError::Lock(e.to_string()))?;
        let snapshot = collector.collect()?;

        if let Some(ref logger) = self.audit_logger {
            let mut details = RedactedDetails::new();
            details.insert_safe("source", &snapshot.source);
            details.insert_safe("action_type", "snapshot_read");
            let entry = AuditEntry::new_now(
                None,
                "gaia-system",
                AuditAction::SystemSnapshotRead,
                AuditOutcome::Allowed,
                None,
                details,
            );
            logger
                .record(&entry)
                .map_err(|e| SystemError::Audit(e.to_string()))?;
        }

        Ok(snapshot)
    }

    pub fn run_diagnostic(&self) -> Result<HealthDiagnostic, SystemError> {
        let snapshot = {
            let mut collector = self
                .collector
                .lock()
                .map_err(|e| SystemError::Lock(e.to_string()))?;
            collector.collect()?
        };
        let diagnostic = evaluate_health(&snapshot);

        if let Some(ref logger) = self.audit_logger {
            let mut details = RedactedDetails::new();
            details.insert_safe("source", &diagnostic.source);
            details.insert_safe("status", format!("{:?}", diagnostic.status));
            details.insert_safe("issues_count", diagnostic.issues.len().to_string());
            let entry = AuditEntry::new_now(
                None,
                "gaia-system",
                AuditAction::SystemDiagnosticRun,
                AuditOutcome::Allowed,
                None,
                details,
            );
            logger
                .record(&entry)
                .map_err(|e| SystemError::Audit(e.to_string()))?;
        }

        Ok(diagnostic)
    }

    pub fn get_telemetry(&self) -> Result<SystemTelemetrySummary, SystemError> {
        let snapshot = {
            let mut collector = self
                .collector
                .lock()
                .map_err(|e| SystemError::Lock(e.to_string()))?;
            collector.collect()?
        };
        let cpu_usage = snapshot.cpu.usage_percent.unwrap_or(0.0);
        let used_mem = snapshot.memory.used_mb.unwrap_or(0);
        let total_mem = snapshot.memory.total_mb.unwrap_or(0);
        let mem_usage = snapshot.memory.usage_percent.unwrap_or(0.0);
        let host_name = snapshot
            .os
            .host_name
            .unwrap_or_else(|| "localhost".to_string());
        let os_name = snapshot.os.name.unwrap_or_else(|| "Gaia-OS".to_string());
        let uptime_seconds = snapshot.os.uptime_seconds.unwrap_or(0);

        if let Some(ref logger) = self.audit_logger {
            let mut details = RedactedDetails::new();
            details.insert_safe("source", &snapshot.source);
            details.insert_safe("action_type", "telemetry_read");
            let entry = AuditEntry::new_now(
                None,
                "gaia-system",
                AuditAction::SystemTelemetryRead,
                AuditOutcome::Allowed,
                None,
                details,
            );
            logger
                .record(&entry)
                .map_err(|e| SystemError::Audit(e.to_string()))?;
        }

        Ok(SystemTelemetrySummary {
            cpu_usage_percent: cpu_usage,
            used_memory_mb: used_mem,
            total_memory_mb: total_mem,
            memory_usage_percent: mem_usage,
            host_name,
            os_name,
            uptime_seconds,
            is_simulated: snapshot.is_simulated,
            source: snapshot.source,
        })
    }
}
