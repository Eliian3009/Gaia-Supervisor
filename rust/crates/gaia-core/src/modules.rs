use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ModuleId {
    Hub,
    Chat,
    Notes,
    Contacts,
    Agenda,
    System,
    Sante,
}

impl ModuleId {
    pub fn as_str(&self) -> &'static str {
        match self {
            ModuleId::Hub => "hub",
            ModuleId::Chat => "chat",
            ModuleId::Notes => "notes",
            ModuleId::Contacts => "contacts",
            ModuleId::Agenda => "agenda",
            ModuleId::System => "system",
            ModuleId::Sante => "sante",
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
                ModuleMetadata {
                    id: ModuleId::Notes,
                    name: "Notes".to_string(),
                    description: "Offline SQLite notes with full-text search and reversible archive".to_string(),
                    route: "notes".to_string(),
                    icon: "file-text".to_string(),
                    enabled: true,
                },
                ModuleMetadata {
                    id: ModuleId::Contacts,
                    name: "Contacts".to_string(),
                    description: "Local address book and contact management".to_string(),
                    route: "contacts".to_string(),
                    icon: "users".to_string(),
                    enabled: true,
                },
                ModuleMetadata {
                    id: ModuleId::Agenda,
                    name: "Agenda".to_string(),
                    description: "Local calendar and schedule management".to_string(),
                    route: "agenda".to_string(),
                    icon: "calendar".to_string(),
                    enabled: true,
                },
                ModuleMetadata {
                    id: ModuleId::System,
                    name: "System".to_string(),
                    description: "Local CPU, memory, disks, OS and process telemetry".to_string(),
                    route: "system".to_string(),
                    icon: "cpu".to_string(),
                    enabled: true,
                },
                ModuleMetadata {
                    id: ModuleId::Sante,
                    name: "Santé".to_string(),
                    description: "Local diagnostics, health classifications and safe remediation guidance".to_string(),
                    route: "sante".to_string(),
                    icon: "activity".to_string(),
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
