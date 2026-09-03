use crate::db::KnowledgeError;
use std::path::{Component, Path, PathBuf};

pub fn canonicalize_directory(path: &str) -> Result<PathBuf, KnowledgeError> {
    let candidate = Path::new(path.trim());
    if path.trim().is_empty() {
        return Err(KnowledgeError::Validation(
            "Workspace path cannot be empty".to_string(),
        ));
    }

    let canonical = std::fs::canonicalize(candidate).map_err(|e| {
        KnowledgeError::Validation(format!("Cannot canonicalize workspace path: {e}"))
    })?;

    if !canonical.is_dir() {
        return Err(KnowledgeError::Validation(
            "Workspace path must be an existing directory".to_string(),
        ));
    }

    Ok(canonical)
}

pub fn resolve_within_root(root: &Path, relative: &str) -> Result<PathBuf, KnowledgeError> {
    let root_canonical = root
        .canonicalize()
        .map_err(|e| KnowledgeError::Io(format!("Cannot canonicalize workspace root: {e}")))?;

    let rel = Path::new(relative.trim());
    if relative.trim().is_empty() {
        return Err(KnowledgeError::Validation(
            "Relative path cannot be empty".to_string(),
        ));
    }
    if rel.is_absolute() {
        return Err(KnowledgeError::PathTraversal(
            "Absolute paths are not allowed".to_string(),
        ));
    }

    for component in rel.components() {
        match component {
            Component::ParentDir => {
                return Err(KnowledgeError::PathTraversal(
                    "Parent directory traversal is not allowed".to_string(),
                ));
            }
            Component::RootDir | Component::Prefix(_) => {
                return Err(KnowledgeError::PathTraversal(
                    "Absolute paths are not allowed".to_string(),
                ));
            }
            _ => {}
        }
    }

    let joined = root_canonical.join(rel);
    let resolved = joined.canonicalize().map_err(|e| {
        KnowledgeError::Validation(format!("Path does not exist or is inaccessible: {e}"))
    })?;

    if !is_within_root(&root_canonical, &resolved) {
        return Err(KnowledgeError::PathTraversal(
            "Resolved path escapes workspace root".to_string(),
        ));
    }

    Ok(resolved)
}

pub fn is_within_root(root: &Path, candidate: &Path) -> bool {
    let Ok(root_canonical) = root.canonicalize() else {
        return false;
    };
    let Ok(candidate_canonical) = candidate.canonicalize() else {
        return false;
    };
    candidate_canonical.starts_with(&root_canonical)
}
