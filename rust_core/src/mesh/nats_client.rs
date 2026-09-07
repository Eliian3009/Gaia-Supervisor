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
        // TODO: Implement NATS connection
        Ok(())
    }

    pub fn publish(&self, subject: &str, message: &MeshMessage) -> Result<(), String> {
        // TODO: Implement publish
        Ok(())
    }

    pub fn subscribe(&self, subject: &str) -> Result<(), String> {
        // TODO: Implement subscribe
        Ok(())
    }
}