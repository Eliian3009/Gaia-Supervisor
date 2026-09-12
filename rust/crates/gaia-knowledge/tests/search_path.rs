//! Recherche ponctuelle sur un dossier (API FFI / Opal).

use gaia_knowledge::search_path;

#[test]
fn search_path_indexes_text_and_finds_query() {
    let temp = tempfile::tempdir().expect("tempdir");
    let root = temp.path().join("ws");
    std::fs::create_dir_all(root.join("docs")).unwrap();
    std::fs::write(
        root.join("docs/readme.md"),
        "Gaia knowledge copper console offline.",
    )
    .unwrap();

    let report = search_path(root.to_str().unwrap(), "copper console").expect("search");
    assert!(report.summary.files_indexed >= 1);
    assert!(!report.hits.is_empty());
    assert!(
        report.hits[0].snippet.to_lowercase().contains("copper")
            || report.hits[0].relative_path.contains("readme")
    );
}

#[test]
fn search_path_rejects_empty_query() {
    let temp = tempfile::tempdir().expect("tempdir");
    let err = search_path(temp.path().to_str().unwrap(), "   ").unwrap_err();
    assert!(err.to_string().to_lowercase().contains("empty") || err.to_string().contains("vide"));
}
