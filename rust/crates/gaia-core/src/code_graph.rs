//! Code Graph — index de symboles du dépôt (fonctions/structs/enums Rust,
//! fonctions/components TS) en lecture seule. Stockage par l'appelant ;
//! ici on ne fait que scanner et typer.

use serde::{Deserialize, Serialize};
use std::path::Path;

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct CodeSymbol {
    pub kind: String, // "fn" | "struct" | "enum" | "trait" | "ts_function" | "ts_component"
    pub name: String,
    pub file: String,
    pub line: u32,
}

#[derive(Debug, thiserror::Error)]
pub enum CodeGraphError {
    #[error("Racine introuvable : {0}")]
    NotFound(String),
    #[error("Erreur lecture : {0}")]
    Io(String),
}

/// Scanne récursivement les fichiers *.rs et *.tsx sous `root` et extrait
/// les déclarations de premier niveau par motifs simples.
pub fn scan_symbols(root: &Path) -> Result<Vec<CodeSymbol>, CodeGraphError> {
    if !root.is_dir() {
        return Err(CodeGraphError::NotFound(root.to_string_lossy().to_string()));
    }
    let mut out = Vec::new();
    scan_dir(root, root, &mut out)?;
    out.sort_by(|a, b| a.file.cmp(&b.file).then(a.line.cmp(&b.line)));
    Ok(out)
}

fn scan_dir(root: &Path, dir: &Path, out: &mut Vec<CodeSymbol>) -> Result<(), CodeGraphError> {
    let entries = fs::read_dir(dir).map_err(|e| CodeGraphError::Io(e.to_string()))?;
    for e in entries.flatten() {
        let p = e.path();
        if p.is_dir() {
            // Ignorer dossiers générés / dépendances
            let n = p
                .file_name()
                .map(|s| s.to_string_lossy().to_string())
                .unwrap_or_default();
            if matches!(n.as_str(), "target" | "node_modules" | ".git" | "dist") {
                continue;
            }
            scan_dir(root, &p, out)?;
        } else {
            let ext_ok = p
                .extension()
                .map(|x| x == "rs" || x == "tsx")
                .unwrap_or(false);
            if !ext_ok {
                continue;
            }
            extract_symbols(root, &p, out);
        }
    }
    Ok(())
}

use std::fs;

fn extract_symbols(root: &Path, file: &Path, out: &mut Vec<CodeSymbol>) {
    let Ok(content) = fs::read_to_string(file) else {
        return;
    };
    let rel = file
        .strip_prefix(root)
        .unwrap_or(file)
        .to_string_lossy()
        .to_string();

    for (idx, line) in content.lines().enumerate() {
        let mut t = line.trim_start();
        // Rust : ignorer les modificateurs de visibilité avant le mot-clé.
        for modifier in ["pub(crate) ", "pub(super) ", "pub "] {
            if let Some(rest) = t.strip_prefix(modifier) {
                t = rest;
                break;
            }
        }
        let t = t.trim_start();
        let line_no = idx as u32 + 1;

        // Rust
        for (kw, kind) in [
            ("fn ", "fn"),
            ("struct ", "struct"),
            ("enum ", "enum"),
            ("trait ", "trait"),
        ] {
            if let Some(rest) = t.strip_prefix(kw) {
                if let Some(name) = rest
                    .split(|c: char| !c.is_alphanumeric() && c != '_')
                    .next()
                {
                    if !name.is_empty() {
                        out.push(CodeSymbol {
                            kind: kind.to_string(),
                            name: name.to_string(),
                            file: rel.clone(),
                            line: line_no,
                        });
                    }
                }
                break;
            }
        }

        // TypeScript : export function X( / export function X<
        if let Some(rest) = t.strip_prefix("export function ") {
            if let Some(name) = rest.split(|c: char| c == '(' || c == '<').next() {
                if !name.is_empty() {
                    out.push(CodeSymbol {
                        kind: "ts_function".to_string(),
                        name: name.to_string(),
                        file: rel.clone(),
                        line: line_no,
                    });
                }
            }
        } else if let Some(rest) = t.strip_prefix("export interface ") {
            if let Some(name) = rest
                .split(|c: char| !c.is_alphanumeric() && c != '_')
                .next()
            {
                if !name.is_empty() {
                    out.push(CodeSymbol {
                        kind: "ts_interface".to_string(),
                        name: name.to_string(),
                        file: rel.clone(),
                        line: line_no,
                    });
                }
            }
        }
    }
}
