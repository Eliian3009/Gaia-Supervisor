//! Contrat JSON FFI (sans ABI C) — réponses {ok, ...} pour Opal/ctypes.

use gaia_create::{dream_seed_json, json_err, json_ok};

#[test]
fn empty_prompt_dream_seed_is_error_json() {
    let v: serde_json::Value = serde_json::from_str(&dream_seed_json("  ")).unwrap();
    assert_eq!(v["ok"], false);
    assert!(v["error"].as_str().unwrap().contains("Prompt"));
}

#[test]
fn same_prompt_yields_same_dream_id() {
    let a: serde_json::Value = serde_json::from_str(&dream_seed_json("cuivre patiné")).unwrap();
    let b: serde_json::Value = serde_json::from_str(&dream_seed_json("cuivre patiné")).unwrap();
    assert_eq!(a["ok"], true);
    assert_eq!(a["dream"]["id"], b["dream"]["id"]);
    assert!(a["dream"]["seed_prompt"]
        .as_str()
        .unwrap()
        .contains("cuivre patiné"));
}

#[test]
fn json_ok_and_err_contract() {
    let ok: serde_json::Value = serde_json::from_str(&json_ok(serde_json::json!({"n": 1}))).unwrap();
    assert_eq!(ok["ok"], true);
    assert_eq!(ok["n"], 1);
    let err: serde_json::Value = serde_json::from_str(&json_err("NON DISPONIBLE")).unwrap();
    assert_eq!(err["ok"], false);
    assert_eq!(err["error"], "NON DISPONIBLE");
}
