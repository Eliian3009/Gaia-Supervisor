use chrono::{DateTime, Utc};
use gaia_audit::{AuditAction, AuditEntry, AuditLogger, AuditOutcome, RedactedDetails};
use gaia_core::providers::ProviderKind;
use rand::RngCore;
use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::str::FromStr;
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};
use thiserror::Error;

#[derive(Debug, Error)]
pub enum TrustError {
    #[error("Token not found or already consumed")]
    TokenNotFoundOrConsumed,
    #[error("Token has expired")]
    TokenExpired,
    #[error("Provider mismatch: expected {expected}, got {actual}")]
    ProviderMismatch { expected: String, actual: String },
    #[error("Conversation mismatch: expected {expected}, got {actual}")]
    ConversationMismatch { expected: String, actual: String },
    #[error("Message digest mismatch: expected {expected}, got {actual}")]
    DigestMismatch { expected: String, actual: String },
    #[error("Invalid provider: {0}")]
    InvalidProvider(String),
    #[error("Audit error: {0}")]
    Audit(String),
    #[error("Lock error: {0}")]
    Lock(String),
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ConfirmationDraftRequest {
    pub conversation_id: String,
    pub provider: String,
    pub message_digest: String,
    pub description: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ConfirmationDraft {
    pub token: String,
    pub conversation_id: String,
    pub provider: String,
    pub message_digest: String,
    pub description: String,
    pub created_at: String,
    pub expires_at: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ConfirmationDecision {
    pub token: String,
    pub conversation_id: String,
    pub provider: String,
    pub message_digest: String,
    pub confirmed: bool,
}

#[derive(Debug, Clone)]
struct StoredToken {
    token: String,
    conversation_id: String,
    provider: String,
    message_digest: String,
    description: String,
    created_at_instant: Instant,
    created_at: DateTime<Utc>,
    expires_at: DateTime<Utc>,
    ttl: Duration,
}

#[derive(Clone)]
pub struct ConfirmationAuthority {
    tokens: Arc<Mutex<HashMap<String, StoredToken>>>,
    default_ttl: Duration,
    audit_logger: Option<AuditLogger>,
}

impl ConfirmationAuthority {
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

    pub fn set_audit_logger(&mut self, logger: AuditLogger) {
        self.audit_logger = Some(logger);
    }

    pub fn requires_confirmation(&self, provider_slug: &str) -> bool {
        match ProviderKind::from_str(provider_slug) {
            Ok(kind) => kind.requires_confirmation(),
            Err(_) => true, // Unknown provider fails safe (requires confirmation)
        }
    }

    fn generate_secure_token() -> String {
        let mut bytes = [0u8; 32];
        rand::thread_rng().fill_bytes(&mut bytes);
        let hex: String = bytes.iter().map(|b| format!("{b:02x}")).collect();
        format!("trust0_{hex}")
    }

    pub fn issue_draft(
        &self,
        req: ConfirmationDraftRequest,
    ) -> Result<ConfirmationDraft, TrustError> {
        let token = Self::generate_secure_token();
        let now = Utc::now();
        let expires_at = now
            + chrono::Duration::from_std(self.default_ttl)
                .unwrap_or_else(|_| chrono::Duration::seconds(60));

        let stored = StoredToken {
            token: token.clone(),
            conversation_id: req.conversation_id.clone(),
            provider: req.provider.clone(),
            message_digest: req.message_digest.clone(),
            description: req.description.clone(),
            created_at_instant: Instant::now(),
            created_at: now,
            expires_at,
            ttl: self.default_ttl,
        };

        {
            let mut map = self
                .tokens
                .lock()
                .map_err(|e| TrustError::Lock(e.to_string()))?;
            // Purge expired tokens while we hold the lock
            map.retain(|_, v| v.created_at_instant.elapsed() <= v.ttl);
            map.insert(token.clone(), stored);
        }

        if let Some(ref logger) = self.audit_logger {
            let mut details = RedactedDetails::new();
            details.insert_safe("action_type", "issue_draft");
            details.insert_safe("description", &req.description);
            let entry = AuditEntry::new_now(
                Some(req.conversation_id.clone()),
                req.provider.clone(),
                AuditAction::DraftConfirmation,
                AuditOutcome::Pending,
                Some(req.message_digest.clone()),
                details,
            );
            logger
                .record(&entry)
                .map_err(|e| TrustError::Audit(e.to_string()))?;
        }

        Ok(ConfirmationDraft {
            token,
            conversation_id: req.conversation_id,
            provider: req.provider,
            message_digest: req.message_digest,
            description: req.description,
            created_at: now.to_rfc3339(),
            expires_at: expires_at.to_rfc3339(),
        })
    }

    pub fn confirm_token(
        &self,
        token: &str,
        conversation_id: &str,
        provider: &str,
        message_digest: &str,
    ) -> Result<ConfirmationDraft, TrustError> {
        let stored = {
            let mut map = self
                .tokens
                .lock()
                .map_err(|e| TrustError::Lock(e.to_string()))?;
            // Single use: remove token on verification attempt
            map.remove(token)
        };

        let stored = match stored {
            Some(s) => s,
            None => {
                // Token not found or already consumed (replay)
                if let Some(ref logger) = self.audit_logger {
                    let entry = AuditEntry::new_now(
                        Some(conversation_id.to_string()),
                        provider.to_string(),
                        AuditAction::TokenReplayRejected,
                        AuditOutcome::Denied,
                        Some(message_digest.to_string()),
                        RedactedDetails::new().with_field("reason", "token_not_found_or_consumed"),
                    );
                    logger
                        .record(&entry)
                        .map_err(|e| TrustError::Audit(e.to_string()))?;
                }
                return Err(TrustError::TokenNotFoundOrConsumed);
            }
        };

        // Check expiration
        if stored.created_at_instant.elapsed() > stored.ttl {
            if let Some(ref logger) = self.audit_logger {
                let entry = AuditEntry::new_now(
                    Some(stored.conversation_id.clone()),
                    stored.provider.clone(),
                    AuditAction::TokenExpired,
                    AuditOutcome::Denied,
                    Some(stored.message_digest.clone()),
                    RedactedDetails::new().with_field("reason", "token_expired"),
                );
                logger
                    .record(&entry)
                    .map_err(|e| TrustError::Audit(e.to_string()))?;
            }
            return Err(TrustError::TokenExpired);
        }

        // Check provider match
        if stored.provider != provider {
            if let Some(ref logger) = self.audit_logger {
                let entry = AuditEntry::new_now(
                    Some(stored.conversation_id.clone()),
                    provider.to_string(),
                    AuditAction::ProviderMismatchRejected,
                    AuditOutcome::Denied,
                    Some(message_digest.to_string()),
                    RedactedDetails::new()
                        .with_field("expected_provider", &stored.provider)
                        .with_field("actual_provider", provider),
                );
                logger
                    .record(&entry)
                    .map_err(|e| TrustError::Audit(e.to_string()))?;
            }
            return Err(TrustError::ProviderMismatch {
                expected: stored.provider,
                actual: provider.to_string(),
            });
        }

        // Check conversation match
        if stored.conversation_id != conversation_id {
            if let Some(ref logger) = self.audit_logger {
                let entry = AuditEntry::new_now(
                    Some(conversation_id.to_string()),
                    stored.provider.clone(),
                    AuditAction::ConversationMismatchRejected,
                    AuditOutcome::Denied,
                    Some(message_digest.to_string()),
                    RedactedDetails::new()
                        .with_field("expected_conversation", &stored.conversation_id)
                        .with_field("actual_conversation", conversation_id),
                );
                logger
                    .record(&entry)
                    .map_err(|e| TrustError::Audit(e.to_string()))?;
            }
            return Err(TrustError::ConversationMismatch {
                expected: stored.conversation_id,
                actual: conversation_id.to_string(),
            });
        }

        // Check message digest match
        if stored.message_digest != message_digest {
            if let Some(ref logger) = self.audit_logger {
                let entry = AuditEntry::new_now(
                    Some(stored.conversation_id.clone()),
                    stored.provider.clone(),
                    AuditAction::DigestMismatchRejected,
                    AuditOutcome::Denied,
                    Some(message_digest.to_string()),
                    RedactedDetails::new().with_field("reason", "digest_mismatch"),
                );
                logger
                    .record(&entry)
                    .map_err(|e| TrustError::Audit(e.to_string()))?;
            }
            return Err(TrustError::DigestMismatch {
                expected: stored.message_digest,
                actual: message_digest.to_string(),
            });
        }

        // Successfully confirmed
        if let Some(ref logger) = self.audit_logger {
            let entry = AuditEntry::new_now(
                Some(stored.conversation_id.clone()),
                stored.provider.clone(),
                AuditAction::ConfirmSend,
                AuditOutcome::Allowed,
                Some(stored.message_digest.clone()),
                RedactedDetails::new().with_field("status", "confirmed_valid"),
            );
            logger
                .record(&entry)
                .map_err(|e| TrustError::Audit(e.to_string()))?;
        }

        Ok(ConfirmationDraft {
            token: stored.token,
            conversation_id: stored.conversation_id,
            provider: stored.provider,
            message_digest: stored.message_digest,
            description: stored.description,
            created_at: stored.created_at.to_rfc3339(),
            expires_at: stored.expires_at.to_rfc3339(),
        })
    }

    pub fn deny_token(&self, token: &str) -> Result<(), TrustError> {
        let stored = {
            let mut map = self
                .tokens
                .lock()
                .map_err(|e| TrustError::Lock(e.to_string()))?;
            map.remove(token)
        };

        if let Some(stored) = stored {
            if let Some(ref logger) = self.audit_logger {
                let entry = AuditEntry::new_now(
                    Some(stored.conversation_id),
                    stored.provider,
                    AuditAction::TokenDenied,
                    AuditOutcome::Denied,
                    Some(stored.message_digest),
                    RedactedDetails::new().with_field("reason", "user_denied"),
                );
                logger
                    .record(&entry)
                    .map_err(|e| TrustError::Audit(e.to_string()))?;
            }
        }

        Ok(())
    }
}
