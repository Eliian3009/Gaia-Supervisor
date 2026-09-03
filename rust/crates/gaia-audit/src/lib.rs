use chrono::Utc;
use rusqlite::{params, Connection};
use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::path::Path;
use std::sync::{Arc, Mutex};
use thiserror::Error;
use uuid::Uuid;

#[derive(Debug, Error)]
pub enum AuditError {
    #[error("Database error: {0}")]
    Db(#[from] rusqlite::Error),
    #[error("Serialization error: {0}")]
    Serialization(#[from] serde_json::Error),
    #[error("Lock error: {0}")]
    Lock(String),
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum AuditAction {
    DraftConfirmation,
    ConfirmSend,
    TokenDenied,
    TokenExpired,
    TokenReplayRejected,
    ProviderMismatchRejected,
    DigestMismatchRejected,
    ConversationMismatchRejected,
    LocalSend,
    ProviderSwitch,
    ProductivityCreate,
    ProductivityUpdate,
    ProductivityArchive,
    ProductivityUnarchive,
    ProductivitySearch,
    KnowledgeWorkspaceRegister,
    KnowledgeIndex,
    KnowledgeSearch,
    SystemTelemetryRead,
    SystemSnapshotRead,
    SystemDiagnosticRun,
    NetworkTelemetryRead,
    NetworkSnapshotRead,
    NetworkDiagnosticRun,
    NetworkConnectionPreview,
    NetworkConnectionDraftIssued,
    NetworkConnectionConfirmed,
    NetworkConnectionExecuted,
    NetworkConnectionDenied,
    NetworkConnectionTokenExpired,
    NetworkConnectionTokenReplayRejected,
    NetworkConnectionTargetMismatchRejected,
    NetworkConnectionActionMismatchRejected,
    DecryptPreview,
    DecryptRequested,
    DecryptAllowed,
    DecryptRefused,
    NetworkConnectionPermissionDenied,
    NetworkConnectionUnsupported,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum AuditOutcome {
    Allowed,
    Denied,
    Pending,
    Failed,
}

#[derive(Debug, Clone, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct RedactedDetails {
    #[serde(flatten)]
    fields: HashMap<String, String>,
}

impl RedactedDetails {
    pub fn new() -> Self {
        Self {
            fields: HashMap::new(),
        }
    }

    pub fn with_field(mut self, key: impl Into<String>, value: impl Into<String>) -> Self {
        self.fields.insert(key.into(), value.into());
        self
    }

    pub fn insert_safe(&mut self, key: impl Into<String>, value: impl Into<String>) {
        self.fields.insert(key.into(), value.into());
    }

    pub fn get(&self, key: &str) -> Option<&str> {
        self.fields.get(key).map(|s| s.as_str())
    }

    pub fn is_empty(&self) -> bool {
        self.fields.is_empty()
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct AuditEntry {
    pub id: String,
    pub timestamp: String,
    pub conversation_id: Option<String>,
    pub provider: String,
    pub action: AuditAction,
    pub outcome: AuditOutcome,
    pub message_digest: Option<String>,
    pub details: RedactedDetails,
}

impl AuditEntry {
    pub fn new_now(
        conversation_id: Option<String>,
        provider: impl Into<String>,
        action: AuditAction,
        outcome: AuditOutcome,
        message_digest: Option<String>,
        details: RedactedDetails,
    ) -> Self {
        Self {
            id: Uuid::new_v4().to_string(),
            timestamp: Utc::now().to_rfc3339(),
            conversation_id,
            provider: provider.into(),
            action,
            outcome,
            message_digest,
            details,
        }
    }
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct AuditFilter {
    pub conversation_id: Option<String>,
    pub provider: Option<String>,
    pub action: Option<AuditAction>,
    pub outcome: Option<AuditOutcome>,
    pub limit: Option<usize>,
    pub offset: Option<usize>,
}

#[derive(Clone)]
pub struct AuditLogger {
    conn: Arc<Mutex<Connection>>,
}

impl AuditLogger {
    pub fn new(conn: Connection) -> Result<Self, AuditError> {
        let logger = Self {
            conn: Arc::new(Mutex::new(conn)),
        };
        logger.init_schema()?;
        Ok(logger)
    }

    pub fn in_memory() -> Result<Self, AuditError> {
        let conn = Connection::open_in_memory()?;
        Self::new(conn)
    }

    pub fn open<P: AsRef<Path>>(path: P) -> Result<Self, AuditError> {
        if let Some(parent) = path.as_ref().parent() {
            std::fs::create_dir_all(parent).ok();
        }
        let conn = Connection::open(path)?;
        Self::new(conn)
    }

    fn init_schema(&self) -> Result<(), AuditError> {
        let conn = self
            .conn
            .lock()
            .map_err(|e| AuditError::Lock(e.to_string()))?;
        conn.execute_batch(
            r#"
            PRAGMA journal_mode = WAL;
            CREATE TABLE IF NOT EXISTS audit_logs (
                id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                conversation_id TEXT,
                provider TEXT NOT NULL,
                action TEXT NOT NULL,
                outcome TEXT NOT NULL,
                message_digest TEXT,
                details_json TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_audit_timestamp ON audit_logs(timestamp);
            CREATE INDEX IF NOT EXISTS idx_audit_conversation ON audit_logs(conversation_id);
            CREATE INDEX IF NOT EXISTS idx_audit_outcome ON audit_logs(outcome);
            "#,
        )?;
        Ok(())
    }

    pub fn record(&self, entry: &AuditEntry) -> Result<(), AuditError> {
        let conn = self
            .conn
            .lock()
            .map_err(|e| AuditError::Lock(e.to_string()))?;
        let action_str = serde_json::to_string(&entry.action)?
            .trim_matches('"')
            .to_string();
        let outcome_str = serde_json::to_string(&entry.outcome)?
            .trim_matches('"')
            .to_string();
        let details_json = serde_json::to_string(&entry.details)?;

        conn.execute(
            r#"
            INSERT INTO audit_logs (
                id, timestamp, conversation_id, provider, action, outcome, message_digest, details_json
            ) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8)
            "#,
            params![
                entry.id,
                entry.timestamp,
                entry.conversation_id,
                entry.provider,
                action_str,
                outcome_str,
                entry.message_digest,
                details_json,
            ],
        )?;
        Ok(())
    }

    pub fn query(&self, filter: &AuditFilter) -> Result<Vec<AuditEntry>, AuditError> {
        let conn = self
            .conn
            .lock()
            .map_err(|e| AuditError::Lock(e.to_string()))?;
        let mut query = String::from(
            "SELECT id, timestamp, conversation_id, provider, action, outcome, message_digest, details_json FROM audit_logs WHERE 1=1"
        );
        let mut params_vec: Vec<Box<dyn rusqlite::ToSql>> = Vec::new();

        if let Some(ref conv) = filter.conversation_id {
            query.push_str(" AND conversation_id = ?");
            params_vec.push(Box::new(conv.clone()));
        }
        if let Some(ref prov) = filter.provider {
            query.push_str(" AND provider = ?");
            params_vec.push(Box::new(prov.clone()));
        }
        if let Some(action) = filter.action {
            let act_str = serde_json::to_string(&action)?
                .trim_matches('"')
                .to_string();
            query.push_str(" AND action = ?");
            params_vec.push(Box::new(act_str));
        }
        if let Some(outcome) = filter.outcome {
            let out_str = serde_json::to_string(&outcome)?
                .trim_matches('"')
                .to_string();
            query.push_str(" AND outcome = ?");
            params_vec.push(Box::new(out_str));
        }

        query.push_str(" ORDER BY timestamp DESC");

        if let Some(limit) = filter.limit {
            query.push_str(&format!(" LIMIT {limit}"));
            if let Some(offset) = filter.offset {
                query.push_str(&format!(" OFFSET {offset}"));
            }
        }

        let mut stmt = conn.prepare(&query)?;
        let param_refs: Vec<&dyn rusqlite::ToSql> = params_vec.iter().map(|p| p.as_ref()).collect();

        let rows = stmt.query_map(param_refs.as_slice(), |row| {
            let id: String = row.get(0)?;
            let timestamp: String = row.get(1)?;
            let conversation_id: Option<String> = row.get(2)?;
            let provider: String = row.get(3)?;
            let action_str: String = row.get(4)?;
            let outcome_str: String = row.get(5)?;
            let message_digest: Option<String> = row.get(6)?;
            let details_json: String = row.get(7)?;

            Ok((
                id,
                timestamp,
                conversation_id,
                provider,
                action_str,
                outcome_str,
                message_digest,
                details_json,
            ))
        })?;

        let mut entries = Vec::new();
        for r in rows {
            let (
                id,
                timestamp,
                conversation_id,
                provider,
                action_str,
                outcome_str,
                message_digest,
                details_json,
            ) = r?;

            let action: AuditAction =
                serde_json::from_str(&format!("\"{action_str}\"")).map_err(|e| {
                    rusqlite::Error::FromSqlConversionFailure(
                        4,
                        rusqlite::types::Type::Text,
                        Box::new(e),
                    )
                })?;
            let outcome: AuditOutcome = serde_json::from_str(&format!("\"{outcome_str}\""))
                .map_err(|e| {
                    rusqlite::Error::FromSqlConversionFailure(
                        5,
                        rusqlite::types::Type::Text,
                        Box::new(e),
                    )
                })?;
            let details: RedactedDetails = serde_json::from_str(&details_json).map_err(|e| {
                rusqlite::Error::FromSqlConversionFailure(
                    7,
                    rusqlite::types::Type::Text,
                    Box::new(e),
                )
            })?;

            entries.push(AuditEntry {
                id,
                timestamp,
                conversation_id,
                provider,
                action,
                outcome,
                message_digest,
                details,
            });
        }

        Ok(entries)
    }
}
