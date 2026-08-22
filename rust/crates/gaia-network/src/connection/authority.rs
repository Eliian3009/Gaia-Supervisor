use chrono::{DateTime, Utc};
use gaia_audit::{AuditAction, AuditEntry, AuditLogger, AuditOutcome, RedactedDetails};
use rand::RngCore;
use std::collections::HashMap;
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};
use thiserror::Error;

use super::digest::compute_action_digest;
use super::types::{
    NetworkConnectionAction, NetworkConnectionDecision, NetworkConnectionDraft,
    NetworkConnectionDraftRequest, NetworkConnectionTarget,
};

#[derive(Debug, Error)]
pub enum ConnectionAuthorityError {
    #[error("Token not found or already consumed")]
    TokenNotFoundOrConsumed,
    #[error("Token has expired")]
    TokenExpired,
    #[error("Action mismatch: expected {expected}, got {actual}")]
    ActionMismatch { expected: String, actual: String },
    #[error("Target mismatch: expected {expected}, got {actual}")]
    TargetMismatch { expected: String, actual: String },
    #[error("Action digest mismatch: expected {expected}, got {actual}")]
    DigestMismatch { expected: String, actual: String },
    #[error("Action not confirmable")]
    NotConfirmable,
    #[error("Audit error: {0}")]
    Audit(String),
    #[error("Lock error: {0}")]
    Lock(String),
}

#[derive(Debug, Clone)]
struct StoredConnectionToken {
    token: String,
    action: NetworkConnectionAction,
    target: NetworkConnectionTarget,
    action_digest: String,
    description: String,
    created_at_instant: Instant,
    created_at: DateTime<Utc>,
    expires_at: DateTime<Utc>,
    ttl: Duration,
}

#[derive(Clone)]
pub struct NetworkConnectionAuthority {
    tokens: Arc<Mutex<HashMap<String, StoredConnectionToken>>>,
    default_ttl: Duration,
    audit_logger: Option<AuditLogger>,
}

impl NetworkConnectionAuthority {
    pub fn new(default_ttl: Duration) -> Self {
        Self {
            tokens: Arc::new(Mutex::new(HashMap::new())),
            default_ttl,
            audit_logger: None,
        }
    }

    pub fn with_audit_logger(mut self, logger: AuditLogger) -> Self {
        self.audit_logger = Some(logger);
        self
    }

    fn generate_secure_token() -> String {
        let mut bytes = [0u8; 32];
        rand::thread_rng().fill_bytes(&mut bytes);
        let hex: String = bytes.iter().map(|b| format!("{b:02x}")).collect();
        format!("nettrust0_{hex}")
    }

    pub fn issue_draft(
        &self,
        req: NetworkConnectionDraftRequest,
        description: String,
    ) -> Result<NetworkConnectionDraft, ConnectionAuthorityError> {
        let expected_digest = compute_action_digest(&req.action, &req.target);
        if expected_digest != req.action_digest {
            return Err(ConnectionAuthorityError::DigestMismatch {
                expected: expected_digest,
                actual: req.action_digest,
            });
        }

        let token = Self::generate_secure_token();
        let now = Utc::now();
        let expires_at = now
            + chrono::Duration::from_std(self.default_ttl)
                .unwrap_or_else(|_| chrono::Duration::seconds(60));

        let stored = StoredConnectionToken {
            token: token.clone(),
            action: req.action,
            target: req.target.clone(),
            action_digest: req.action_digest.clone(),
            description: description.clone(),
            created_at_instant: Instant::now(),
            created_at: now,
            expires_at,
            ttl: self.default_ttl,
        };

        {
            let mut map = self
                .tokens
                .lock()
                .map_err(|e| ConnectionAuthorityError::Lock(e.to_string()))?;
            map.retain(|_, v| v.created_at_instant.elapsed() <= v.ttl);
            map.insert(token.clone(), stored);
        }

        if let Some(ref logger) = self.audit_logger {
            let mut details = RedactedDetails::new();
            details.insert_safe("action", req.action.as_str());
            details.insert_safe("target_id", &req.target.target_id);
            details.insert_safe("target_kind", req.target.target_kind.as_str());
            let entry = AuditEntry::new_now(
                None,
                "gaia-network",
                AuditAction::NetworkConnectionDraftIssued,
                AuditOutcome::Pending,
                Some(req.action_digest.clone()),
                details,
            );
            logger
                .record(&entry)
                .map_err(|e| ConnectionAuthorityError::Audit(e.to_string()))?;
        }

        Ok(NetworkConnectionDraft {
            token,
            action: req.action,
            target: req.target,
            action_digest: req.action_digest,
            description,
            created_at: now.to_rfc3339(),
            expires_at: expires_at.to_rfc3339(),
        })
    }

    pub fn confirm_token(
        &self,
        decision: &NetworkConnectionDecision,
    ) -> Result<NetworkConnectionDraft, ConnectionAuthorityError> {
        let stored = {
            let mut map = self
                .tokens
                .lock()
                .map_err(|e| ConnectionAuthorityError::Lock(e.to_string()))?;
            map.remove(&decision.token)
        };

        let stored = match stored {
            Some(s) => s,
            None => {
                if let Some(ref logger) = self.audit_logger {
                    let entry = AuditEntry::new_now(
                        None,
                        "gaia-network",
                        AuditAction::NetworkConnectionTokenReplayRejected,
                        AuditOutcome::Denied,
                        Some(decision.action_digest.clone()),
                        RedactedDetails::new().with_field("reason", "token_not_found_or_consumed"),
                    );
                    logger
                        .record(&entry)
                        .map_err(|e| ConnectionAuthorityError::Audit(e.to_string()))?;
                }
                return Err(ConnectionAuthorityError::TokenNotFoundOrConsumed);
            }
        };

        if stored.created_at_instant.elapsed() > stored.ttl {
            if let Some(ref logger) = self.audit_logger {
                let entry = AuditEntry::new_now(
                    None,
                    "gaia-network",
                    AuditAction::NetworkConnectionTokenExpired,
                    AuditOutcome::Denied,
                    Some(stored.action_digest.clone()),
                    RedactedDetails::new().with_field("reason", "token_expired"),
                );
                logger
                    .record(&entry)
                    .map_err(|e| ConnectionAuthorityError::Audit(e.to_string()))?;
            }
            return Err(ConnectionAuthorityError::TokenExpired);
        }

        if stored.action != decision.action {
            if let Some(ref logger) = self.audit_logger {
                let entry = AuditEntry::new_now(
                    None,
                    "gaia-network",
                    AuditAction::NetworkConnectionActionMismatchRejected,
                    AuditOutcome::Denied,
                    Some(decision.action_digest.clone()),
                    RedactedDetails::new()
                        .with_field("expected_action", stored.action.as_str())
                        .with_field("actual_action", decision.action.as_str()),
                );
                logger
                    .record(&entry)
                    .map_err(|e| ConnectionAuthorityError::Audit(e.to_string()))?;
            }
            return Err(ConnectionAuthorityError::ActionMismatch {
                expected: stored.action.as_str().to_string(),
                actual: decision.action.as_str().to_string(),
            });
        }

        if stored.target.target_id != decision.target.target_id {
            if let Some(ref logger) = self.audit_logger {
                let entry = AuditEntry::new_now(
                    None,
                    "gaia-network",
                    AuditAction::NetworkConnectionTargetMismatchRejected,
                    AuditOutcome::Denied,
                    Some(decision.action_digest.clone()),
                    RedactedDetails::new()
                        .with_field("expected_target", &stored.target.target_id)
                        .with_field("actual_target", &decision.target.target_id),
                );
                logger
                    .record(&entry)
                    .map_err(|e| ConnectionAuthorityError::Audit(e.to_string()))?;
            }
            return Err(ConnectionAuthorityError::TargetMismatch {
                expected: stored.target.target_id,
                actual: decision.target.target_id.clone(),
            });
        }

        if stored.action_digest != decision.action_digest {
            if let Some(ref logger) = self.audit_logger {
                let entry = AuditEntry::new_now(
                    None,
                    "gaia-network",
                    AuditAction::NetworkConnectionActionMismatchRejected,
                    AuditOutcome::Denied,
                    Some(decision.action_digest.clone()),
                    RedactedDetails::new().with_field("reason", "digest_mismatch"),
                );
                logger
                    .record(&entry)
                    .map_err(|e| ConnectionAuthorityError::Audit(e.to_string()))?;
            }
            return Err(ConnectionAuthorityError::DigestMismatch {
                expected: stored.action_digest,
                actual: decision.action_digest.clone(),
            });
        }

        if let Some(ref logger) = self.audit_logger {
            let entry = AuditEntry::new_now(
                None,
                "gaia-network",
                AuditAction::NetworkConnectionConfirmed,
                AuditOutcome::Allowed,
                Some(stored.action_digest.clone()),
                RedactedDetails::new().with_field("status", "confirmed_valid"),
            );
            logger
                .record(&entry)
                .map_err(|e| ConnectionAuthorityError::Audit(e.to_string()))?;
        }

        Ok(NetworkConnectionDraft {
            token: stored.token,
            action: stored.action,
            target: stored.target,
            action_digest: stored.action_digest,
            description: stored.description,
            created_at: stored.created_at.to_rfc3339(),
            expires_at: stored.expires_at.to_rfc3339(),
        })
    }

    pub fn deny_token(&self, token: &str) -> Result<(), ConnectionAuthorityError> {
        let stored = {
            let mut map = self
                .tokens
                .lock()
                .map_err(|e| ConnectionAuthorityError::Lock(e.to_string()))?;
            map.remove(token)
        };

        if let Some(stored) = stored {
            if let Some(ref logger) = self.audit_logger {
                let entry = AuditEntry::new_now(
                    None,
                    "gaia-network",
                    AuditAction::NetworkConnectionDenied,
                    AuditOutcome::Denied,
                    Some(stored.action_digest),
                    RedactedDetails::new().with_field("reason", "user_denied"),
                );
                logger
                    .record(&entry)
                    .map_err(|e| ConnectionAuthorityError::Audit(e.to_string()))?;
            }
        }

        Ok(())
    }

    #[allow(dead_code)]
    pub fn force_expire_token(&self, token: &str) {
        if let Ok(mut map) = self.tokens.lock() {
            if let Some(stored) = map.get_mut(token) {
                stored.ttl = Duration::from_secs(0);
                stored.created_at_instant = Instant::now() - Duration::from_secs(120);
            }
        }
    }
}
