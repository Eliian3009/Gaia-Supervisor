use gaia_audit::AuditLogger;
use gaia_knowledge::{KnowledgeDb, KnowledgeError, MAX_FILE_BYTES};

fn setup_workspace_tree(base: &std::path::Path) -> std::path::PathBuf {
    let workspace = base.join("workspace");
    std::fs::create_dir_all(workspace.join("docs")).expect("create docs dir");
    std::fs::write(
        workspace.join("docs/readme.md"),
        "# Gaia Knowledge\n\nLocal offline copper console knowledge base.",
    )
    .expect("write readme");
    std::fs::write(
        workspace.join("notes.txt"),
        "Explicit workspace registration enables safe indexing.",
    )
    .expect("write notes");
    std::fs::write(workspace.join("secret.exe"), "MZ binary payload").expect("write binary");
    workspace
}

#[test]
fn test_register_workspace_canonicalizes_root() {
    let temp = tempfile::tempdir().expect("tempdir");
    let workspace = setup_workspace_tree(temp.path());

    let nested = workspace.join("docs");
    let db = KnowledgeDb::in_memory().expect("db");
    let registered = db
        .register_workspace(
            nested.to_str().expect("utf8 path"),
            Some("Docs Root".to_string()),
        )
        .expect("register workspace");

    assert!(
        registered.root_path.ends_with("/workspace/docs")
            || registered.root_path.ends_with("\\workspace\\docs")
    );
    assert_eq!(registered.label.as_deref(), Some("Docs Root"));

    let listed = db.list_workspaces().expect("list workspaces");
    assert_eq!(listed.len(), 1);
    assert_eq!(listed[0].id, registered.id);
}

#[test]
fn test_index_approved_text_and_search() {
    let temp = tempfile::tempdir().expect("tempdir");
    let workspace = setup_workspace_tree(temp.path());

    let db = KnowledgeDb::in_memory().expect("db");
    let ws = db
        .register_workspace(workspace.to_str().expect("utf8 path"), None)
        .expect("register");

    let indexed = db
        .index_workspace_file(&ws.id, "docs/readme.md")
        .expect("index readme");
    assert_eq!(indexed.file.relative_path, "docs/readme.md");
    assert!(indexed.content.contains("Gaia Knowledge"));

    let summary = db.index_workspace(&ws.id).expect("index workspace");
    assert!(summary.files_indexed >= 2);
    assert!(summary.bytes_indexed > 0);

    let files = db.list_indexed_files(&ws.id).expect("list indexed");
    assert!(files.iter().any(|f| f.relative_path == "notes.txt"));
    assert!(!files.iter().any(|f| f.file_name == "secret.exe"));

    let results = db
        .search_knowledge("copper console", Some(&ws.id))
        .expect("search");
    assert!(!results.is_empty());
    assert!(
        results[0].snippet.to_lowercase().contains("copper")
            || results[0].relative_path.contains("readme")
    );
}

#[test]
fn test_path_traversal_is_rejected() {
    let temp = tempfile::tempdir().expect("tempdir");
    let workspace = setup_workspace_tree(temp.path());
    let outside = temp.path().join("outside");
    std::fs::create_dir_all(&outside).expect("outside dir");
    std::fs::write(outside.join("secret.txt"), "outside secret").expect("outside file");

    let db = KnowledgeDb::in_memory().expect("db");
    let ws = db
        .register_workspace(workspace.to_str().expect("utf8 path"), None)
        .expect("register");

    let traversal = db.index_workspace_file(&ws.id, "../outside/secret.txt");
    assert!(traversal.is_err());
    match traversal.unwrap_err() {
        KnowledgeError::PathTraversal(_) => {}
        other => panic!("expected PathTraversal, got {other:?}"),
    }

    let absolute = db.index_workspace_file(&ws.id, "/etc/passwd");
    assert!(matches!(absolute, Err(KnowledgeError::PathTraversal(_))));
}

#[cfg(unix)]
#[test]
fn test_symlink_escape_outside_root_is_blocked() {
    use std::os::unix::fs::symlink;

    let temp = tempfile::tempdir().expect("tempdir");
    let workspace = setup_workspace_tree(temp.path());
    let outside = temp.path().join("outside");
    std::fs::create_dir_all(&outside).expect("outside dir");
    std::fs::write(outside.join("secret.txt"), "outside secret via symlink").expect("outside file");

    symlink(
        outside.join("secret.txt"),
        workspace.join("escape-link.txt"),
    )
    .expect("symlink");

    let db = KnowledgeDb::in_memory().expect("db");
    let ws = db
        .register_workspace(workspace.to_str().expect("utf8 path"), None)
        .expect("register");

    let result = db.index_workspace_file(&ws.id, "escape-link.txt");
    assert!(result.is_err());
    match result.unwrap_err() {
        KnowledgeError::PathTraversal(_) => {}
        other => panic!("expected PathTraversal for symlink escape, got {other:?}"),
    }

    let indexed = db.list_indexed_files(&ws.id).expect("list indexed");
    assert!(indexed.is_empty());
}

#[test]
fn test_oversized_and_unapproved_files_are_not_indexed() {
    let temp = tempfile::tempdir().expect("tempdir");
    let workspace = setup_workspace_tree(temp.path());

    let big_path = workspace.join("big.txt");
    let big_content = "x".repeat((MAX_FILE_BYTES + 1) as usize);
    std::fs::write(&big_path, big_content).expect("write big file");

    let db = KnowledgeDb::in_memory().expect("db");
    let ws = db
        .register_workspace(workspace.to_str().expect("utf8 path"), None)
        .expect("register");

    let big_result = db.index_workspace_file(&ws.id, "big.txt");
    assert!(matches!(big_result, Err(KnowledgeError::Validation(_))));

    let exe_result = db.index_workspace_file(&ws.id, "secret.exe");
    assert!(matches!(exe_result, Err(KnowledgeError::Validation(_))));

    let summary = db.index_workspace(&ws.id).expect("index workspace");
    assert_eq!(summary.files_indexed, 2);
    assert!(summary.files_skipped >= 2);
}

#[test]
fn test_search_audit_does_not_leak_raw_query_text() {
    let audit_logger = AuditLogger::in_memory().expect("audit");
    let temp = tempfile::tempdir().expect("tempdir");
    let workspace = setup_workspace_tree(temp.path());

    let db = KnowledgeDb::in_memory()
        .expect("db")
        .with_audit_logger(audit_logger.clone());
    let ws = db
        .register_workspace(workspace.to_str().expect("utf8 path"), None)
        .expect("register");
    db.index_workspace(&ws.id).expect("index");

    let raw_query = "super_confidential_knowledge_query_98765";
    let _ = db.search_knowledge(raw_query, Some(&ws.id));

    let entries = audit_logger
        .query(&Default::default())
        .expect("audit query");
    let search_entries: Vec<_> = entries
        .iter()
        .filter(|e| e.action == gaia_audit::AuditAction::KnowledgeSearch)
        .collect();
    assert_eq!(search_entries.len(), 1);

    let entry = search_entries[0];
    assert_ne!(entry.details.get("entity_id"), Some(raw_query));
    if let Some(entity_id) = entry.details.get("entity_id") {
        assert!(!entity_id.contains(raw_query));
        assert!(entity_id.starts_with("digest:"));
    }
}

#[test]
fn test_index_audit_does_not_store_raw_file_content() {
    let audit_logger = AuditLogger::in_memory().expect("audit");
    let temp = tempfile::tempdir().expect("tempdir");
    let workspace = setup_workspace_tree(temp.path());

    let db = KnowledgeDb::in_memory()
        .expect("db")
        .with_audit_logger(audit_logger.clone());
    let ws = db
        .register_workspace(workspace.to_str().expect("utf8 path"), None)
        .expect("register");

    let indexed = db
        .index_workspace_file(&ws.id, "notes.txt")
        .expect("index file");

    let entries = audit_logger
        .query(&Default::default())
        .expect("audit query");
    let index_entries: Vec<_> = entries
        .iter()
        .filter(|e| e.action == gaia_audit::AuditAction::KnowledgeIndex)
        .collect();
    assert_eq!(index_entries.len(), 1);
    assert_ne!(
        index_entries[0].details.get("content"),
        Some("Explicit workspace registration enables safe indexing.")
    );
    assert_eq!(
        index_entries[0].details.get("entity_id"),
        Some(indexed.file.id.as_str())
    );
}
