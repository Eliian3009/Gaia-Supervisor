use crate::adapters::cloud::CompatibleCloudAdapter;
use crate::adapters::ollama::OllamaAdapter;
use crate::adapters::openrouter::OpenRouterAdapter;
use crate::credentials::CredentialStore;
use crate::db::ChatDb;
use crate::provider::ChatProvider;
use crate::types::{ChatRequest, MessageRole};
use crate::ChatError;
use gaia_audit::{AuditAction, AuditEntry, AuditLogger, AuditOutcome, RedactedDetails};
use gaia_core::providers::ProviderKind;
use gaia_trust::ConfirmationAuthority;
use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::str::FromStr;
use std::sync::{Arc, Mutex};
use tokio_util::sync::CancellationToken;

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "type", content = "payload", rename_all = "snake_case")]
pub enum ChatStreamEvent {
    Start {
        conversation_id: String,
        provider: String,
        model: String,
    },
    Delta {
        conversation_id: String,
        delta: String,
    },
    Done {
        conversation_id: String,
        full_response: String,
    },
    Error {
        conversation_id: String,
        error: String,
    },
    Cancelled {
        conversation_id: String,
    },
}

#[derive(Clone)]
pub struct ChatOrchestrator {
    db: Arc<ChatDb>,
    credentials: Arc<dyn CredentialStore>,
    authority: ConfirmationAuthority,
    audit_logger: AuditLogger,
    ollama: Arc<Mutex<Option<OllamaAdapter>>>,
    openrouter: Arc<Mutex<Option<OpenRouterAdapter>>>,
    compatible_cloud: Arc<Mutex<Option<CompatibleCloudAdapter>>>,
    active_cancellations: Arc<Mutex<HashMap<String, CancellationToken>>>,
}

impl ChatOrchestrator {
    pub fn new(
        db: Arc<ChatDb>,
        credentials: Arc<dyn CredentialStore>,
        authority: ConfirmationAuthority,
        audit_logger: AuditLogger,
    ) -> Self {
        Self {
            db,
            credentials,
            authority,
            audit_logger,
            ollama: Arc::new(Mutex::new(None)),
            openrouter: Arc::new(Mutex::new(None)),
            compatible_cloud: Arc::new(Mutex::new(None)),
            active_cancellations: Arc::new(Mutex::new(HashMap::new())),
        }
    }

    pub fn credentials(&self) -> Arc<dyn CredentialStore> {
        self.credentials.clone()
    }

    pub fn db(&self) -> Arc<ChatDb> {
        self.db.clone()
    }

    pub fn authority(&self) -> &ConfirmationAuthority {
        &self.authority
    }

    pub fn audit_logger(&self) -> &AuditLogger {
        &self.audit_logger
    }

    pub fn with_ollama(self, adapter: OllamaAdapter) -> Self {
        *self.ollama.lock().unwrap() = Some(adapter);
        self
    }

    pub fn with_openrouter(self, adapter: OpenRouterAdapter) -> Self {
        *self.openrouter.lock().unwrap() = Some(adapter);
        self
    }

    pub fn with_compatible_cloud(self, adapter: CompatibleCloudAdapter) -> Self {
        *self.compatible_cloud.lock().unwrap() = Some(adapter);
        self
    }

    pub fn cancel_conversation_stream(&self, conversation_id: &str) {
        if let Ok(mut map) = self.active_cancellations.lock() {
            if let Some(token) = map.remove(conversation_id) {
                token.cancel();
            }
        }
    }

    pub async fn send_message<F>(
        &self,
        conversation_id: &str,
        content: &str,
        confirmation_token: Option<String>,
        on_event: F,
    ) -> Result<String, ChatError>
    where
        F: Fn(ChatStreamEvent) + Send + Sync + 'static,
    {
        // 1. Fetch conversation
        let conv = self
            .db
            .get_conversation(conversation_id)?
            .ok_or_else(|| ChatError::ConversationNotFound(conversation_id.to_string()))?;

        let provider_kind = ProviderKind::from_str(&conv.provider)
            .map_err(|_| ChatError::UnknownProvider(conv.provider.clone()))?;

        // 2. Append User message in SQLite
        let _user_msg = self
            .db
            .append_message(conversation_id, MessageRole::User, content)?;

        let digest = gaia_core::compute_message_digest(content);

        // 3. Prepare ChatRequest with history
        let history = self.db.list_messages(conversation_id)?;
        let request = ChatRequest {
            conversation_id: conversation_id.to_string(),
            messages: history,
            model: conv.model.clone(),
            confirmation_token: confirmation_token.clone(),
            temperature: None,
            max_tokens: None,
        };

        // 4. Setup cancellation token
        let cancel_token = CancellationToken::new();
        {
            let mut map = self
                .active_cancellations
                .lock()
                .map_err(|e| ChatError::Db(e.to_string()))?;
            map.insert(conversation_id.to_string(), cancel_token.clone());
        }

        // 5. Route to appropriate provider adapter
        let stream_result = match provider_kind {
            ProviderKind::Ollama => {
                let adapter =
                    self.ollama.lock().unwrap().clone().unwrap_or_else(|| {
                        OllamaAdapter::new("http://127.0.0.1:11434", &conv.model)
                    });

                // Log audit for local send
                let entry = AuditEntry::new_now(
                    Some(conversation_id.to_string()),
                    "ollama",
                    AuditAction::LocalSend,
                    AuditOutcome::Allowed,
                    Some(digest),
                    RedactedDetails::new().with_field("model", &conv.model),
                );
                self.audit_logger.record(&entry).ok();

                adapter.stream_chat(request, cancel_token, on_event).await
            }
            ProviderKind::Openrouter => {
                let adapter = self.openrouter.lock().unwrap().clone().ok_or_else(|| {
                    ChatError::ProviderDisabled("OpenRouter adapter not initialized".to_string())
                })?;

                adapter
                    .stream_chat_with_trust(request, cancel_token, &self.authority, on_event)
                    .await
            }
            ProviderKind::CompatibleCloud => {
                let adapter = self
                    .compatible_cloud
                    .lock()
                    .unwrap()
                    .clone()
                    .ok_or_else(|| {
                        ChatError::ProviderDisabled(
                            "Compatible cloud adapter not initialized".to_string(),
                        )
                    })?;

                adapter
                    .stream_chat_with_trust(request, cancel_token, &self.authority, on_event)
                    .await
            }
        };

        // Remove cancellation token
        if let Ok(mut map) = self.active_cancellations.lock() {
            map.remove(conversation_id);
        }

        // 6. Handle result and persist Assistant message on success
        match stream_result {
            Ok(full_text) => {
                self.db
                    .append_message(conversation_id, MessageRole::Assistant, &full_text)?;
                Ok(full_text)
            }
            Err(e) => Err(e),
        }
    }
}
