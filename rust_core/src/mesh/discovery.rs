use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize)]
pub struct DiscoveryResult {
    pub devices: Vec<DeviceInfo>,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct DeviceInfo {
    pub name: String,
    pub ip: String,
    pub port: u16,
    pub role: String,
}

pub struct Discovery;

impl Discovery {
    pub fn new() -> Self {
        Self
    }

    pub fn scan(&self) -> DiscoveryResult {
        // TODO: Implement real discovery
        DiscoveryResult {
            devices: vec![
                DeviceInfo {
                    name: "pc-puissance".to_string(),
                    ip: "10.0.0.1".to_string(),
                    port: 8080,
                    role: "compute".to_string(),
                },
                DeviceInfo {
                    name: "mini-pc".to_string(),
                    ip: "10.0.0.2".to_string(),
                    port: 8000,
                    role: "rag".to_string(),
                },
                DeviceInfo {
                    name: "tablette".to_string(),
                    ip: "10.0.0.10".to_string(),
                    port: 8080,
                    role: "display".to_string(),
                },
                DeviceInfo {
                    name: "iphone".to_string(),
                    ip: "10.0.0.11".to_string(),
                    port: 443,
                    role: "mobile".to_string(),
                },
            ],
        }
    }
}