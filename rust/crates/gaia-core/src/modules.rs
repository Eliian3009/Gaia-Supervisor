use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ModuleId {
    Hub,
    Chat,
}

impl ModuleId {
    pub fn as_str(&self) -> &'static str {
        match self {
            ModuleId::Hub => "hub",
            ModuleId::Chat => "chat",
        }
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct ModuleMetadata {
    pub id: ModuleId,
    pub name: String,
    pub description: String,
    pub route: String,
    pub icon: String,
    pub enabled: bool,
}

#[derive(Debug, Clone)]
pub struct ModuleRegistry {
    modules: Vec<ModuleMetadata>,
}

impl Default for ModuleRegistry {
    fn default() -> Self {
        Self {
            modules: vec![
                ModuleMetadata {
                    id: ModuleId::Hub,
                    name: "Hub".to_string(),
                    description: "Gaia-OS Copper Console Command Center".to_string(),
                    route: "hub".to_string(),
                    icon: "command-center".to_string(),
                    enabled: true,
                },
                ModuleMetadata {
                    id: ModuleId::Chat,
                    name: "Chat".to_string(),
                    description: "Trust=0 Offline-first Chat with local/cloud providers".to_string(),
                    route: "chat".to_string(),
                    icon: "message-square".to_string(),
                    enabled: true,
                },
            ],
        }
    }
}

impl ModuleRegistry {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn list(&self) -> &[ModuleMetadata] {
        &self.modules
    }

    pub fn get(&self, id: &ModuleId) -> Option<&ModuleMetadata> {
        self.modules.iter().find(|m| m.id == *id)
    }

    pub fn get_by_slug(&self, slug: &str) -> Option<&ModuleMetadata> {
        self.modules.iter().find(|m| m.route == slug || m.id.as_str() == slug)
    }

    pub fn is_enabled(&self, slug: &str) -> bool {
        self.get_by_slug(slug).map(|m| m.enabled).unwrap_or(false)
    }
}
