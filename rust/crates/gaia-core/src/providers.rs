use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ProviderKind {
    Ollama,
    Openrouter,
    CompatibleCloud,
}

impl ProviderKind {
    pub fn as_str(&self) -> &'static str {
        match self {
            ProviderKind::Ollama => "ollama",
            ProviderKind::Openrouter => "openrouter",
            ProviderKind::CompatibleCloud => "compatible_cloud",
        }
    }

    pub fn requires_confirmation(&self) -> bool {
        match self {
            ProviderKind::Ollama => false,
            ProviderKind::Openrouter | ProviderKind::CompatibleCloud => true,
        }
    }

    pub fn is_external(&self) -> bool {
        self.requires_confirmation()
    }
}

impl std::fmt::Display for ProviderKind {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{}", self.as_str())
    }
}

impl std::str::FromStr for ProviderKind {
    type Err = String;

    fn from_str(s: &str) -> Result<Self, Self::Err> {
        match s {
            "ollama" => Ok(ProviderKind::Ollama),
            "openrouter" => Ok(ProviderKind::Openrouter),
            "compatible_cloud" => Ok(ProviderKind::CompatibleCloud),
            other => Err(format!("Unknown provider kind: {other}")),
        }
    }
}
