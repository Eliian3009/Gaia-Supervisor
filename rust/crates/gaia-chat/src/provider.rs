use crate::orchestrator::ChatStreamEvent;
use crate::types::ChatRequest;
use crate::ChatError;
use async_trait::async_trait;
use gaia_core::providers::ProviderKind;
use tokio_util::sync::CancellationToken;

#[async_trait]
pub trait ChatProvider: Send + Sync {
    fn kind(&self) -> ProviderKind;
    fn is_enabled(&self) -> bool;
    fn set_enabled(&mut self, enabled: bool);
    fn requires_confirmation(&self) -> bool {
        self.kind().requires_confirmation()
    }
    fn base_url(&self) -> &str;
    fn model(&self) -> &str;

    async fn stream_chat<F>(
        &self,
        request: ChatRequest,
        cancel_token: CancellationToken,
        on_event: F,
    ) -> Result<String, ChatError>
    where
        F: Fn(ChatStreamEvent) + Send + Sync + 'static;
}
