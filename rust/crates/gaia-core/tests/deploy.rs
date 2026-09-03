//! Deploy inventory : scan artefacts, parsing fleet, vérité sur
//! deploy_implemented=false.

use gaia_core::deploy::{scan_build_artifacts, scan_fleet_targets};
use std::fs;

#[test]
fn scans_exe_artifacts_and_skips_intermediates() {
    let tmp = tempfile::tempdir().unwrap();
    fs::write(tmp.path().join("gaia-os.exe"), b"MZ").unwrap();
    fs::write(tmp.path().join("build_script_build.exe"), b"MZ").unwrap();
    fs::write(tmp.path().join("notes.txt"), b"not a binary").unwrap();

    let artifacts = scan_build_artifacts(tmp.path());
    assert_eq!(artifacts.len(), 1);
    assert_eq!(artifacts[0].name, "gaia-os.exe");
    assert!(artifacts[0].size_mb.unwrap() < 0.001);
}

#[test]
fn empty_dir_yields_no_artifacts() {
    let tmp = tempfile::tempdir().unwrap();
    assert!(scan_build_artifacts(tmp.path()).is_empty());
}

#[test]
fn parses_fleet_targets_and_ignores_garbage() {
    let tmp = tempfile::tempdir().unwrap();
    let cfg = tmp.path().join("gaia.json");
    fs::write(
        &cfg,
        "fleet = mini-pc1@192.168.1.50\ngarbage line\nfleet=\"bad\"\n",
    )
    .unwrap();
    let targets = scan_fleet_targets(&cfg);
    assert_eq!(targets.len(), 1);
    assert_eq!(targets[0].name, "mini-pc1");
    assert_eq!(targets[0].host, "192.168.1.50");
    assert!(
        targets[0].reachable_hint.is_none(),
        "jamais de ping automatique"
    );
}

#[test]
fn missing_config_yields_no_targets() {
    let tmp = tempfile::tempdir().unwrap();
    assert!(scan_fleet_targets(&tmp.path().join("absent.json")).is_empty());
}
