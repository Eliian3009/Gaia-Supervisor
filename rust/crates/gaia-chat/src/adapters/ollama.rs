use crate::orchestrator::ChatStreamEvent;
use crate::provider::ChatProvider;
use crate::types::ChatRequest;
use crate::ChatError;
use async_trait::async_trait;
use futures_util::StreamExt;
use gaia_core::providers::ProviderKind;
use reqwest::Client;
use serde::{Deserialize, Serialize};
use tokio_util::sync::CancellationToken;

#[derive(Debug, Clone, Serialize, Deserialize)]
struct OllamaMessage {
    role: String,
    content: String,
}

#[derive(Debug, Clone, Serialize)]
struct OllamaChatRequestBody {
    model: String,
    messages: Vec<OllamaMessage>,
    stream: bool,
    #[serde(skip_serializing_if = "Option::is_none")]
    options: Option<OllamaOptions>,
}

#[derive(Debug, Clone, Serialize)]
struct OllamaOptions {
    #[serde(skip_serializing_if = "Option::is_none")]
    temperature: Option<f32>,
    #[serde(skip_serializing_if = "Option::is_none")]
    num_predict: Option<u32>,
}

#[derive(Debug, Clone, Deserialize)]
struct OllamaChatStreamResponse {
    #[serde(default)]
    message: Option<OllamaMessage>,
    #[serde(default)]
    done: bool,
    #[serde(default)]
    error: Option<String>,
}

#[derive(Clone)]
pub struct OllamaAdapter {
    base_url: String,
    model: String,
    enabled: bool,
    client: Client,
}

impl OllamaAdapter {
    pub fn new(base_url: impl Into<String>, model: impl Into<String>) -> Self {
        Self {
            base_url: base_url.into(),
            model: model.into(),
            enabled: true, // Ollama local is enabled by default
            client: Client::builder().build().unwrap_or_default(),
        }
    }
}

#[async_trait]
impl ChatProvider for OllamaAdapter {
    fn kind(&self) -> ProviderKind {
        ProviderKind::Ollama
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
                "Ollama is disabled".to_string(),
            ));
        }

        let url = format!("{}/api/chat", self.base_url.trim_end_matches('/'));

        let messages: Vec<OllamaMessage> = request
            .messages
            .iter()
            .map(|m| OllamaMessage {
                role: m.role.to_string(),
                content: m.content.clone(),
            })
            .collect();

        let body = OllamaChatRequestBody {
            model: if request.model.is_empty() {
                self.model.clone()
            } else {
                request.model.clone()
            },
            messages,
            stream: true,
            options: if request.temperature.is_some() || request.max_tokens.is_some() {
                Some(OllamaOptions {
                    temperature: request.temperature,
                    num_predict: request.max_tokens,
                })
            } else {
                None
            },
        };

        let response = tokio::select! {
            _ = cancel_token.cancelled() => {
                on_event(ChatStreamEvent::Cancelled { conversation_id: request.conversation_id.clone() });
                return Err(ChatError::Cancelled);
            }
            res = self.client.post(&url).json(&body).send() => {
                res.map_err(|e| ChatError::Network(format!("Ollama request failed: {e}")))?
            }
        };

        if !response.status().is_success() {
            let status = response.status().as_u16();
            let text = response.text().await.unwrap_or_default();
            return Err(ChatError::HttpError {
                status,
                message: format!("Ollama returned HTTP {status}: {text}"),
            });
        }

        let mut stream = response.bytes_stream();
        let mut full_response = String::new();
        let mut buffer = String::new();

        on_event(ChatStreamEvent::Start {
            conversation_id: request.conversation_id.clone(),
            provider: "ollama".to_string(),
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

                            while let Some(pos) = buffer.find('\n') {
                                let line = buffer[..pos].trim().to_string();
                                buffer.drain(..pos + 1);

                                if line.is_empty() {
                                    continue;
                                }

                                match serde_json::from_str::<OllamaChatStreamResponse>(&line) {
                                    Ok(stream_resp) => {
                                        if let Some(err) = stream_resp.error {
                                            let error_event = ChatStreamEvent::Error {
                                                conversation_id: request.conversation_id.clone(),
                                                error: err.clone(),
                                            };
                                            on_event(error_event);
                                            return Err(ChatError::Stream(err));
                                        }

                                        if let Some(msg) = stream_resp.message {
                                            if !msg.content.is_empty() {
                                                full_response.push_str(&msg.content);
                                                on_event(ChatStreamEvent::Delta {
                                                    conversation_id: request.conversation_id.clone(),
                                                    delta: msg.content,
                                                });
                                            }
                                        }

                                        if stream_resp.done {
                                            on_event(ChatStreamEvent::Done {
                                                conversation_id: request.conversation_id.clone(),
                                                full_response: full_response.clone(),
                                            });
                                            return Ok(full_response);
                                        }
                                    }
                                    Err(_) => {
                                        // Ignore partial / malformed line chunks
                                    }
                                }
                            }
                        }
                        Some(Err(e)) => {
                            let err_msg = format!("Ollama stream chunk error: {e}");
                            on_event(ChatStreamEvent::Error {
                                conversation_id: request.conversation_id.clone(),
                                error: err_msg.clone(),
                            });
                            return Err(ChatError::Stream(err_msg));
                        }
                        None => {
                            // Stream closed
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
