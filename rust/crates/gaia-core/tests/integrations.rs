//! Intégrations : git local (ce dépôt est un repo valide) et config mail absente.

use gaia_core::integrations::{detect_mail_config, git_repo_status};

#[test]
fn detects_this_repo_as_valid_git() {
    // Le crate s'exécute depuis rust/crates/gaia-core ; la racine git est 3 niveaux plus haut.
    let repo = concat!(env!("CARGO_MANIFEST_DIR"), "/../..");
    let status = git_repo_status(repo);
    assert!(status.is_repo);
    assert!(status.branch.as_deref().unwrap_or("").len() > 0);
}

#[test]
fn non_repo_path_is_truthful() {
    let tmp = tempfile::tempdir().unwrap();
    let status = git_repo_status(tmp.path().to_str().unwrap());
    assert!(!status.is_repo);
    assert!(status.branch.is_none());
}

#[test]
fn mail_config_absent_reports_non_disponible() {
    // Sur la CI il n'y a pas de config himalaya — le résultat doit être
    // cohérent : si pas trouvé, detail contient NON DISPONIBLE.
    let status = detect_mail_config();
    if !status.config_found {
        assert!(status
            .detail
            .as_deref()
            .unwrap_or("")
            .contains("NON DISPONIBLE"));
    }
}
