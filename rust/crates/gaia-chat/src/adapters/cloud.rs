use crate::credentials::CredentialStore;
use crate::orchestrator::ChatStreamEvent;
use crate::provider::ChatProvider;
use crate::types::ChatRequest;
use crate::ChatError;
use async_trait::async_trait;
use futures_util::StreamExt;
use gaia_core::providers::ProviderKind;
use gaia_trust::ConfirmationAuthority;
use reqwest::header::{HeaderMap, HeaderValue, AUTHORIZATION, CONTENT_TYPE};
use reqwest::Client;
use serde::{Deserialize, Serialize};
use std::sync::Arc;
use tokio_util::sync::CancellationToken;

#[derive(Debug, Clone, Serialize, Deserialize)]
struct CloudMessage {
    role: String,
    content: String,
}

#[derive(Debug, Clone, Serialize)]
struct CloudChatRequestBody {
    model: String,
    messages: Vec<CloudMessage>,
    stream: bool,
    #[serde(skip_serializing_if = "Option::is_none")]
    temperature: Option<f32>,
    #[serde(skip_serializing_if = "Option::is_none")]
    max_tokens: Option<u32>,
}

#[derive(Debug, Clone, Deserialize)]
struct CloudChoiceDelta {
    content: Option<String>,
}

#[derive(Debug, Clone, Deserialize)]
struct CloudChoice {
    delta: Option<CloudChoiceDelta>,
}

#[derive(Debug, Clone, Deserialize)]
#[allow(dead_code)]
struct CloudStreamChunk {
    choices: Option<Vec<CloudChoice>>,
    error: Option<serde_json::Value>,
}

#[derive(Clone)]
pub struct CompatibleCloudAdapter {
    base_url: String,
    model: String,
    enabled: bool,
    client: Client,
    credentials: Arc<dyn CredentialStore>,
}

impl CompatibleCloudAdapter {
    pub fn new(
        base_url: impl Into<String>,
        model: impl Into<String>,
        credentials: Arc<dyn CredentialStore>,
    ) -> Self {
        Self {
            base_url: base_url.into(),
            model: model.into(),
            enabled: false, // Disabled by default
            client: Client::builder().build().unwrap_or_default(),
            credentials,
        }
    }

    pub async fn stream_chat_with_trust<F>(
        &self,
        request: ChatRequest,
        cancel_token: CancellationToken,
        authority: &ConfirmationAuthority,
        on_event: F,
    ) -> Result<String, ChatError>
    where
        F: Fn(ChatStreamEvent) + Send + Sync + 'static,
    {
        if !self.enabled {
            return Err(ChatError::ProviderDisabled(
                "Compatible cloud provider is disabled".to_string(),
            ));
        }

        // Trust=0 Confirmation check
        let token = request.confirmation_token.as_ref().ok_or_else(|| {
            ChatError::ConfirmationRequired(
                "Confirmation token required for Compatible Cloud send".to_string(),
            )
        })?;

        let user_msg = request
            .messages
            .iter()
            .rfind(|m| m.role == crate::types::MessageRole::User)
            .ok_or_else(|| ChatError::InvalidMessage("No user message found".to_string()))?;

        let digest = gaia_core::compute_message_digest(&user_msg.content);

        authority
            .confirm_token(token, &request.conversation_id, "compatible_cloud", &digest)
            .map_err(|e| ChatError::ConfirmationFailed(e.to_string()))?;

        // Exec request
        self.stream_chat_internal(request, cancel_token, on_event)
            .await
    }

    async fn stream_chat_internal<F>(
        &self,
        request: ChatRequest,
        cancel_token: CancellationToken,
        on_event: F,
    ) -> Result<String, ChatError>
    where
        F: Fn(ChatStreamEvent) + Send + Sync + 'static,
    {
        let api_key = self
            .credentials
            .get_credential("compatible_cloud_api_key")?
            .ok_or_else(|| {
                ChatError::Credential(
                    "Compatible Cloud API key not configured in OS credential store".to_string(),
                )
            })?;

        let url = format!("{}/chat/completions", self.base_url.trim_end_matches('/'));

        let mut headers = HeaderMap::new();
        headers.insert(CONTENT_TYPE, HeaderValue::from_static("application/json"));
        headers.insert(
            AUTHORIZATION,
            HeaderValue::from_str(&format!("Bearer {api_key}")).map_err(|_| {
                ChatError::Credential("Invalid Compatible Cloud API key characters".to_string())
            })?,
        );

        let messages: Vec<CloudMessage> = request
            .messages
            .iter()
            .map(|m| CloudMessage {
                role: m.role.to_string(),
                content: m.content.clone(),
            })
            .collect();

        let body = CloudChatRequestBody {
            model: if request.model.is_empty() {
                self.model.clone()
            } else {
                request.model.clone()
            },
            messages,
            stream: true,
            temperature: request.temperature,
            max_tokens: request.max_tokens,
        };

        let response = tokio::select! {
            _ = cancel_token.cancelled() => {
                on_event(ChatStreamEvent::Cancelled { conversation_id: request.conversation_id.clone() });
                return Err(ChatError::Cancelled);
            }
            res = self.client.post(&url).headers(headers).json(&body).send() => {
                res.map_err(|e| ChatError::Network(format!("Compatible Cloud request failed: {e}")))?
            }
        };

        if !response.status().is_success() {
            let status = response.status().as_u16();
            let text = response.text().await.unwrap_or_default();
            // Sanitize text error - never leak api_key
            let sanitized = text.replace(&api_key, "[REDACTED_API_KEY]");
            if status == 401 || status == 403 {
                return Err(ChatError::AuthFailed(format!(
                    "Compatible Cloud authentication error: {sanitized}"
                )));
            }
            return Err(ChatError::HttpError {
                status,
                message: format!("Compatible Cloud HTTP {status}: {sanitized}"),
            });
        }

        let mut stream = response.bytes_stream();
        let mut full_response = String::new();
        let mut buffer = String::new();

        on_event(ChatStreamEvent::Start {
            conversation_id: request.conversation_id.clone(),
            provider: "compatible_cloud".to_string(),
            model: body.model.clone(),
        });

        loop {
            tokio::select! {
                _ = cancel_token.cancelled() => {
                    on_event(ChatStreamEvent::Cancelled { conversation_id: request.conversation_id.clone() });
                    return Err(ChatError::Cancelled);
                }
                item = stream.next() => {
                    match item {
                        Some(Ok(bytes)) => {
                            let text = String::from_utf8_lossy(&bytes);
                            buffer.push_str(&text);

                            while let Some(pos) = buffer.find("\n\n") {
                                let chunk = buffer[..pos].to_string();
                                buffer.drain(..pos + 2);

                                for line in chunk.lines() {
                                    let trimmed = line.trim();
                                    if let Some(data) = trimmed.strip_prefix("data:") {
                                        let data = data.trim();
                                        if data == "[DONE]" {
                                            on_event(ChatStreamEvent::Done {
                                                conversation_id: request.conversation_id.clone(),
                                                full_response: full_response.clone(),
                                            });
                                            return Ok(full_response);
                                        }

                                        if let Ok(parsed) = serde_json::from_str::<CloudStreamChunk>(data) {
                                            if let Some(choices) = parsed.choices {
                                                for choice in choices {
                                                    if let Some(delta) = choice.delta {
                                                        if let Some(content) = delta.content {
                                                            if !content.is_empty() {
                                                                full_response.push_str(&content);
                                                                on_event(ChatStreamEvent::Delta {
                                                                    conversation_id: request.conversation_id.clone(),
                                                                    delta: content,
                                                                });
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                        Some(Err(e)) => {
                            let err_msg = format!("Compatible Cloud stream error: {e}");
                            on_event(ChatStreamEvent::Error {
                                conversation_id: request.conversation_id.clone(),
                                error: err_msg.clone(),
                            });
                            return Err(ChatError::Stream(err_msg));
                        }
                        None => {
                            break;
                        }
                    }
                }
            }
        }

        on_event(ChatStreamEvent::Done {
            conversation_id: request.conversation_id.clone(),
            full_response: full_response.clone(),
        });
        Ok(full_response)
    }
}

#[async_trait]
impl ChatProvider for CompatibleCloudAdapter {
    fn kind(&self) -> ProviderKind {
        ProviderKind::CompatibleCloud
    }

    fn is_enabled(&self) -> bool {
        self.enabled
    }

    fn set_enabled(&mut self, enabled: bool) {
        self.enabled = enabled;
    }

    fn base_url(&self) -> &str {
        &self.base_url
    }

    fn model(&self) -> &str {
        &self.model
    }

    async fn stream_chat<F>(
        &self,
        request: ChatRequest,
        cancel_token: CancellationToken,
        on_event: F,
    ) -> Result<String, ChatError>
    where
        F: Fn(ChatStreamEvent) + Send + Sync + 'static,
    {
        if !self.enabled {
            return Err(ChatError::ProviderDisabled(
                "Compatible cloud provider is disabled".to_string(),
            ));
        }

        if request.confirmation_token.is_none() {
            return Err(ChatError::ConfirmationRequired(
                "Confirmation token required for Compatible Cloud send".to_string(),
            ));
        }

        self.stream_chat_internal(request, cancel_token, on_event)
            .await
    }
}
