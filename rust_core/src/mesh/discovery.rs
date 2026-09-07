use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize, Clone, PartialEq)]
pub struct DeviceInfo {
    pub name: String,
    pub ip: String,
    pub port: u16,
    pub role: String,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct DiscoveryResult {
    pub devices: Vec<DeviceInfo>,
}

#[derive(Clone)]
pub struct Discovery;

impl Discovery {
    pub fn new() -> Self {
        Self
    }

    pub fn scan(&self) -> DiscoveryResult {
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

    pub fn find_device(&self, name: &str) -> Option<DeviceInfo> {
        self.scan().devices.into_iter().find(|d| d.name == name)
    }

    pub fn count(&self) -> usize {
        self.scan().devices.len()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_discovery_new() {
        let d = Discovery::new();
        let result = d.scan();
        assert_eq!(result.devices.len(), 4);
    }

    #[test]
    fn test_discovery_pc_puissance() {
        let d = Discovery::new();
        let device = d.find_device("pc-puissance");
        assert!(device.is_some());
        let device = device.unwrap();
        assert_eq!(device.ip, "10.0.0.1");
        assert_eq!(device.port, 8080);
        assert_eq!(device.role, "compute");
    }

    #[test]
    fn test_discovery_mini_pc() {
        let d = Discovery::new();
        let device = d.find_device("mini-pc");
        assert!(device.is_some());
        let device = device.unwrap();
        assert_eq!(device.ip, "10.0.0.2");
        assert_eq!(device.port, 8000);
        assert_eq!(device.role, "rag");
    }

    #[test]
    fn test_discovery_tablette() {
        let d = Discovery::new();
        let device = d.find_device("tablette");
        assert!(device.is_some());
        let device = device.unwrap();
        assert_eq!(device.ip, "10.0.0.10");
        assert_eq!(device.role, "display");
    }

    #[test]
    fn test_discovery_iphone() {
        let d = Discovery::new();
        let device = d.find_device("iphone");
        assert!(device.is_some());
        let device = device.unwrap();
        assert_eq!(device.ip, "10.0.0.11");
        assert_eq!(device.port, 443);
        assert_eq!(device.role, "mobile");
    }

    #[test]
    fn test_discovery_not_found() {
        let d = Discovery::new();
        let device = d.find_device("inexistant");
        assert!(device.is_none());
    }

    #[test]
    fn test_discovery_count() {
        let d = Discovery::new();
        assert_eq!(d.count(), 4);
    }

    #[test]
    fn test_device_info_clone() {
        let d = DeviceInfo {
            name: "test".to_string(),
            ip: "192.168.1.1".to_string(),
            port: 80,
            role: "test".to_string(),
        };
        let cloned = d.clone();
        assert_eq!(d.name, cloned.name);
        assert_eq!(d.ip, cloned.ip);
    }

    #[test]
    fn test_device_info_serialize() {
        let d = DeviceInfo {
            name: "test".to_string(),
            ip: "192.168.1.1".to_string(),
            port: 80,
            role: "test".to_string(),
        };
        let json = serde_json::to_string(&d).unwrap();
        assert!(json.contains("test"));
        assert!(json.contains("192.168.1.1"));
    }

    #[test]
    fn test_device_info_deserialize() {
        let json = r#"{"name":"test","ip":"192.168.1.1","port":80,"role":"test"}"#;
        let d: DeviceInfo = serde_json::from_str(json).unwrap();
        assert_eq!(d.name, "test");
        assert_eq!(d.ip, "192.168.1.1");
        assert_eq!(d.port, 80);
    }
}