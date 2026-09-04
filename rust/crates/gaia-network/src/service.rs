use crate::collector::{NetworkCollector, NetworkError};
use crate::evaluator::evaluate_network_health;
use crate::types::{AdapterState, ConnectivityKind, NetworkHealthDiagnostic, NetworkSnapshot};
use gaia_audit::{AuditAction, AuditEntry, AuditLogger, AuditOutcome, RedactedDetails};
use serde::{Deserialize, Serialize};
use std::sync::{Arc, Mutex};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct NetworkTelemetrySummary {
    pub interfaces_count: usize,
    pub active_interfaces_count: usize,
    pub primary_ip: Option<String>,
    pub connectivity: ConnectivityKind,
    pub wifi_state: AdapterState,
    pub bluetooth_state: AdapterState,
    pub total_rx_bytes: u64,
    pub total_tx_bytes: u64,
    pub is_simulated: bool,
    pub source: String,
}

#[derive(Clone)]
pub struct NetworkService {
    collector: Arc<Mutex<Box<dyn NetworkCollector>>>,
    audit_logger: Option<AuditLogger>,
}

impl NetworkService {
    pub fn new(collector: Box<dyn NetworkCollector>) -> Self {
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

    pub fn get_snapshot(&self) -> Result<NetworkSnapshot, NetworkError> {
        let mut collector = self
            .collector
            .lock()
            .map_err(|e| NetworkError::Lock(e.to_string()))?;
        let snapshot = collector.collect()?;

        if let Some(ref logger) = self.audit_logger {
            let mut details = RedactedDetails::new();
            details.insert_safe("source", &snapshot.source);
            details.insert_safe("action_type", "snapshot_read");
            details.insert_safe("interfaces_count", snapshot.interfaces.len().to_string());
            let entry = AuditEntry::new_now(
                None,
                "gaia-network",
                AuditAction::NetworkSnapshotRead,
                AuditOutcome::Allowed,
                None,
                details,
            );
            logger
                .record(&entry)
                .map_err(|e| NetworkError::Audit(e.to_string()))?;
        }

        Ok(snapshot)
    }

    pub fn run_diagnostic(&self) -> Result<NetworkHealthDiagnostic, NetworkError> {
        let snapshot = {
            let mut collector = self
                .collector
                .lock()
                .map_err(|e| NetworkError::Lock(e.to_string()))?;
            collector.collect()?
        };
        let diagnostic = evaluate_network_health(&snapshot);

        if let Some(ref logger) = self.audit_logger {
            let mut details = RedactedDetails::new();
            details.insert_safe("source", &diagnostic.source);
            details.insert_safe("status", format!("{:?}", diagnostic.status));
            details.insert_safe("issues_count", diagnostic.issues.len().to_string());
            let entry = AuditEntry::new_now(
                None,
                "gaia-network",
                AuditAction::NetworkDiagnosticRun,
                AuditOutcome::Allowed,
                None,
                details,
            );
            logger
                .record(&entry)
                .map_err(|e| NetworkError::Audit(e.to_string()))?;
        }

        Ok(diagnostic)
    }

    pub fn get_telemetry(&self) -> Result<NetworkTelemetrySummary, NetworkError> {
        let snapshot = {
            let mut collector = self
                .collector
                .lock()
                .map_err(|e| NetworkError::Lock(e.to_string()))?;
            collector.collect()?
        };

        let interfaces_count = snapshot.interfaces.len();
        let active_interfaces_count = snapshot.interfaces.iter().filter(|i| i.is_up).count();

        let primary_ip = snapshot
            .interfaces
            .iter()
            .find(|i| i.is_up && !i.is_loopback && !i.ips.is_empty())
            .and_then(|i| i.ips.first().cloned())
            .or_else(|| {
                snapshot
                    .interfaces
                    .iter()
                    .find(|i| !i.ips.is_empty())
                    .and_then(|i| i.ips.first().cloned())
            });

        let total_rx_bytes: u64 = snapshot.interfaces.iter().map(|i| i.received_bytes).sum();
        let total_tx_bytes: u64 = snapshot
            .interfaces
            .iter()
            .map(|i| i.transmitted_bytes)
            .sum();

        if let Some(ref logger) = self.audit_logger {
            let mut details = RedactedDetails::new();
            details.insert_safe("source", &snapshot.source);
            details.insert_safe("action_type", "telemetry_read");
            let entry = AuditEntry::new_now(
                None,
                "gaia-network",
                AuditAction::NetworkTelemetryRead,
                AuditOutcome::Allowed,
                None,
                details,
            );
            logger
                .record(&entry)
                .map_err(|e| NetworkError::Audit(e.to_string()))?;
        }

        Ok(NetworkTelemetrySummary {
            interfaces_count,
            active_interfaces_count,
            primary_ip,
            connectivity: snapshot.connectivity.status,
            wifi_state: snapshot.wifi.state,
            bluetooth_state: snapshot.bluetooth.state,
            total_rx_bytes,
            total_tx_bytes,
            is_simulated: snapshot.is_simulated,
            source: snapshot.source,
        })
    }
}
