//! Terminal sécurisé : allowlist stricte, refus hors liste, pas de shell.

use gaia_network::secure_terminal::{execute, TerminalCommand};

fn cmd(program: &str, args: &[&str]) -> TerminalCommand {
    TerminalCommand {
        program: program.to_string(),
        args: args.iter().map(|s| s.to_string()).collect(),
    }
}

#[test]
fn allowlisted_readonly_command_runs() {
    // hostname est dans l'allowlist et sans argument.
    let r = execute(&cmd("hostname", &[]));
    assert!(r.allowed, "hostname doit être autorisé");
    if r.exit_success {
        assert!(!r.stdout.is_empty());
    } else {
        // Échec de lancement possible sur certaines CI — doit rester véridique.
        assert!(r.refusal_reason.is_some() || !r.stdout.is_empty());
    }
}

#[test]
fn mutating_command_is_refused_without_execution() {
    // del/format/rm sont hors allowlist : refus avant toute exécution.
    for c in [
        cmd("del", &["C:\\x"]),
        cmd("format", &["C:"]),
        cmd("rm", &["-rf", "/"]),
        cmd("netsh", &["wlan", "connect", "evil"]), // connect n'est PAS allowlisté
        cmd("reg", &["delete", "HKLM"]),
    ] {
        let r = execute(&c);
        assert!(!r.allowed, "{} ne doit pas être autorisé", c.program);
        assert!(r.refusal_reason.as_deref().unwrap().contains("REFUS"));
        assert!(r.stdout.is_empty(), "aucune sortie = jamais exécuté");
    }
}

#[test]
fn argument_injection_is_neutralized() {
    // Tentative d'injection via un argument supplémentaire : longueur != motif => refus.
    let r = execute(&cmd("ipconfig", &["/all", "&", "whoami"]));
    assert!(!r.allowed);
}

#[test]
fn case_insensitive_program_match_only_for_allowlist() {
    // IPCONFIG en majuscules reste accepté (même programme).
    let r = execute(&cmd("IPCONFIG", &["/all"]));
    assert!(r.allowed);
}
