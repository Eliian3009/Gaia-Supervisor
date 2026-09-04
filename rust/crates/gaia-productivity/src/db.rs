use crate::types::*;
use chrono::Utc;
use gaia_audit::{AuditAction, AuditEntry, AuditLogger, AuditOutcome, RedactedDetails};
use gaia_core::compute_message_digest;
use rusqlite::{params, Connection, OptionalExtension};
use std::path::Path;
use std::sync::{Arc, Mutex};
use thiserror::Error;
use uuid::Uuid;

#[derive(Debug, Error)]
pub enum ProductivityError {
    #[error("Database error: {0}")]
    Db(String),
    #[error("Not found: {0}")]
    NotFound(String),
    #[error("Validation error: {0}")]
    Validation(String),
    #[error("Lock error: {0}")]
    Lock(String),
    #[error("Audit error: {0}")]
    Audit(String),
    #[error("Serialization error: {0}")]
    Serialization(String),
}

impl From<rusqlite::Error> for ProductivityError {
    fn from(err: rusqlite::Error) -> Self {
        ProductivityError::Db(err.to_string())
    }
}

impl From<serde_json::Error> for ProductivityError {
    fn from(err: serde_json::Error) -> Self {
        ProductivityError::Serialization(err.to_string())
    }
}

#[derive(Clone)]
pub struct ProductivityDb {
    conn: Arc<Mutex<Connection>>,
    audit_logger: Option<AuditLogger>,
}

impl ProductivityDb {
    pub fn new(conn: Connection) -> Result<Self, ProductivityError> {
        let db = Self {
            conn: Arc::new(Mutex::new(conn)),
            audit_logger: None,
        };
        db.init_schema()?;
        Ok(db)
    }

    pub fn in_memory() -> Result<Self, ProductivityError> {
        let conn =
            Connection::open_in_memory().map_err(|e| ProductivityError::Db(e.to_string()))?;
        Self::new(conn)
    }

    pub fn open<P: AsRef<Path>>(path: P) -> Result<Self, ProductivityError> {
        if let Some(parent) = path.as_ref().parent() {
            std::fs::create_dir_all(parent).ok();
        }
        let conn = Connection::open(path).map_err(|e| ProductivityError::Db(e.to_string()))?;
        Self::new(conn)
    }

    pub fn with_audit_logger(mut self, logger: AuditLogger) -> Self {
        self.audit_logger = Some(logger);
        self
    }

    fn init_schema(&self) -> Result<(), ProductivityError> {
        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        conn.execute_batch(
            r#"
            PRAGMA foreign_keys = ON;
            PRAGMA journal_mode = WAL;

            CREATE TABLE IF NOT EXISTS notes (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                tags_json TEXT NOT NULL,
                archived INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_notes_archived ON notes(archived);
            CREATE INDEX IF NOT EXISTS idx_notes_updated ON notes(updated_at);

            CREATE TABLE IF NOT EXISTS contacts (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                company TEXT,
                notes TEXT,
                tags_json TEXT NOT NULL,
                archived INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_contacts_archived ON contacts(archived);
            CREATE INDEX IF NOT EXISTS idx_contacts_name ON contacts(name);

            CREATE TABLE IF NOT EXISTS events (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT,
                location TEXT,
                start_time TEXT NOT NULL,
                end_time TEXT,
                all_day INTEGER NOT NULL DEFAULT 0,
                tags_json TEXT NOT NULL,
                archived INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_events_archived ON events(archived);
            CREATE INDEX IF NOT EXISTS idx_events_start ON events(start_time);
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
                AuditEntry::new_now(None, "local_productivity", action, outcome, None, details);
            logger.record(&entry).ok();
        }
    }

    fn log_search_audit(&self, entity_type: &str, query: &str) {
        if let Some(ref logger) = self.audit_logger {
            let digest = compute_message_digest(query);
            let safe_entity_id = format!("digest:{digest}");

            let mut details = RedactedDetails::new();
            details.insert_safe("entity_type", entity_type);
            details.insert_safe("entity_id", &safe_entity_id);

            let entry = AuditEntry::new_now(
                None,
                "local_productivity",
                AuditAction::ProductivitySearch,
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

    // ==========================================
    // NOTES CRUD, SEARCH & ARCHIVE
    // ==========================================

    pub fn create_note(&self, input: CreateNoteInput) -> Result<Note, ProductivityError> {
        let title = input.title.trim();
        if title.is_empty() {
            return Err(ProductivityError::Validation(
                "Note title cannot be empty".to_string(),
            ));
        }

        let id = Uuid::new_v4().to_string();
        let now = Utc::now().to_rfc3339();
        let tags = input.tags.unwrap_or_default();
        let tags_json = serde_json::to_string(&tags)?;

        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        conn.execute(
            r#"
            INSERT INTO notes (id, title, content, tags_json, archived, created_at, updated_at)
            VALUES (?1, ?2, ?3, ?4, 0, ?5, ?6)
            "#,
            params![id, title, input.content, tags_json, now, now],
        )?;

        let note = Note {
            id: id.clone(),
            title: title.to_string(),
            content: input.content,
            tags,
            archived: false,
            created_at: now.clone(),
            updated_at: now,
        };

        drop(conn);
        self.log_audit(
            AuditAction::ProductivityCreate,
            AuditOutcome::Allowed,
            "note",
            &id,
        );

        Ok(note)
    }

    pub fn get_note(&self, id: &str) -> Result<Option<Note>, ProductivityError> {
        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        let mut stmt = conn.prepare(
            "SELECT id, title, content, tags_json, archived, created_at, updated_at FROM notes WHERE id = ?1",
        )?;

        let res = stmt
            .query_row(params![id], |row| {
                let tags_str: String = row.get(3)?;
                let archived_int: i64 = row.get(4)?;
                Ok((
                    row.get::<_, String>(0)?,
                    row.get::<_, String>(1)?,
                    row.get::<_, String>(2)?,
                    tags_str,
                    archived_int != 0,
                    row.get::<_, String>(5)?,
                    row.get::<_, String>(6)?,
                ))
            })
            .optional()?;

        match res {
            Some((nid, title, content, tags_str, archived, created_at, updated_at)) => {
                let tags: Vec<String> = serde_json::from_str(&tags_str).unwrap_or_default();
                Ok(Some(Note {
                    id: nid,
                    title,
                    content,
                    tags,
                    archived,
                    created_at,
                    updated_at,
                }))
            }
            None => Ok(None),
        }
    }

    pub fn update_note(&self, id: &str, input: UpdateNoteInput) -> Result<Note, ProductivityError> {
        let current = self
            .get_note(id)?
            .ok_or_else(|| ProductivityError::NotFound(format!("Note {id} not found")))?;

        let new_title = match input.title {
            Some(t) => {
                let trimmed = t.trim().to_string();
                if trimmed.is_empty() {
                    return Err(ProductivityError::Validation(
                        "Note title cannot be empty".to_string(),
                    ));
                }
                trimmed
            }
            None => current.title,
        };

        let new_content = input.content.unwrap_or(current.content);
        let new_tags = input.tags.unwrap_or(current.tags);
        let tags_json = serde_json::to_string(&new_tags)?;
        let now = Utc::now().to_rfc3339();

        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        conn.execute(
            r#"
            UPDATE notes
            SET title = ?1, content = ?2, tags_json = ?3, updated_at = ?4
            WHERE id = ?5
            "#,
            params![new_title, new_content, tags_json, now, id],
        )?;

        let updated = Note {
            id: id.to_string(),
            title: new_title,
            content: new_content,
            tags: new_tags,
            archived: current.archived,
            created_at: current.created_at,
            updated_at: now,
        };

        drop(conn);
        self.log_audit(
            AuditAction::ProductivityUpdate,
            AuditOutcome::Allowed,
            "note",
            id,
        );

        Ok(updated)
    }

    pub fn archive_note(&self, id: &str) -> Result<Note, ProductivityError> {
        let current = self
            .get_note(id)?
            .ok_or_else(|| ProductivityError::NotFound(format!("Note {id} not found")))?;

        let now = Utc::now().to_rfc3339();
        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        conn.execute(
            "UPDATE notes SET archived = 1, updated_at = ?1 WHERE id = ?2",
            params![now, id],
        )?;

        let updated = Note {
            archived: true,
            updated_at: now,
            ..current
        };

        drop(conn);
        self.log_audit(
            AuditAction::ProductivityArchive,
            AuditOutcome::Allowed,
            "note",
            id,
        );

        Ok(updated)
    }

    pub fn unarchive_note(&self, id: &str) -> Result<Note, ProductivityError> {
        let current = self
            .get_note(id)?
            .ok_or_else(|| ProductivityError::NotFound(format!("Note {id} not found")))?;

        let now = Utc::now().to_rfc3339();
        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        conn.execute(
            "UPDATE notes SET archived = 0, updated_at = ?1 WHERE id = ?2",
            params![now, id],
        )?;

        let updated = Note {
            archived: false,
            updated_at: now,
            ..current
        };

        drop(conn);
        self.log_audit(
            AuditAction::ProductivityUnarchive,
            AuditOutcome::Allowed,
            "note",
            id,
        );

        Ok(updated)
    }

    pub fn list_notes(&self, include_archived: bool) -> Result<Vec<Note>, ProductivityError> {
        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        let query = if include_archived {
            "SELECT id, title, content, tags_json, archived, created_at, updated_at FROM notes ORDER BY updated_at DESC"
        } else {
            "SELECT id, title, content, tags_json, archived, created_at, updated_at FROM notes WHERE archived = 0 ORDER BY updated_at DESC"
        };

        let mut stmt = conn.prepare(query)?;
        let rows = stmt.query_map([], |row| {
            let tags_str: String = row.get(3)?;
            let archived_int: i64 = row.get(4)?;
            Ok(Note {
                id: row.get(0)?,
                title: row.get(1)?,
                content: row.get(2)?,
                tags: serde_json::from_str(&tags_str).unwrap_or_default(),
                archived: archived_int != 0,
                created_at: row.get(5)?,
                updated_at: row.get(6)?,
            })
        })?;

        let mut notes = Vec::new();
        for r in rows {
            notes.push(r?);
        }
        Ok(notes)
    }

    pub fn search_notes(
        &self,
        query: &str,
        include_archived: bool,
    ) -> Result<Vec<Note>, ProductivityError> {
        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        let pattern = Self::escape_like_pattern(query);

        let sql = if include_archived {
            r#"
            SELECT id, title, content, tags_json, archived, created_at, updated_at
            FROM notes
            WHERE (LOWER(title) LIKE ?1 ESCAPE '\' OR LOWER(content) LIKE ?1 ESCAPE '\' OR LOWER(tags_json) LIKE ?1 ESCAPE '\')
            ORDER BY updated_at DESC
            "#
        } else {
            r#"
            SELECT id, title, content, tags_json, archived, created_at, updated_at
            FROM notes
            WHERE archived = 0 AND (LOWER(title) LIKE ?1 ESCAPE '\' OR LOWER(content) LIKE ?1 ESCAPE '\' OR LOWER(tags_json) LIKE ?1 ESCAPE '\')
            ORDER BY updated_at DESC
            "#
        };

        let mut stmt = conn.prepare(sql)?;
        let rows = stmt.query_map(params![pattern], |row| {
            let tags_str: String = row.get(3)?;
            let archived_int: i64 = row.get(4)?;
            Ok(Note {
                id: row.get(0)?,
                title: row.get(1)?,
                content: row.get(2)?,
                tags: serde_json::from_str(&tags_str).unwrap_or_default(),
                archived: archived_int != 0,
                created_at: row.get(5)?,
                updated_at: row.get(6)?,
            })
        })?;

        let mut notes = Vec::new();
        for r in rows {
            notes.push(r?);
        }
        drop(stmt);
        drop(conn);

        self.log_search_audit("note", query);

        Ok(notes)
    }

    // ==========================================
    // CONTACTS CRUD, SEARCH & ARCHIVE
    // ==========================================

    pub fn create_contact(&self, input: CreateContactInput) -> Result<Contact, ProductivityError> {
        let name = input.name.trim();
        if name.is_empty() {
            return Err(ProductivityError::Validation(
                "Contact name cannot be empty".to_string(),
            ));
        }

        let id = Uuid::new_v4().to_string();
        let now = Utc::now().to_rfc3339();
        let tags = input.tags.unwrap_or_default();
        let tags_json = serde_json::to_string(&tags)?;

        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        conn.execute(
            r#"
            INSERT INTO contacts (id, name, email, phone, company, notes, tags_json, archived, created_at, updated_at)
            VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, 0, ?8, ?9)
            "#,
            params![
                id,
                name,
                input.email,
                input.phone,
                input.company,
                input.notes,
                tags_json,
                now,
                now
            ],
        )?;

        let contact = Contact {
            id: id.clone(),
            name: name.to_string(),
            email: input.email,
            phone: input.phone,
            company: input.company,
            notes: input.notes,
            tags,
            archived: false,
            created_at: now.clone(),
            updated_at: now,
        };

        drop(conn);
        self.log_audit(
            AuditAction::ProductivityCreate,
            AuditOutcome::Allowed,
            "contact",
            &id,
        );

        Ok(contact)
    }

    pub fn get_contact(&self, id: &str) -> Result<Option<Contact>, ProductivityError> {
        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        let mut stmt = conn.prepare(
            "SELECT id, name, email, phone, company, notes, tags_json, archived, created_at, updated_at FROM contacts WHERE id = ?1",
        )?;

        let res = stmt
            .query_row(params![id], |row| {
                let tags_str: String = row.get(6)?;
                let archived_int: i64 = row.get(7)?;
                Ok(Contact {
                    id: row.get(0)?,
                    name: row.get(1)?,
                    email: row.get(2)?,
                    phone: row.get(3)?,
                    company: row.get(4)?,
                    notes: row.get(5)?,
                    tags: serde_json::from_str(&tags_str).unwrap_or_default(),
                    archived: archived_int != 0,
                    created_at: row.get(8)?,
                    updated_at: row.get(9)?,
                })
            })
            .optional()?;

        Ok(res)
    }

    pub fn update_contact(
        &self,
        id: &str,
        input: UpdateContactInput,
    ) -> Result<Contact, ProductivityError> {
        let current = self
            .get_contact(id)?
            .ok_or_else(|| ProductivityError::NotFound(format!("Contact {id} not found")))?;

        let new_name = match input.name {
            Some(n) => {
                let trimmed = n.trim().to_string();
                if trimmed.is_empty() {
                    return Err(ProductivityError::Validation(
                        "Contact name cannot be empty".to_string(),
                    ));
                }
                trimmed
            }
            None => current.name,
        };

        let new_email = input.email.or(current.email);
        let new_phone = input.phone.or(current.phone);
        let new_company = input.company.or(current.company);
        let new_notes = input.notes.or(current.notes);
        let new_tags = input.tags.unwrap_or(current.tags);
        let tags_json = serde_json::to_string(&new_tags)?;
        let now = Utc::now().to_rfc3339();

        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        conn.execute(
            r#"
            UPDATE contacts
            SET name = ?1, email = ?2, phone = ?3, company = ?4, notes = ?5, tags_json = ?6, updated_at = ?7
            WHERE id = ?8
            "#,
            params![
                new_name,
                new_email,
                new_phone,
                new_company,
                new_notes,
                tags_json,
                now,
                id
            ],
        )?;

        let updated = Contact {
            id: id.to_string(),
            name: new_name,
            email: new_email,
            phone: new_phone,
            company: new_company,
            notes: new_notes,
            tags: new_tags,
            archived: current.archived,
            created_at: current.created_at,
            updated_at: now,
        };

        drop(conn);
        self.log_audit(
            AuditAction::ProductivityUpdate,
            AuditOutcome::Allowed,
            "contact",
            id,
        );

        Ok(updated)
    }

    pub fn archive_contact(&self, id: &str) -> Result<Contact, ProductivityError> {
        let current = self
            .get_contact(id)?
            .ok_or_else(|| ProductivityError::NotFound(format!("Contact {id} not found")))?;

        let now = Utc::now().to_rfc3339();
        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        conn.execute(
            "UPDATE contacts SET archived = 1, updated_at = ?1 WHERE id = ?2",
            params![now, id],
        )?;

        let updated = Contact {
            archived: true,
            updated_at: now,
            ..current
        };

        drop(conn);
        self.log_audit(
            AuditAction::ProductivityArchive,
            AuditOutcome::Allowed,
            "contact",
            id,
        );

        Ok(updated)
    }

    pub fn unarchive_contact(&self, id: &str) -> Result<Contact, ProductivityError> {
        let current = self
            .get_contact(id)?
            .ok_or_else(|| ProductivityError::NotFound(format!("Contact {id} not found")))?;

        let now = Utc::now().to_rfc3339();
        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        conn.execute(
            "UPDATE contacts SET archived = 0, updated_at = ?1 WHERE id = ?2",
            params![now, id],
        )?;

        let updated = Contact {
            archived: false,
            updated_at: now,
            ..current
        };

        drop(conn);
        self.log_audit(
            AuditAction::ProductivityUnarchive,
            AuditOutcome::Allowed,
            "contact",
            id,
        );

        Ok(updated)
    }

    pub fn list_contacts(&self, include_archived: bool) -> Result<Vec<Contact>, ProductivityError> {
        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        let query = if include_archived {
            "SELECT id, name, email, phone, company, notes, tags_json, archived, created_at, updated_at FROM contacts ORDER BY name ASC"
        } else {
            "SELECT id, name, email, phone, company, notes, tags_json, archived, created_at, updated_at FROM contacts WHERE archived = 0 ORDER BY name ASC"
        };

        let mut stmt = conn.prepare(query)?;
        let rows = stmt.query_map([], |row| {
            let tags_str: String = row.get(6)?;
            let archived_int: i64 = row.get(7)?;
            Ok(Contact {
                id: row.get(0)?,
                name: row.get(1)?,
                email: row.get(2)?,
                phone: row.get(3)?,
                company: row.get(4)?,
                notes: row.get(5)?,
                tags: serde_json::from_str(&tags_str).unwrap_or_default(),
                archived: archived_int != 0,
                created_at: row.get(8)?,
                updated_at: row.get(9)?,
            })
        })?;

        let mut contacts = Vec::new();
        for r in rows {
            contacts.push(r?);
        }
        Ok(contacts)
    }

    pub fn search_contacts(
        &self,
        query: &str,
        include_archived: bool,
    ) -> Result<Vec<Contact>, ProductivityError> {
        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        let pattern = Self::escape_like_pattern(query);

        let sql = if include_archived {
            r#"
            SELECT id, name, email, phone, company, notes, tags_json, archived, created_at, updated_at
            FROM contacts
            WHERE (LOWER(name) LIKE ?1 ESCAPE '\' OR LOWER(COALESCE(email, '')) LIKE ?1 ESCAPE '\' OR LOWER(COALESCE(company, '')) LIKE ?1 ESCAPE '\' OR LOWER(COALESCE(notes, '')) LIKE ?1 ESCAPE '\' OR LOWER(tags_json) LIKE ?1 ESCAPE '\')
            ORDER BY name ASC
            "#
        } else {
            r#"
            SELECT id, name, email, phone, company, notes, tags_json, archived, created_at, updated_at
            FROM contacts
            WHERE archived = 0 AND (LOWER(name) LIKE ?1 ESCAPE '\' OR LOWER(COALESCE(email, '')) LIKE ?1 ESCAPE '\' OR LOWER(COALESCE(company, '')) LIKE ?1 ESCAPE '\' OR LOWER(COALESCE(notes, '')) LIKE ?1 ESCAPE '\' OR LOWER(tags_json) LIKE ?1 ESCAPE '\')
            ORDER BY name ASC
            "#
        };

        let mut stmt = conn.prepare(sql)?;
        let rows = stmt.query_map(params![pattern], |row| {
            let tags_str: String = row.get(6)?;
            let archived_int: i64 = row.get(7)?;
            Ok(Contact {
                id: row.get(0)?,
                name: row.get(1)?,
                email: row.get(2)?,
                phone: row.get(3)?,
                company: row.get(4)?,
                notes: row.get(5)?,
                tags: serde_json::from_str(&tags_str).unwrap_or_default(),
                archived: archived_int != 0,
                created_at: row.get(8)?,
                updated_at: row.get(9)?,
            })
        })?;

        let mut contacts = Vec::new();
        for r in rows {
            contacts.push(r?);
        }
        drop(stmt);
        drop(conn);

        self.log_search_audit("contact", query);

        Ok(contacts)
    }

    // ==========================================
    // EVENTS (AGENDA) CRUD, SEARCH & ARCHIVE
    // ==========================================

    pub fn create_event(&self, input: CreateEventInput) -> Result<Event, ProductivityError> {
        let title = input.title.trim();
        if title.is_empty() {
            return Err(ProductivityError::Validation(
                "Event title cannot be empty".to_string(),
            ));
        }
        if input.start_time.trim().is_empty() {
            return Err(ProductivityError::Validation(
                "Event start_time cannot be empty".to_string(),
            ));
        }

        let id = Uuid::new_v4().to_string();
        let now = Utc::now().to_rfc3339();
        let tags = input.tags.unwrap_or_default();
        let tags_json = serde_json::to_string(&tags)?;
        let all_day = input.all_day.unwrap_or(false);

        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        conn.execute(
            r#"
            INSERT INTO events (id, title, description, location, start_time, end_time, all_day, tags_json, archived, created_at, updated_at)
            VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, 0, ?9, ?10)
            "#,
            params![
                id,
                title,
                input.description,
                input.location,
                input.start_time,
                input.end_time,
                if all_day { 1 } else { 0 },
                tags_json,
                now,
                now
            ],
        )?;

        let event = Event {
            id: id.clone(),
            title: title.to_string(),
            description: input.description,
            location: input.location,
            start_time: input.start_time,
            end_time: input.end_time,
            all_day,
            tags,
            archived: false,
            created_at: now.clone(),
            updated_at: now,
        };

        drop(conn);
        self.log_audit(
            AuditAction::ProductivityCreate,
            AuditOutcome::Allowed,
            "event",
            &id,
        );

        Ok(event)
    }

    pub fn get_event(&self, id: &str) -> Result<Option<Event>, ProductivityError> {
        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        let mut stmt = conn.prepare(
            "SELECT id, title, description, location, start_time, end_time, all_day, tags_json, archived, created_at, updated_at FROM events WHERE id = ?1",
        )?;

        let res = stmt
            .query_row(params![id], |row| {
                let all_day_int: i64 = row.get(6)?;
                let tags_str: String = row.get(7)?;
                let archived_int: i64 = row.get(8)?;
                Ok(Event {
                    id: row.get(0)?,
                    title: row.get(1)?,
                    description: row.get(2)?,
                    location: row.get(3)?,
                    start_time: row.get(4)?,
                    end_time: row.get(5)?,
                    all_day: all_day_int != 0,
                    tags: serde_json::from_str(&tags_str).unwrap_or_default(),
                    archived: archived_int != 0,
                    created_at: row.get(9)?,
                    updated_at: row.get(10)?,
                })
            })
            .optional()?;

        Ok(res)
    }

    pub fn update_event(
        &self,
        id: &str,
        input: UpdateEventInput,
    ) -> Result<Event, ProductivityError> {
        let current = self
            .get_event(id)?
            .ok_or_else(|| ProductivityError::NotFound(format!("Event {id} not found")))?;

        let new_title = match input.title {
            Some(t) => {
                let trimmed = t.trim().to_string();
                if trimmed.is_empty() {
                    return Err(ProductivityError::Validation(
                        "Event title cannot be empty".to_string(),
                    ));
                }
                trimmed
            }
            None => current.title,
        };

        let new_description = input.description.or(current.description);
        let new_location = input.location.or(current.location);
        let new_start_time = match input.start_time {
            Some(st) => {
                let trimmed = st.trim().to_string();
                if trimmed.is_empty() {
                    return Err(ProductivityError::Validation(
                        "Event start_time cannot be empty".to_string(),
                    ));
                }
                trimmed
            }
            None => current.start_time,
        };
        let new_end_time = input.end_time.or(current.end_time);
        let new_all_day = input.all_day.unwrap_or(current.all_day);
        let new_tags = input.tags.unwrap_or(current.tags);
        let tags_json = serde_json::to_string(&new_tags)?;
        let now = Utc::now().to_rfc3339();

        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        conn.execute(
            r#"
            UPDATE events
            SET title = ?1, description = ?2, location = ?3, start_time = ?4, end_time = ?5, all_day = ?6, tags_json = ?7, updated_at = ?8
            WHERE id = ?9
            "#,
            params![
                new_title,
                new_description,
                new_location,
                new_start_time,
                new_end_time,
                if new_all_day { 1 } else { 0 },
                tags_json,
                now,
                id
            ],
        )?;

        let updated = Event {
            id: id.to_string(),
            title: new_title,
            description: new_description,
            location: new_location,
            start_time: new_start_time,
            end_time: new_end_time,
            all_day: new_all_day,
            tags: new_tags,
            archived: current.archived,
            created_at: current.created_at,
            updated_at: now,
        };

        drop(conn);
        self.log_audit(
            AuditAction::ProductivityUpdate,
            AuditOutcome::Allowed,
            "event",
            id,
        );

        Ok(updated)
    }

    pub fn archive_event(&self, id: &str) -> Result<Event, ProductivityError> {
        let current = self
            .get_event(id)?
            .ok_or_else(|| ProductivityError::NotFound(format!("Event {id} not found")))?;

        let now = Utc::now().to_rfc3339();
        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        conn.execute(
            "UPDATE events SET archived = 1, updated_at = ?1 WHERE id = ?2",
            params![now, id],
        )?;

        let updated = Event {
            archived: true,
            updated_at: now,
            ..current
        };

        drop(conn);
        self.log_audit(
            AuditAction::ProductivityArchive,
            AuditOutcome::Allowed,
            "event",
            id,
        );

        Ok(updated)
    }

    pub fn unarchive_event(&self, id: &str) -> Result<Event, ProductivityError> {
        let current = self
            .get_event(id)?
            .ok_or_else(|| ProductivityError::NotFound(format!("Event {id} not found")))?;

        let now = Utc::now().to_rfc3339();
        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        conn.execute(
            "UPDATE events SET archived = 0, updated_at = ?1 WHERE id = ?2",
            params![now, id],
        )?;

        let updated = Event {
            archived: false,
            updated_at: now,
            ..current
        };

        drop(conn);
        self.log_audit(
            AuditAction::ProductivityUnarchive,
            AuditOutcome::Allowed,
            "event",
            id,
        );

        Ok(updated)
    }

    pub fn list_events(&self, include_archived: bool) -> Result<Vec<Event>, ProductivityError> {
        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        let query = if include_archived {
            "SELECT id, title, description, location, start_time, end_time, all_day, tags_json, archived, created_at, updated_at FROM events ORDER BY start_time ASC"
        } else {
            "SELECT id, title, description, location, start_time, end_time, all_day, tags_json, archived, created_at, updated_at FROM events WHERE archived = 0 ORDER BY start_time ASC"
        };

        let mut stmt = conn.prepare(query)?;
        let rows = stmt.query_map([], |row| {
            let all_day_int: i64 = row.get(6)?;
            let tags_str: String = row.get(7)?;
            let archived_int: i64 = row.get(8)?;
            Ok(Event {
                id: row.get(0)?,
                title: row.get(1)?,
                description: row.get(2)?,
                location: row.get(3)?,
                start_time: row.get(4)?,
                end_time: row.get(5)?,
                all_day: all_day_int != 0,
                tags: serde_json::from_str(&tags_str).unwrap_or_default(),
                archived: archived_int != 0,
                created_at: row.get(9)?,
                updated_at: row.get(10)?,
            })
        })?;

        let mut events = Vec::new();
        for r in rows {
            events.push(r?);
        }
        Ok(events)
    }

    pub fn search_events(
        &self,
        query: &str,
        include_archived: bool,
    ) -> Result<Vec<Event>, ProductivityError> {
        let conn = self
            .conn
            .lock()
            .map_err(|e| ProductivityError::Lock(e.to_string()))?;
        let pattern = Self::escape_like_pattern(query);

        let sql = if include_archived {
            r#"
            SELECT id, title, description, location, start_time, end_time, all_day, tags_json, archived, created_at, updated_at
            FROM events
            WHERE (LOWER(title) LIKE ?1 ESCAPE '\' OR LOWER(COALESCE(description, '')) LIKE ?1 ESCAPE '\' OR LOWER(COALESCE(location, '')) LIKE ?1 ESCAPE '\' OR LOWER(tags_json) LIKE ?1 ESCAPE '\')
            ORDER BY start_time ASC
            "#
        } else {
            r#"
            SELECT id, title, description, location, start_time, end_time, all_day, tags_json, archived, created_at, updated_at
            FROM events
            WHERE archived = 0 AND (LOWER(title) LIKE ?1 ESCAPE '\' OR LOWER(COALESCE(description, '')) LIKE ?1 ESCAPE '\' OR LOWER(COALESCE(location, '')) LIKE ?1 ESCAPE '\' OR LOWER(tags_json) LIKE ?1 ESCAPE '\')
            ORDER BY start_time ASC
            "#
        };

        let mut stmt = conn.prepare(sql)?;
        let rows = stmt.query_map(params![pattern], |row| {
            let all_day_int: i64 = row.get(6)?;
            let tags_str: String = row.get(7)?;
            let archived_int: i64 = row.get(8)?;
            Ok(Event {
                id: row.get(0)?,
                title: row.get(1)?,
                description: row.get(2)?,
                location: row.get(3)?,
                start_time: row.get(4)?,
                end_time: row.get(5)?,
                all_day: all_day_int != 0,
                tags: serde_json::from_str(&tags_str).unwrap_or_default(),
                archived: archived_int != 0,
                created_at: row.get(9)?,
                updated_at: row.get(10)?,
            })
        })?;

        let mut events = Vec::new();
        for r in rows {
            events.push(r?);
        }
        drop(stmt);
        drop(conn);

        self.log_search_audit("event", query);

        Ok(events)
    }
}
