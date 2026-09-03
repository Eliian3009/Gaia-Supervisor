//! Skills registry : parsing frontmatter, tri, dossier manquant = erreur.

use gaia_core::skills_registry::list_skills;
use std::fs;

#[test]
fn parses_frontmatter_and_sorts_by_name() {
    let tmp = tempfile::tempdir().unwrap();
    let root = tmp.path();

    fs::create_dir_all(root.join("zeta")).unwrap();
    fs::write(
        root.join("zeta/SKILL.md"),
        "---\nname: zeta\ndescription: Dernier\ncategory: test\n---\n# Zeta",
    )
    .unwrap();

    fs::create_dir_all(root.join("alpha")).unwrap();
    fs::write(
        root.join("alpha/SKILL.md"),
        "---\nname: alpha\ndescription: Premier\n---\n# Alpha",
    )
    .unwrap();

    // Dossier sans SKILL.md : ignoré
    fs::create_dir_all(root.join("vide")).unwrap();

    let skills = list_skills(root).expect("should list");
    assert_eq!(skills.len(), 2);
    assert_eq!(skills[0].name, "alpha");
    assert_eq!(skills[1].name, "zeta");
    assert_eq!(skills[0].description, "Premier");
    assert_eq!(skills[1].category.as_deref(), Some("test"));
}

#[test]
fn missing_dir_is_truthful_not_found() {
    let err = list_skills(std::path::Path::new("/chemin/absent/xyz"));
    assert!(err.is_err());
}
