use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize)]
pub struct MeshMessage {
    pub sender: String,
    pub payload: String,
    pub timestamp: u64,
}

pub struct NatsClient {
    url: String,
}

impl NatsClient {
    pub fn new(url: &str) -> Self {
        Self { url: url.to_string() }
    }

    pub fn connect(&self) -> Result<(), String> {
        // Connexion NATS (placeholder — nécessite le crate nats)
        // Pour l'instant, simule une connexion réussie
        tracing::info!("NATS: connexion à {} (simulée)", self.url);
        Ok(())
    }

    pub fn publish(&self, subject: &str, message: &MeshMessage) -> Result<(), String> {
        // Publication NATS (placeholder)
        tracing::debug!("NATS: publication sur {} (simulée)", subject);
        let _ = message;
        Ok(())
    }

    pub fn subscribe(&self, subject: &str) -> Result<(), String> {
        // Abonnement NATS (placeholder)
        tracing::debug!("NATS: abonnement à {} (simulé)", subject);
        Ok(())
    }
}