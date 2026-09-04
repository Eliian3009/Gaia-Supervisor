use crate::path_guard::{canonicalize_directory, is_within_root, resolve_within_root};
use crate::types::*;
use chrono::Utc;
use gaia_audit::{AuditAction, AuditEntry, AuditLogger, AuditOutcome, RedactedDetails};
use gaia_core::compute_message_digest;
use rusqlite::{params, Connection, OptionalExtension};
use sha2::{Digest, Sha256};
use std::ffi::OsStr;
use std::path::{Path, PathBuf};
use std::sync::{Arc, Mutex};
use thiserror::Error;
use uuid::Uuid;

pub const MAX_FILE_BYTES: u64 = 1_048_576;
pub const CONTENT_PREVIEW_CHARS: usize = 240;

const APPROVED_EXTENSIONS: &[&str] = &[
    "txt", "md", "markdown", "json", "csv", "log", "yaml", "yml", "toml", "rs", "py", "js", "ts",
    "tsx", "jsx", "html", "css", "xml",
];

#[derive(Debug, Error, PartialEq, Eq)]
pub enum KnowledgeError {
    #[error("Database error: {0}")]
    Db(String),
    #[error("Not found: {0}")]
    NotFound(String),
    #[error("Validation error: {0}")]
    Validation(String),
    #[error("Path traversal blocked: {0}")]
    PathTraversal(String),
    #[error("Lock error: {0}")]
    Lock(String),
    #[error("Audit error: {0}")]
    Audit(String),
    #[error("IO error: {0}")]
    Io(String),
    #[error("Serialization error: {0}")]
    Serialization(String),
}

impl From<rusqlite::Error> for KnowledgeError {
    fn from(err: rusqlite::Error) -> Self {
        KnowledgeError::Db(err.to_string())
    }
}

impl From<serde_json::Error> for KnowledgeError {
    fn from(err: serde_json::Error) -> Self {
        KnowledgeError::Serialization(err.to_string())
    }
}

#[derive(Clone)]
pub struct KnowledgeDb {
    conn: Arc<Mutex<Connection>>,
    audit_logger: Option<AuditLogger>,
}

impl KnowledgeDb {
    pub fn new(conn: Connection) -> Result<Self, KnowledgeError> {
        let db = Self {
            conn: Arc::new(Mutex::new(conn)),
            audit_logger: None,
        };
        db.init_schema()?;
        Ok(db)
    }

    pub fn in_memory() -> Result<Self, KnowledgeError> {
        let conn = Connection::open_in_memory().map_err(|e| KnowledgeError::Db(e.to_string()))?;
        Self::new(conn)
    }

    pub fn open<P: AsRef<Path>>(path: P) -> Result<Self, KnowledgeError> {
        if let Some(parent) = path.as_ref().parent() {
            std::fs::create_dir_all(parent).map_err(|e| KnowledgeError::Db(e.to_string()))?;
        }
        let conn = Connection::open(path).map_err(|e| KnowledgeError::Db(e.to_string()))?;
        Self::new(conn)
    }

    pub fn with_audit_logger(mut self, logger: AuditLogger) -> Self {
        self.audit_logger = Some(logger);
        self
    }

    fn init_schema(&self) -> Result<(), KnowledgeError> {
        let conn = self
            .conn
            .lock()
            .map_err(|e| KnowledgeError::Lock(e.to_string()))?;
        conn.execute_batch(
            r#"
            PRAGMA foreign_keys = ON;
            PRAGMA journal_mode = WAL;

            CREATE TABLE IF NOT EXISTS workspaces (
                id TEXT PRIMARY KEY,
                root_path TEXT NOT NULL UNIQUE,
                label TEXT,
                registered_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS indexed_files (
                id TEXT PRIMARY KEY,
                workspace_id TEXT NOT NULL,
                relative_path TEXT NOT NULL,
                file_name TEXT NOT NULL,
                extension TEXT,
                size_bytes INTEGER NOT NULL,
                content TEXT NOT NULL,
                content_hash TEXT NOT NULL,
                indexed_at TEXT NOT NULL,
                UNIQUE(workspace_id, relative_path),
                FOREIGN KEY(workspace_id) REFERENCES workspaces(id)
            );

            CREATE INDEX IF NOT EXISTS idx_indexed_files_workspace ON indexed_files(workspace_id);

            CREATE VIRTUAL TABLE IF NOT EXISTS knowledge_fts USING fts5(
                file_id UNINDEXED,
                workspace_id UNINDEXED,
                relative_path,
                file_name,
                content,
                tokenize='porter'
            );
            "#,
        )?;
        Ok(())
    }

    fn log_audit(
        &self,
        action: AuditAction,
        outcome: AuditOutcome,
        entity_type: &str,
        entity_id: &str,
    ) {
        if let Some(ref logger) = self.audit_logger {
            let mut details = RedactedDetails::new();
            details.insert_safe("entity_type", entity_type);
            details.insert_safe("entity_id", entity_id);

            let entry =
                AuditEntry::new_now(None, "local_knowledge", action, outcome, None, details);
            logger.record(&entry).ok();
        }
    }

    fn log_search_audit(&self, query: &str) {
        if let Some(ref logger) = self.audit_logger {
            let digest = compute_message_digest(query);
            let safe_entity_id = format!("digest:{digest}");

            let mut details = RedactedDetails::new();
            details.insert_safe("entity_type", "knowledge_search");
            details.insert_safe("entity_id", &safe_entity_id);

            let entry = AuditEntry::new_now(
                None,
                "local_knowledge",
                AuditAction::KnowledgeSearch,
                AuditOutcome::Allowed,
                Some(digest),
                details,
            );
            logger.record(&entry).ok();
        }
    }

    fn escape_like_pattern(raw: &str) -> String {
        let mut escaped = String::with_capacity(raw.len() + 8);
        escaped.push('%');
        for ch in raw.trim().to_lowercase().chars() {
            match ch {
                '\\' => escaped.push_str("\\\\"),
                '%' => escaped.push_str("\\%"),
                '_' => escaped.push_str("\\_"),
                other => escaped.push(other),
            }
        }
        escaped.push('%');
        escaped
    }

    fn content_hash(content: &str) -> String {
        let digest = Sha256::digest(content.as_bytes());
        format!("{:x}", digest)
    }

    fn is_approved_extension(path: &Path) -> bool {
        path.extension()
            .and_then(OsStr::to_str)
            .map(|ext| {
                let lower = ext.to_ascii_lowercase();
                APPROVED_EXTENSIONS
                    .iter()
                    .any(|approved| *approved == lower)
            })
            .unwrap_or(false)
    }

    fn relative_path_from_root(root: &Path, absolute: &Path) -> Result<String, KnowledgeError> {
        let root_canonical = root
            .canonicalize()
            .map_err(|e| KnowledgeError::Io(e.to_string()))?;
        let absolute_canonical = absolute
            .canonicalize()
            .map_err(|e| KnowledgeError::Io(e.to_string()))?;

        match absolute_canonical.strip_prefix(&root_canonical) {
            Ok(suffix) => Ok(suffix.to_string_lossy().replace('\\', "/")),
            Err(_) => Err(KnowledgeError::PathTraversal(
                "Path escapes workspace root".to_string(),
            )),
        }
    }

    fn read_text_file(path: &Path) -> Result<String, KnowledgeError> {
        let metadata = std::fs::metadata(path).map_err(|e| KnowledgeError::Io(e.to_string()))?;
        if metadata.len() > MAX_FILE_BYTES {
            return Err(KnowledgeError::Validation(format!(
                "File exceeds maximum size of {MAX_FILE_BYTES} bytes"
            )));
        }

        let bytes = std::fs::read(path).map_err(|e| KnowledgeError::Io(e.to_string()))?;
        if bytes.iter().any(|b| *b == 0) {
            return Err(KnowledgeError::Validation(
                "Binary files cannot be indexed".to_string(),
            ));
        }

        String::from_utf8(bytes)
            .map_err(|_| KnowledgeError::Validation("File must be valid UTF-8 text".to_string()))
    }

    fn upsert_indexed_file(
        &self,
        workspace_id: &str,
        root: &Path,
        absolute_path: &Path,
    ) -> Result<IndexedFileContent, KnowledgeError> {
        if !absolute_path.is_file() {
            return Err(KnowledgeError::Validation(
                "Path must refer to a regular file".to_string(),
            ));
        }

        if !Self::is_approved_extension(absolute_path) {
            return Err(KnowledgeError::Validation(
                "File extension is not approved for indexing".to_string(),
            ));
        }

        let relative_path = Self::relative_path_from_root(root, absolute_path)?;
        let content = Self::read_text_file(absolute_path)?;
        let content_hash = Self::content_hash(&content);
        let file_name = absolute_path
            .file_name()
            .and_then(OsStr::to_str)
            .unwrap_or("unknown")
            .to_string();
        let extension = absolute_path
            .extension()
            .and_then(OsStr::to_str)
            .map(|s| s.to_ascii_lowercase());
        let size_bytes = content.len() as u64;
        let indexed_at = Utc::now().to_rfc3339();

        let conn = self
            .conn
            .lock()
            .map_err(|e| KnowledgeError::Lock(e.to_string()))?;

        let existing_id: Option<String> = conn
            .query_row(
                "SELECT id FROM indexed_files WHERE workspace_id = ?1 AND relative_path = ?2",
                params![workspace_id, relative_path],
                |row| row.get(0),
            )
            .optional()?;

        let file_id = existing_id.unwrap_or_else(|| Uuid::new_v4().to_string());

        conn.execute(
            r#"
            INSERT INTO indexed_files (id, workspace_id, relative_path, file_name, extension, size_bytes, content, content_hash, indexed_at)
            VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9)
            ON CONFLICT(workspace_id, relative_path) DO UPDATE SET
                file_name = excluded.file_name,
                extension = excluded.extension,
                size_bytes = excluded.size_bytes,
                content = excluded.content,
                content_hash = excluded.content_hash,
                indexed_at = excluded.indexed_at
            "#,
            params![
                file_id,
                workspace_id,
                relative_path,
                file_name,
                extension,
                size_bytes,
                content,
                content_hash,
                indexed_at
            ],
        )?;

        conn.execute(
            "DELETE FROM knowledge_fts WHERE file_id = ?1",
            params![file_id],
        )?;
        conn.execute(
            r#"
            INSERT INTO knowledge_fts (file_id, workspace_id, relative_path, file_name, content)
            VALUES (?1, ?2, ?3, ?4, ?5)
            "#,
            params![file_id, workspace_id, relative_path, file_name, content],
        )?;

        drop(conn);

        self.log_audit(
            AuditAction::KnowledgeIndex,
            AuditOutcome::Allowed,
            "indexed_file",
            &file_id,
        );

        Ok(IndexedFileContent {
            file: IndexedFile {
                id: file_id,
                workspace_id: workspace_id.to_string(),
                relative_path,
                file_name,
                extension,
                size_bytes,
                indexed_at,
            },
            content,
        })
    }

    pub fn register_workspace(
        &self,
        path: &str,
        label: Option<String>,
    ) -> Result<Workspace, KnowledgeError> {
        let canonical = canonicalize_directory(path)?;
        let root_path = canonical.to_string_lossy().replace('\\', "/");

        let conn = self
            .conn
            .lock()
            .map_err(|e| KnowledgeError::Lock(e.to_string()))?;

        if let Some(existing) = conn
            .query_row(
                "SELECT id, root_path, label, registered_at FROM workspaces WHERE root_path = ?1",
                params![root_path],
                |row| {
                    Ok(Workspace {
                        id: row.get(0)?,
                        root_path: row.get(1)?,
                        label: row.get(2)?,
                        registered_at: row.get(3)?,
                    })
                },
            )
            .optional()?
        {
            return Ok(existing);
        }

        let id = Uuid::new_v4().to_string();
        let registered_at = Utc::now().to_rfc3339();
        conn.execute(
            "INSERT INTO workspaces (id, root_path, label, registered_at) VALUES (?1, ?2, ?3, ?4)",
            params![id, root_path, label, registered_at],
        )?;

        let workspace = Workspace {
            id: id.clone(),
            root_path,
            label,
            registered_at,
        };

        drop(conn);
        self.log_audit(
            AuditAction::KnowledgeWorkspaceRegister,
            AuditOutcome::Allowed,
            "workspace",
            &id,
        );

        Ok(workspace)
    }

    pub fn list_workspaces(&self) -> Result<Vec<Workspace>, KnowledgeError> {
        let conn = self
            .conn
            .lock()
            .map_err(|e| KnowledgeError::Lock(e.to_string()))?;
        let mut stmt = conn.prepare(
            "SELECT id, root_path, label, registered_at FROM workspaces ORDER BY registered_at ASC",
        )?;
        let rows = stmt.query_map([], |row| {
            Ok(Workspace {
                id: row.get(0)?,
                root_path: row.get(1)?,
                label: row.get(2)?,
                registered_at: row.get(3)?,
            })
        })?;

        let mut workspaces = Vec::new();
        for row in rows {
            workspaces.push(row?);
        }
        Ok(workspaces)
    }

    pub fn get_workspace(&self, workspace_id: &str) -> Result<Option<Workspace>, KnowledgeError> {
        let conn = self
            .conn
            .lock()
            .map_err(|e| KnowledgeError::Lock(e.to_string()))?;
        conn.query_row(
            "SELECT id, root_path, label, registered_at FROM workspaces WHERE id = ?1",
            params![workspace_id],
            |row| {
                Ok(Workspace {
                    id: row.get(0)?,
                    root_path: row.get(1)?,
                    label: row.get(2)?,
                    registered_at: row.get(3)?,
                })
            },
        )
        .optional()
        .map_err(KnowledgeError::from)
    }

    pub fn index_workspace_file(
        &self,
        workspace_id: &str,
        relative_path: &str,
    ) -> Result<IndexedFileContent, KnowledgeError> {
        let workspace = self.get_workspace(workspace_id)?.ok_or_else(|| {
            KnowledgeError::NotFound(format!("Workspace {workspace_id} not found"))
        })?;

        let root = PathBuf::from(&workspace.root_path);
        let resolved = resolve_within_root(&root, relative_path)?;
        self.upsert_indexed_file(workspace_id, &root, &resolved)
    }

    pub fn index_workspace(&self, workspace_id: &str) -> Result<IndexSummary, KnowledgeError> {
        let workspace = self.get_workspace(workspace_id)?.ok_or_else(|| {
            KnowledgeError::NotFound(format!("Workspace {workspace_id} not found"))
        })?;

        let root = PathBuf::from(&workspace.root_path);
        let mut files_indexed = 0u32;
        let mut files_skipped = 0u32;
        let mut bytes_indexed = 0u64;

        let mut stack = vec![root.clone()];
        while let Some(dir) = stack.pop() {
            let entries = match std::fs::read_dir(&dir) {
                Ok(entries) => entries,
                Err(_) => {
                    files_skipped += 1;
                    continue;
                }
            };

            for entry in entries.flatten() {
                let path = entry.path();
                if !is_within_root(&root, &path) {
                    files_skipped += 1;
                    continue;
                }

                if path.is_dir() {
                    stack.push(path);
                    continue;
                }

                if !path.is_file() {
                    continue;
                }

                if !Self::is_approved_extension(&path) {
                    files_skipped += 1;
                    continue;
                }

                match self.upsert_indexed_file(workspace_id, &root, &path) {
                    Ok(indexed) => {
                        files_indexed += 1;
                        bytes_indexed += indexed.file.size_bytes;
                    }
                    Err(_) => {
                        files_skipped += 1;
                    }
                }
            }
        }

        Ok(IndexSummary {
            workspace_id: workspace_id.to_string(),
            files_indexed,
            files_skipped,
            bytes_indexed,
        })
    }

    pub fn list_indexed_files(
        &self,
        workspace_id: &str,
    ) -> Result<Vec<IndexedFile>, KnowledgeError> {
        let conn = self
            .conn
            .lock()
            .map_err(|e| KnowledgeError::Lock(e.to_string()))?;
        let mut stmt = conn.prepare(
            r#"
            SELECT id, workspace_id, relative_path, file_name, extension, size_bytes, indexed_at
            FROM indexed_files
            WHERE workspace_id = ?1
            ORDER BY relative_path ASC
            "#,
        )?;
        let rows = stmt.query_map(params![workspace_id], |row| {
            Ok(IndexedFile {
                id: row.get(0)?,
                workspace_id: row.get(1)?,
                relative_path: row.get(2)?,
                file_name: row.get(3)?,
                extension: row.get(4)?,
                size_bytes: row.get(5)?,
                indexed_at: row.get(6)?,
            })
        })?;

        let mut files = Vec::new();
        for row in rows {
            files.push(row?);
        }
        Ok(files)
    }

    pub fn get_indexed_file(
        &self,
        workspace_id: &str,
        file_id: &str,
    ) -> Result<Option<IndexedFileContent>, KnowledgeError> {
        let conn = self
            .conn
            .lock()
            .map_err(|e| KnowledgeError::Lock(e.to_string()))?;
        conn.query_row(
            r#"
            SELECT id, workspace_id, relative_path, file_name, extension, size_bytes, indexed_at, content
            FROM indexed_files
            WHERE workspace_id = ?1 AND id = ?2
            "#,
            params![workspace_id, file_id],
            |row| {
                Ok(IndexedFileContent {
                    file: IndexedFile {
                        id: row.get(0)?,
                        workspace_id: row.get(1)?,
                        relative_path: row.get(2)?,
                        file_name: row.get(3)?,
                        extension: row.get(4)?,
                        size_bytes: row.get(5)?,
                        indexed_at: row.get(6)?,
                    },
                    content: row.get(7)?,
                })
            },
        )
        .optional()
        .map_err(KnowledgeError::from)
    }

    pub fn search_knowledge(
        &self,
        query: &str,
        workspace_id: Option<&str>,
    ) -> Result<Vec<SearchResult>, KnowledgeError> {
        let trimmed = query.trim();
        if trimmed.is_empty() {
            return Err(KnowledgeError::Validation(
                "Search query cannot be empty".to_string(),
            ));
        }

        let conn = self
            .conn
            .lock()
            .map_err(|e| KnowledgeError::Lock(e.to_string()))?;

        let fts_query = trimmed
            .split_whitespace()
            .map(|term| format!("\"{}\"", term.replace('"', "")))
            .collect::<Vec<_>>()
            .join(" AND ");

        let sql = if workspace_id.is_some() {
            r#"
            SELECT
                f.file_id,
                f.workspace_id,
                f.relative_path,
                f.file_name,
                snippet(knowledge_fts, 4, '[', ']', '…', 32) AS snippet,
                bm25(knowledge_fts) AS rank
            FROM knowledge_fts f
            WHERE knowledge_fts MATCH ?1 AND f.workspace_id = ?2
            ORDER BY rank
            LIMIT 50
            "#
            .to_string()
        } else {
            r#"
            SELECT
                f.file_id,
                f.workspace_id,
                f.relative_path,
                f.file_name,
                snippet(knowledge_fts, 4, '[', ']', '…', 32) AS snippet,
                bm25(knowledge_fts) AS rank
            FROM knowledge_fts f
            WHERE knowledge_fts MATCH ?1
            ORDER BY rank
            LIMIT 50
            "#
            .to_string()
        };

        let mut results = Vec::new();
        if let Some(ws_id) = workspace_id {
            let mut stmt = conn.prepare(&sql)?;
            let rows = stmt.query_map(params![fts_query, ws_id], |row| {
                Ok(SearchResult {
                    file_id: row.get(0)?,
                    workspace_id: row.get(1)?,
                    relative_path: row.get(2)?,
                    file_name: row.get(3)?,
                    snippet: row.get(4)?,
                    rank: row.get(5)?,
                })
            })?;
            for row in rows {
                results.push(row?);
            }
        } else {
            let mut stmt = conn.prepare(&sql)?;
            let rows = stmt.query_map(params![fts_query], |row| {
                Ok(SearchResult {
                    file_id: row.get(0)?,
                    workspace_id: row.get(1)?,
                    relative_path: row.get(2)?,
                    file_name: row.get(3)?,
                    snippet: row.get(4)?,
                    rank: row.get(5)?,
                })
            })?;
            for row in rows {
                results.push(row?);
            }
        }

        if results.is_empty() {
            let pattern = Self::escape_like_pattern(trimmed);
            let fallback_sql = if workspace_id.is_some() {
                r#"
                SELECT id, workspace_id, relative_path, file_name, content
                FROM indexed_files
                WHERE workspace_id = ?2 AND (
                    LOWER(relative_path) LIKE ?1 ESCAPE '\'
                    OR LOWER(file_name) LIKE ?1 ESCAPE '\'
                    OR LOWER(content) LIKE ?1 ESCAPE '\'
                )
                ORDER BY indexed_at DESC
                LIMIT 50
                "#
            } else {
                r#"
                SELECT id, workspace_id, relative_path, file_name, content
                FROM indexed_files
                WHERE (
                    LOWER(relative_path) LIKE ?1 ESCAPE '\'
                    OR LOWER(file_name) LIKE ?1 ESCAPE '\'
                    OR LOWER(content) LIKE ?1 ESCAPE '\'
                )
                ORDER BY indexed_at DESC
                LIMIT 50
                "#
            };

            if let Some(ws_id) = workspace_id {
                let mut stmt = conn.prepare(fallback_sql)?;
                let rows = stmt.query_map(params![pattern, ws_id], |row| {
                    let content: String = row.get(4)?;
                    Ok(SearchResult {
                        file_id: row.get(0)?,
                        workspace_id: row.get(1)?,
                        relative_path: row.get(2)?,
                        file_name: row.get(3)?,
                        snippet: content.chars().take(CONTENT_PREVIEW_CHARS).collect(),
                        rank: 0.0,
                    })
                })?;
                for row in rows {
                    results.push(row?);
                }
            } else {
                let mut stmt = conn.prepare(fallback_sql)?;
                let rows = stmt.query_map(params![pattern], |row| {
                    let content: String = row.get(4)?;
                    Ok(SearchResult {
                        file_id: row.get(0)?,
                        workspace_id: row.get(1)?,
                        relative_path: row.get(2)?,
                        file_name: row.get(3)?,
                        snippet: content.chars().take(CONTENT_PREVIEW_CHARS).collect(),
                        rank: 0.0,
                    })
                })?;
                for row in rows {
                    results.push(row?);
                }
            }
        }

        drop(conn);
        self.log_search_audit(trimmed);

        Ok(results)
    }
}
