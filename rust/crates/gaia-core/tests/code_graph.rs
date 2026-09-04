//! Code Graph : extraction de symboles Rust/TS depuis un arbre temporaire.

use gaia_core::code_graph::scan_symbols;
use std::fs;

#[test]
fn extracts_rust_and_ts_symbols_with_lines() {
    let tmp = tempfile::tempdir().unwrap();
    let src = tmp.path().join("src");
    fs::create_dir_all(&src).unwrap();

    fs::write(
        src.join("lib.rs"),
        "pub struct Gaia {\n    pub x: u32,\n}\n\npub fn compute() -> u32 { 1 }\n",
    )
    .unwrap();

    fs::write(
        src.join("view.tsx"),
        "export function App() {\n  return null;\n}\n\nexport interface Props { a: number }\n",
    )
    .unwrap();

    let symbols = scan_symbols(tmp.path()).expect("scan ok");

    let names: Vec<(&str, &str)> = symbols
        .iter()
        .map(|s| (s.kind.as_str(), s.name.as_str()))
        .collect();
    assert!(names.contains(&("struct", "Gaia")));
    assert!(names.contains(&("fn", "compute")));
    assert!(names.contains(&("ts_function", "App")));
    assert!(names.contains(&("ts_interface", "Props")));

    // Chemin relatif + ligne > 0
    assert!(symbols.iter().all(|s| !s.file.starts_with('/')));
    assert!(symbols.iter().all(|s| s.line >= 1));
}

#[test]
fn skips_target_and_node_modules() {
    let tmp = tempfile::tempdir().unwrap();
    fs::create_dir_all(tmp.path().join("target")).unwrap();
    fs::write(tmp.path().join("target/junk.rs"), "fn junk() {}\n").unwrap();
    fs::write(tmp.path().join("keep.rs"), "fn keep() {}\n").unwrap();

    let symbols = scan_symbols(tmp.path()).unwrap();
    assert_eq!(symbols.len(), 1);
    assert_eq!(symbols[0].name, "keep");
}

#[test]
fn missing_root_is_truthful() {
    assert!(scan_symbols(std::path::Path::new("/absent/xyz")).is_err());
}
