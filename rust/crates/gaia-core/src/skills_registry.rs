//! Skills registry — lecture seule du dossier skills/ du dépôt.
//! Chaque skill = dossier/SKILL.md avec frontmatter YAML minimal
//! (name, description, category). Aucune écriture, aucune exécution.

use serde::{Deserialize, Serialize};
use std::path::Path;

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct SkillSummary {
    pub name: String,
    pub description: String,
    pub category: Option<String>,
    pub path: String,
}

#[derive(Debug, thiserror::Error)]
pub enum SkillsError {
    #[error("Dossier skills introuvable : {0}")]
    NotFound(String),
    #[error("Erreur lecture : {0}")]
    Io(String),
}

/// Extrait les champs frontmatter (entre --- ---) sans dépendance YAML :
/// clés plates `name:`, `description:`, `category:`.
fn parse_frontmatter(content: &str) -> (Option<String>, Option<String>, Option<String>) {
    let mut name = None;
    let mut desc = None;
    let mut cat = None;
    let mut in_fm = false;
    let mut fm_done = false;
    for line in content.lines() {
        let l = line.trim();
        if l == "---" {
            if in_fm {
                fm_done = true;
                break;
            }
            in_fm = true;
            continue;
        }
        if in_fm {
            if let Some(v) = l.strip_prefix("name:") {
                name = Some(v.trim().to_string());
            } else if let Some(v) = l.strip_prefix("description:") {
                desc = Some(v.trim().to_string());
            } else if let Some(v) = l.strip_prefix("category:") {
                cat = Some(v.trim().to_string());
            }
        }
    }
    let _ = fm_done;
    (name, desc, cat)
}

/// Liste tous les skills valides sous `skills_dir`.
pub fn list_skills(skills_dir: &Path) -> Result<Vec<SkillSummary>, SkillsError> {
    if !skills_dir.is_dir() {
        return Err(SkillsError::NotFound(
            skills_dir.to_string_lossy().to_string(),
        ));
    }

    let mut out = Vec::new();
    let entries = std::fs::read_dir(skills_dir).map_err(|e| SkillsError::Io(e.to_string()))?;
    for entry in entries.flatten() {
        let skill_md = entry.path().join("SKILL.md");
        if !skill_md.is_file() {
            continue;
        }
        let content =
            std::fs::read_to_string(&skill_md).map_err(|e| SkillsError::Io(e.to_string()))?;
        let (name, desc, cat) = parse_frontmatter(&content);
        let folder = entry.file_name().to_string_lossy().to_string();
        out.push(SkillSummary {
            name: name.unwrap_or_else(|| folder.clone()),
            description: desc.unwrap_or_default(),
            category: cat,
            path: folder,
        });
    }
    out.sort_by(|a, b| a.name.cmp(&b.name));
    Ok(out)
}
