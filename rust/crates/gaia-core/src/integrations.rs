//! Intégrations légères : GitHub (repos locaux) et Mail (config IMAP locale).
//!
//! GitHub : lecture d'état git local des repos enregistrés (branche, avance/
//! retard remote). Aucun push, aucune écriture, aucun appel réseau authentifié
//! sans Trust=0.
//! Mail : détection d'une configuration IMAP locale (fichier de config
//! himalaya-style) — jamais d'envoi, jamais de mot de passe lu.

use serde::{Deserialize, Serialize};
use std::process::Command;

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct GitRepoStatus {
    pub path: String,
    pub branch: Option<String>,
    pub ahead: Option<u32>,
    pub behind: Option<u32>,
    pub is_repo: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct MailConfigStatus {
    pub config_found: bool,
    pub imap_host: Option<String>,
    pub smtp_host: Option<String>,
    /// Toujours masqué — jamais le chemin du secret ni sa valeur.
    pub secret_backend: Option<String>,
    pub detail: Option<String>,
}

/// Lit l'état git d'un dépôt local (branch + ahead/behind du tracking).
/// Lecture seule : status/rev-parse uniquement.
pub fn git_repo_status(path: &str) -> GitRepoStatus {
    let run = |args: &[&str]| -> Option<String> {
        let out = Command::new("git")
            .arg("-C")
            .arg(path)
            .args(args)
            .output()
            .ok()?;
        if out.status.success() {
            Some(String::from_utf8_lossy(&out.stdout).trim().to_string())
        } else {
            None
        }
    };

    let is_repo = run(&["rev-parse", "--is-inside-work-tree"]).is_some();
    if !is_repo {
        return GitRepoStatus {
            path: path.to_string(),
            branch: None,
            ahead: None,
            behind: None,
            is_repo: false,
        };
    }

    let branch = run(&["rev-parse", "--abbrev-ref", "HEAD"]);
    // rev-list --left-right --count origin/BRANCH...HEAD
    let counts = branch.as_ref().and_then(|b| {
        run(&[
            "rev-list",
            "--left-right",
            "--count",
            &format!("origin/{b}...HEAD"),
        ])
    });
    let (ahead, behind) = counts
        .and_then(|c| {
            let mut it = c.split_whitespace();
            match (it.next(), it.next()) {
                (Some(b), Some(a)) => Some((a.parse::<u32>().ok(), b.parse::<u32>().ok())),
                _ => None,
            }
        })
        .unwrap_or((None, None));

    GitRepoStatus {
        path: path.to_string(),
        branch,
        ahead,
        behind,
        is_repo: true,
    }
}

/// Détecte une configuration mail locale (himalaya : ~/.config/himalaya/config.toml).
/// Ne lit JAMAIS les secrets — seulement les hôtes déclarés.
pub fn detect_mail_config() -> MailConfigStatus {
    let home = std::env::var("USERPROFILE")
        .or_else(|_| std::env::var("HOME"))
        .unwrap_or_default();
    let candidates = [
        format!("{home}/.config/himalaya/config.toml"),
        format!("{home}/AppData/Roaming/himalaya/config.toml"),
    ];
    for c in &candidates {
        if let Ok(content) = std::fs::read_to_string(c) {
            let imap_host = content.lines().find_map(|l| {
                let l = l.trim();
                if l.starts_with("imap.host") || l.starts_with("host") && l.contains("imap") {
                    l.split('=')
                        .nth(1)
                        .map(|v| v.trim().trim_matches('"').to_string())
                } else {
                    None
                }
            });
            let smtp_host = content.lines().find_map(|l| {
                let l = l.trim();
                if l.contains("smtp") && l.contains("host") {
                    l.split('=')
                        .nth(1)
                        .map(|v| v.trim().trim_matches('"').to_string())
                } else {
                    None
                }
            });
            return MailConfigStatus {
                config_found: true,
                imap_host,
                smtp_host,
                secret_backend: Some("coffre système (référence uniquement)".to_string()),
                detail: Some(format!("config trouvée : {c}")),
            };
        }
    }
    MailConfigStatus {
        config_found: false,
        imap_host: None,
        smtp_host: None,
        secret_backend: None,
        detail: Some("NON DISPONIBLE : aucune configuration mail locale détectée".to_string()),
    }
}
