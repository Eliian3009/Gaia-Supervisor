use serde::{Deserialize, Serialize};
use thiserror::Error;

#[derive(Debug, Error)]
pub enum ChatError {
    #[error("Provider is disabled: {0}")]
    ProviderDisabled(String),
    #[error("Confirmation required for external provider: {0}")]
    ConfirmationRequired(String),
    #[error("Confirmation failed: {0}")]
    ConfirmationFailed(String),
    #[error("Authentication failed: {0}")]
    AuthFailed(String),
    #[error("Network error: {0}")]
    Network(String),
    #[error("Provider HTTP error (status {status}): {message}")]
    HttpError { status: u16, message: String },
    #[error("Stream error: {0}")]
    Stream(String),
    #[error("Stream was cancelled")]
    Cancelled,
    #[error("Database error: {0}")]
    Db(String),
    #[error("Credential error: {0}")]
    Credential(String),
    #[error("Conversation not found: {0}")]
    ConversationNotFound(String),
    #[error("Invalid message: {0}")]
    InvalidMessage(String),
    #[error("Unknown provider: {0}")]
    UnknownProvider(String),
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum MessageRole {
    System,
    User,
    Assistant,
}

impl std::fmt::Display for MessageRole {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            MessageRole::System => write!(f, "system"),
            MessageRole::User => write!(f, "user"),
            MessageRole::Assistant => write!(f, "assistant"),
        }
    }
}

impl std::str::FromStr for MessageRole {
    type Err = ChatError;
    fn from_str(s: &str) -> Result<Self, Self::Err> {
        match s.to_lowercase().as_str() {
            "system" => Ok(MessageRole::System),
            "user" => Ok(MessageRole::User),
            "assistant" => Ok(MessageRole::Assistant),
            other => Err(ChatError::InvalidMessage(format!(
                "Invalid message role: {other}"
            ))),
        }
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct ChatMessage {
    pub id: String,
    pub conversation_id: String,
    pub role: MessageRole,
    pub content: String,
    pub message_digest: Option<String>,
    pub created_at: String,
}

impl ChatMessage {
    pub fn new(
        conversation_id: impl Into<String>,
        role: MessageRole,
        content: impl Into<String>,
    ) -> Self {
        let content_str = content.into();
        let digest = if role == MessageRole::User {
            Some(gaia_core::compute_message_digest(&content_str))
        } else {
            None
        };
        Self {
            id: uuid::Uuid::new_v4().to_string(),
            conversation_id: conversation_id.into(),
            role,
            content: content_str,
            message_digest: digest,
            created_at: chrono::Utc::now().to_rfc3339(),
        }
    }

    pub fn user(conversation_id: impl Into<String>, content: impl Into<String>) -> Self {
        Self::new(conversation_id, MessageRole::User, content)
    }

    pub fn assistant(conversation_id: impl Into<String>, content: impl Into<String>) -> Self {
        Self::new(conversation_id, MessageRole::Assistant, content)
    }

    pub fn system(conversation_id: impl Into<String>, content: impl Into<String>) -> Self {
        Self::new(conversation_id, MessageRole::System, content)
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Conversation {
    pub id: String,
    pub title: String,
    pub provider: String,
    pub model: String,
    pub created_at: String,
    pub updated_at: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ChatRequest {
    pub conversation_id: String,
    pub messages: Vec<ChatMessage>,
    pub model: String,
    pub confirmation_token: Option<String>,
    pub temperature: Option<f32>,
    pub max_tokens: Option<u32>,
}
