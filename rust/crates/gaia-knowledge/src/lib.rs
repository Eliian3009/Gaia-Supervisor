pub mod db;
pub mod ffi;
pub mod path_guard;
pub mod types;

pub use db::{KnowledgeDb, KnowledgeError, MAX_FILE_BYTES};
pub use types::*;

/// Rapport d'une indexation + recherche ponctuelle (sans persistance).
#[derive(Debug, Clone, serde::Serialize, serde::Deserialize)]
pub struct SearchPathReport {
    pub workspace: Workspace,
    pub summary: IndexSummary,
    pub hits: Vec<SearchResult>,
}

/// Indexe un dossier (extensions approuvées) en mémoire puis cherche `query`.
pub fn search_path(root: &str, query: &str) -> Result<SearchPathReport, KnowledgeError> {
    let trimmed = query.trim();
    if trimmed.is_empty() {
        return Err(KnowledgeError::Validation(
            "Search query cannot be empty".to_string(),
        ));
    }
    let db = KnowledgeDb::in_memory()?;
    let workspace = db.register_workspace(root, Some("ffi-search".to_string()))?;
    let summary = db.index_workspace(&workspace.id)?;
    let hits = db.search_knowledge(trimmed, Some(&workspace.id))?;
    Ok(SearchPathReport {
        workspace,
        summary,
        hits,
    })
}
