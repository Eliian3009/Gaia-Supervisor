use gaia_audit::{AuditAction, AuditEntry, AuditLogger, AuditOutcome, RedactedDetails};
use std::sync::{Arc, Mutex};
use std::time::Duration;
use thiserror::Error;

use super::adapter::{AdapterError, NetworkConnectionAdapter};
use super::authority::{ConnectionAuthorityError, NetworkConnectionAuthority};
use super::digest::compute_action_digest;
use super::types::{
    NetworkConnectionAction, NetworkConnectionCapabilities, NetworkConnectionDecision,
    NetworkConnectionDraft, NetworkConnectionDraftRequest, NetworkConnectionPreview,
    NetworkConnectionResult, NetworkConnectionTarget,
};

#[derive(Debug, Error)]
pub enum ConnectionServiceError {
    #[error("Adapter error: {0}")]
    Adapter(#[from] AdapterError),
    #[error("Authority error: {0}")]
    Authority(#[from] ConnectionAuthorityError),
    #[error("Audit error: {0}")]
    Audit(String),
    #[error("Lock error: {0}")]
    Lock(String),
    #[error("Action not supported on this platform")]
    Unsupported,
    #[error("Action not confirmable: {0}")]
    NotConfirmable(String),
}

#[derive(Clone)]
pub struct NetworkConnectionService {
    adapter: Arc<Mutex<Box<dyn NetworkConnectionAdapter>>>,
    authority: NetworkConnectionAuthority,
    audit_logger: Option<AuditLogger>,
}

impl NetworkConnectionService {
    pub fn new(adapter: Box<dyn NetworkConnectionAdapter>) -> Self {
        Self {
            adapter: Arc::new(Mutex::new(adapter)),
            authority: NetworkConnectionAuthority::new(Duration::from_secs(60)),
            audit_logger: None,
        }
    }

    pub fn with_audit_logger(mut self, audit_logger: AuditLogger) -> Self {
        self.audit_logger = Some(audit_logger.clone());
        self.authority = NetworkConnectionAuthority::new(Duration::from_secs(60))
            .with_audit_logger(audit_logger);
        self
    }

    pub fn get_capabilities(
        &self,
    ) -> Result<NetworkConnectionCapabilities, ConnectionServiceError> {
        let adapter = self
            .adapter
            .lock()
            .map_err(|e| ConnectionServiceError::Lock(e.to_string()))?;
        Ok(adapter.get_capabilities())
    }

    pub fn preview_action(
        &self,
        action: NetworkConnectionAction,
        target: NetworkConnectionTarget,
    ) -> Result<NetworkConnectionPreview, ConnectionServiceError> {
        let adapter = self
            .adapter
            .lock()
            .map_err(|e| ConnectionServiceError::Lock(e.to_string()))?;

        let is_supported = adapter.is_action_supported(action);
        let permission = adapter.check_permission(action, &target);
        let description = adapter.preview_description(action, &target);
        let action_digest = compute_action_digest(&action, &target);

        let credential_ref = adapter.credential_reference(action, &target).or_else(|| {
            if action == NetworkConnectionAction::WifiConnect {
                Some(super::types::CredentialStoreReference {
                    store_id: "gaia-network-wifi".to_string(),
                    key_id: format!("wifi:{}", target.target_id),
                })
            } else {
                None
            }
        });

        let is_confirmable = is_supported && permission.granted;
        let risk_summary = if is_confirmable {
            "Opération réseau locale nécessitant confirmation Trust=0 explicite".to_string()
        } else if !is_supported {
            "Action non supportée sur cette plateforme".to_string()
        } else {
            "Permissions système insuffisantes pour cette action".to_string()
        };

        let preview = NetworkConnectionPreview {
            action,
            target: target.clone(),
            description,
            action_digest,
            is_supported,
            permission_granted: permission.granted,
            permission_detail: permission.detail,
            is_confirmable,
            credential_ref,
            risk_summary,
        };

        if let Some(ref logger) = self.audit_logger {
            let mut details = RedactedDetails::new();
            details.insert_safe("action", action.as_str());
            details.insert_safe("target_id", &target.target_id);
            details.insert_safe("is_supported", is_supported.to_string());
            details.insert_safe("permission_granted", permission.granted.to_string());
            if let Some(ref cred) = preview.credential_ref {
                details.insert_safe("credential_store", &cred.store_id);
                details.insert_safe("credential_key_id", &cred.key_id);
            }

            let audit_action = if !is_supported {
                AuditAction::NetworkConnectionUnsupported
            } else if !permission.granted {
                AuditAction::NetworkConnectionPermissionDenied
            } else {
                AuditAction::NetworkConnectionPreview
            };

            let outcome = if is_confirmable {
                AuditOutcome::Allowed
            } else {
                AuditOutcome::Denied
            };

            let entry = AuditEntry::new_now(
                None,
                "gaia-network",
                audit_action,
                outcome,
                Some(preview.action_digest.clone()),
                details,
            );
            logger
                .record(&entry)
                .map_err(|e| ConnectionServiceError::Audit(e.to_string()))?;
        }

        Ok(preview)
    }

    pub fn request_draft(
        &self,
        req: NetworkConnectionDraftRequest,
    ) -> Result<NetworkConnectionDraft, ConnectionServiceError> {
        let adapter = self
            .adapter
            .lock()
            .map_err(|e| ConnectionServiceError::Lock(e.to_string()))?;

        if !adapter.is_action_supported(req.action) {
            self.audit_denied("unsupported_action", &req)?;
            return Err(ConnectionServiceError::Unsupported);
        }

        let permission = adapter.check_permission(req.action, &req.target);
        if !permission.granted {
            self.audit_denied("permission_denied", &req)?;
            return Err(ConnectionServiceError::NotConfirmable(
                permission
                    .detail
                    .unwrap_or_else(|| "Permission refusée".to_string()),
            ));
        }

        let description = adapter.preview_description(req.action, &req.target);
        drop(adapter);

        self.authority
            .issue_draft(req, description)
            .map_err(ConnectionServiceError::from)
    }

    pub fn confirm_and_execute(
        &self,
        decision: NetworkConnectionDecision,
    ) -> Result<NetworkConnectionResult, ConnectionServiceError> {
        if !decision.confirmed {
            self.authority.deny_token(&decision.token)?;
            return Ok(NetworkConnectionResult {
                success: false,
                action: decision.action,
                target: decision.target,
                message: "Opération refusée par l'utilisateur".to_string(),
                audit_outcome: "denied".to_string(),
            });
        }

        let _draft = self.authority.confirm_token(&decision)?;

        let adapter = self
            .adapter
            .lock()
            .map_err(|e| ConnectionServiceError::Lock(e.to_string()))?;

        match adapter.execute(decision.action, &decision.target) {
            Ok(()) => {
                if let Some(ref logger) = self.audit_logger {
                    let mut details = RedactedDetails::new();
                    details.insert_safe("action", decision.action.as_str());
                    details.insert_safe("target_id", &decision.target.target_id);
                    details.insert_safe("status", "executed");
                    let entry = AuditEntry::new_now(
                        None,
                        "gaia-network",
                        AuditAction::NetworkConnectionExecuted,
                        AuditOutcome::Allowed,
                        Some(decision.action_digest.clone()),
                        details,
                    );
                    logger
                        .record(&entry)
                        .map_err(|e| ConnectionServiceError::Audit(e.to_string()))?;
                }

                Ok(NetworkConnectionResult {
                    success: true,
                    action: decision.action,
                    target: decision.target,
                    message: "Opération réseau exécutée avec succès".to_string(),
                    audit_outcome: "allowed".to_string(),
                })
            }
            Err(e) => {
                if let Some(ref logger) = self.audit_logger {
                    let mut details = RedactedDetails::new();
                    details.insert_safe("action", decision.action.as_str());
                    details.insert_safe("target_id", &decision.target.target_id);
                    details.insert_safe("error", &e.to_string());
                    let entry = AuditEntry::new_now(
                        None,
                        "gaia-network",
                        AuditAction::NetworkConnectionDenied,
                        AuditOutcome::Failed,
                        Some(decision.action_digest),
                        details,
                    );
                    logger
                        .record(&entry)
                        .map_err(|e| ConnectionServiceError::Audit(e.to_string()))?;
                }
                Err(ConnectionServiceError::Adapter(e))
            }
        }
    }

    fn audit_denied(
        &self,
        reason: &str,
        req: &NetworkConnectionDraftRequest,
    ) -> Result<(), ConnectionServiceError> {
        if let Some(ref logger) = self.audit_logger {
            let entry = AuditEntry::new_now(
                None,
                "gaia-network",
                AuditAction::NetworkConnectionDenied,
                AuditOutcome::Denied,
                Some(req.action_digest.clone()),
                RedactedDetails::new().with_field("reason", reason),
            );
            logger
                .record(&entry)
                .map_err(|e| ConnectionServiceError::Audit(e.to_string()))?;
        }
        Ok(())
    }

    pub fn force_expire_token(&self, token: &str) {
        self.authority.force_expire_token(token);
    }
}

pub fn create_platform_connection_adapter() -> Box<dyn NetworkConnectionAdapter> {
    #[cfg(target_os = "linux")]
    {
        Box::new(super::linux_adapter::LinuxNetworkConnectionAdapter::detect())
    }
    #[cfg(target_os = "windows")]
    {
        Box::new(super::windows_adapter::WindowsNetworkConnectionAdapter::detect())
    }
    #[cfg(not(any(target_os = "linux", target_os = "windows")))]
    {
        // Unknown platform: fail closed with the inert adapter semantics.
        Box::new(super::mock_adapter::MockNetworkConnectionAdapter::new(
            super::mock_adapter::MockAdapterConfig::unsupported_platform(),
        ))
    }
}
