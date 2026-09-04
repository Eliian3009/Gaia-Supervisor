//! Terminal sécurisé — allowlist stricte de commandes en lecture seule.
//!
//! Chaque commande exécutée doit figurer dans l'allowlist, ne produire aucune
//! mutation, et être auditée. Aucune interpolation d'arguments utilisateur dans
//! un shell : les arguments sont validés par motif puis passés séparément.

use serde::{Deserialize, Serialize};
use std::process::Command;

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct TerminalCommand {
    pub program: String,
    pub args: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct TerminalResult {
    pub allowed: bool,
    pub exit_success: bool,
    pub stdout: String,
    pub refusal_reason: Option<String>,
}

/// Allowlist : programme + motifs d'arguments autorisés (lecture seule).
/// Toute commande hors liste est refusée sans exécution.
const ALLOWLIST: &[(&str, &[&str])] = &[
    // Réseau lecture seule
    ("ipconfig", &["/all"]),
    ("route", &["print"]),
    ("netsh", &["wlan", "show", "drivers"]),
    ("netsh", &["wlan", "show", "profiles"]),
    ("netsh", &["advfirewall", "show", "allprofiles", "state"]),
    ("ping", &["-n", "1"]),
    // Linux équivalents
    ("ip", &["addr"]),
    ("ip", &["route"]),
    ("lsblk", &[]),
    (
        "systemctl",
        &["list-units", "--type=service", "--no-legend"],
    ),
    // Système lecture seule
    ("hostname", &[]),
    ("whoami", &[]),
    ("ver", &[]),
    ("uname", &["-a"]),
];

fn is_allowed(cmd: &TerminalCommand) -> bool {
    for (prog, patterns) in ALLOWLIST {
        if cmd.program.eq_ignore_ascii_case(prog) && cmd.args.len() == patterns.len() {
            let ok = cmd
                .args
                .iter()
                .zip(patterns.iter())
                .all(|(a, p)| a.eq_ignore_ascii_case(p));
            if ok {
                return true;
            }
        }
    }
    false
}

/// Exécute une commande si (et seulement si) elle est dans l'allowlist.
pub fn execute(cmd: &TerminalCommand) -> TerminalResult {
    if !is_allowed(cmd) {
        return TerminalResult {
            allowed: false,
            exit_success: false,
            stdout: String::new(),
            refusal_reason: Some(format!(
                "REFUS : '{}' n'est pas dans l'allowlist lecture seule du terminal sécurisé",
                cmd.program
            )),
        };
    }

    match Command::new(&cmd.program).args(&cmd.args).output() {
        Ok(out) => TerminalResult {
            allowed: true,
            exit_success: out.status.success(),
            stdout: String::from_utf8_lossy(&out.stdout).to_string(),
            refusal_reason: None,
        },
        Err(e) => TerminalResult {
            allowed: true,
            exit_success: false,
            stdout: String::new(),
            refusal_reason: Some(format!("Échec lancement : {e}")),
        },
    }
}

#[cfg(test)]
mod tests {
    use super::{is_allowed, TerminalCommand};

    fn command(program: &str, args: &[&str]) -> TerminalCommand {
        TerminalCommand {
            program: program.to_string(),
            args: args.iter().map(|arg| (*arg).to_string()).collect(),
        }
    }

    #[test]
    fn allows_only_the_exact_read_only_systemctl_command() {
        assert!(is_allowed(&command(
            "systemctl",
            &["list-units", "--type=service", "--no-legend"],
        )));
        assert!(!is_allowed(&command(
            "systemctl",
            &["stop", "foo", "--now"]
        )));
    }

    #[test]
    fn refuses_mutating_ipconfig_arguments() {
        assert!(is_allowed(&command("ipconfig", &["/all"])));
        assert!(!is_allowed(&command("ipconfig", &["/release"])));
    }

    #[test]
    fn refuses_non_print_route_arguments() {
        assert!(is_allowed(&command("route", &["print"])));
        assert!(!is_allowed(&command("route", &["delete"])));
    }
}
