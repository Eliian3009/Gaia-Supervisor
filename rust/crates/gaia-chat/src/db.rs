use crate::types::{ChatMessage, Conversation, MessageRole};
use crate::ChatError;
use chrono::Utc;
use rusqlite::{params, Connection};
use std::path::Path;
use std::sync::{Arc, Mutex};
use uuid::Uuid;

#[derive(Clone)]
pub struct ChatDb {
    conn: Arc<Mutex<Connection>>,
}

impl ChatDb {
    pub fn new(conn: Connection) -> Result<Self, ChatError> {
        let db = Self {
            conn: Arc::new(Mutex::new(conn)),
        };
        db.init_schema()?;
        Ok(db)
    }

    pub fn in_memory() -> Result<Self, ChatError> {
        let conn = Connection::open_in_memory().map_err(|e| ChatError::Db(e.to_string()))?;
        Self::new(conn)
    }

    pub fn open<P: AsRef<Path>>(path: P) -> Result<Self, ChatError> {
        if let Some(parent) = path.as_ref().parent() {
            std::fs::create_dir_all(parent).ok();
        }
        let conn = Connection::open(path).map_err(|e| ChatError::Db(e.to_string()))?;
        Self::new(conn)
    }

    fn init_schema(&self) -> Result<(), ChatError> {
        let conn = self.conn.lock().map_err(|e| ChatError::Db(e.to_string()))?;
        conn.execute_batch(
            r#"
            PRAGMA foreign_keys = ON;
            PRAGMA journal_mode = WAL;

            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                provider TEXT NOT NULL,
                model TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                conversation_id TEXT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                message_digest TEXT,
                created_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages(conversation_id);
            CREATE INDEX IF NOT EXISTS idx_conversations_updated ON conversations(updated_at);
            "#,
        )
        .map_err(|e| ChatError::Db(e.to_string()))?;
        Ok(())
    }

    pub fn create_conversation(
        &self,
        title: &str,
        provider: &str,
        model: &str,
    ) -> Result<Conversation, ChatError> {
        let conn = self.conn.lock().map_err(|e| ChatError::Db(e.to_string()))?;
        let now = Utc::now().to_rfc3339();
        let conv = Conversation {
            id: Uuid::new_v4().to_string(),
            title: title.to_string(),
            provider: provider.to_string(),
            model: model.to_string(),
            created_at: now.clone(),
            updated_at: now,
        };

        conn.execute(
            r#"
            INSERT INTO conversations (id, title, provider, model, created_at, updated_at)
            VALUES (?1, ?2, ?3, ?4, ?5, ?6)
            "#,
            params![
                conv.id,
                conv.title,
                conv.provider,
                conv.model,
                conv.created_at,
                conv.updated_at
            ],
        )
        .map_err(|e| ChatError::Db(e.to_string()))?;

        Ok(conv)
    }

    pub fn get_conversation(&self, id: &str) -> Result<Option<Conversation>, ChatError> {
        let conn = self.conn.lock().map_err(|e| ChatError::Db(e.to_string()))?;
        let mut stmt = conn
            .prepare("SELECT id, title, provider, model, created_at, updated_at FROM conversations WHERE id = ?1")
            .map_err(|e| ChatError::Db(e.to_string()))?;

        let mut rows = stmt
            .query_map(params![id], |row| {
                Ok(Conversation {
                    id: row.get(0)?,
                    title: row.get(1)?,
                    provider: row.get(2)?,
                    model: row.get(3)?,
                    created_at: row.get(4)?,
                    updated_at: row.get(5)?,
                })
            })
            .map_err(|e| ChatError::Db(e.to_string()))?;

        if let Some(res) = rows.next() {
            Ok(Some(res.map_err(|e| ChatError::Db(e.to_string()))?))
        } else {
            Ok(None)
        }
    }

    pub fn list_conversations(&self) -> Result<Vec<Conversation>, ChatError> {
        let conn = self.conn.lock().map_err(|e| ChatError::Db(e.to_string()))?;
        let mut stmt = conn
            .prepare("SELECT id, title, provider, model, created_at, updated_at FROM conversations ORDER BY updated_at DESC")
            .map_err(|e| ChatError::Db(e.to_string()))?;

        let rows = stmt
            .query_map([], |row| {
                Ok(Conversation {
                    id: row.get(0)?,
                    title: row.get(1)?,
                    provider: row.get(2)?,
                    model: row.get(3)?,
                    created_at: row.get(4)?,
                    updated_at: row.get(5)?,
                })
            })
            .map_err(|e| ChatError::Db(e.to_string()))?;

        let mut list = Vec::new();
        for r in rows {
            list.push(r.map_err(|e| ChatError::Db(e.to_string()))?);
        }
        Ok(list)
    }

    pub fn update_conversation_provider_and_model(
        &self,
        id: &str,
        provider: &str,
        model: &str,
    ) -> Result<(), ChatError> {
        let conn = self.conn.lock().map_err(|e| ChatError::Db(e.to_string()))?;
        let now = Utc::now().to_rfc3339();
        conn.execute(
            "UPDATE conversations SET provider = ?1, model = ?2, updated_at = ?3 WHERE id = ?4",
            params![provider, model, now, id],
        )
        .map_err(|e| ChatError::Db(e.to_string()))?;
        Ok(())
    }

    pub fn delete_conversation(&self, id: &str) -> Result<(), ChatError> {
        let conn = self.conn.lock().map_err(|e| ChatError::Db(e.to_string()))?;
        conn.execute("DELETE FROM conversations WHERE id = ?1", params![id])
            .map_err(|e| ChatError::Db(e.to_string()))?;
        Ok(())
    }

    pub fn append_message(
        &self,
        conversation_id: &str,
        role: MessageRole,
        content: &str,
    ) -> Result<ChatMessage, ChatError> {
        let msg = ChatMessage::new(conversation_id, role, content);
        let conn = self.conn.lock().map_err(|e| ChatError::Db(e.to_string()))?;

        conn.execute(
            r#"
            INSERT INTO messages (id, conversation_id, role, content, message_digest, created_at)
            VALUES (?1, ?2, ?3, ?4, ?5, ?6)
            "#,
            params![
                msg.id,
                msg.conversation_id,
                msg.role.to_string(),
                msg.content,
                msg.message_digest,
                msg.created_at
            ],
        )
        .map_err(|e| ChatError::Db(e.to_string()))?;

        let now = Utc::now().to_rfc3339();
        conn.execute(
            "UPDATE conversations SET updated_at = ?1 WHERE id = ?2",
            params![now, conversation_id],
        )
        .ok();

        Ok(msg)
    }

    pub fn list_messages(&self, conversation_id: &str) -> Result<Vec<ChatMessage>, ChatError> {
        let conn = self.conn.lock().map_err(|e| ChatError::Db(e.to_string()))?;
        let mut stmt = conn
            .prepare(
                "SELECT id, conversation_id, role, content, message_digest, created_at FROM messages WHERE conversation_id = ?1 ORDER BY created_at ASC",
            )
            .map_err(|e| ChatError::Db(e.to_string()))?;

        let rows = stmt
            .query_map(params![conversation_id], |row| {
                let id: String = row.get(0)?;
                let conv_id: String = row.get(1)?;
                let role_str: String = row.get(2)?;
                let content: String = row.get(3)?;
                let digest: Option<String> = row.get(4)?;
                let created_at: String = row.get(5)?;

                let role = role_str.parse::<MessageRole>().unwrap_or(MessageRole::User);

                Ok(ChatMessage {
                    id,
                    conversation_id: conv_id,
                    role,
                    content,
                    message_digest: digest,
                    created_at,
                })
            })
            .map_err(|e| ChatError::Db(e.to_string()))?;

        let mut msgs = Vec::new();
        for r in rows {
            msgs.push(r.map_err(|e| ChatError::Db(e.to_string()))?);
        }
        Ok(msgs)
    }
}
