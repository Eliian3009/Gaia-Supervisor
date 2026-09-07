use clap::Parser;

/// Gaia-Opal Rust Core — Serveur HTTP pour l'architecture multi-device.
#[derive(Parser, Debug)]
#[command(
    name = "gaia-rust-core",
    about = "Gaia-Opal Rust Core — Mesh, Vector, Security, Persistence",
    long_about = "Serveur HTTP haute performance pour l'écosystème Gaia-Opal.\n\
                  Gère le mesh réseau, la recherche vectorielle, l'authentification\n\
                  JWT et la persistance pour l'architecture 4-device (PC, mini-pc, tablette, iPhone).",
    version = "0.1.0",
    author = "Robartalito"
)]
pub struct Args {
    /// Port d'écoute du serveur HTTP
    #[arg(short, long, default_value_t = 8080, help = "Port d'écoute", value_name = "PORT")]
    pub port: u16,

    /// Adresse d'écoute
    #[arg(short = 'H', long, default_value = "0.0.0.0", help = "Adresse d'écoute", value_name = "ADDR")]
    pub host: String,

    /// Fichier de configuration JSON
    #[arg(short, long, help = "Chemin vers le fichier de config", value_name = "FILE")]
    pub config: Option<String>,

    /// Rôle du nœud dans l'architecture
    #[arg(
        short,
        long,
        default_value = "compute",
        value_enum,
        help = "Rôle du nœud"
    )]
    pub role: NodeRole,

    /// Niveau de log (error, warn, info, debug, trace)
    #[arg(short, long, default_value = "info", value_name = "LEVEL")]
    pub log_level: String,

    /// Désactive le démarrage interactif (pour systemd)
    #[arg(long, help = "Mode non-interactif (systemd)")]
    pub no_interactive: bool,

    /// Affiche la configuration et quitte
    #[arg(long, help = "Affiche la configuration chargée et quitte")]
    pub show_config: bool,
}

#[derive(Debug, Clone, clap::ValueEnum)]
pub enum NodeRole {
    /// PC-Puissance — compute + interface
    Compute,
    /// Mini-PC Omarchy — IA centrale (Gaia-OS + Qdrant + RAG)
    Rag,
    /// Tablette — affichage (calendrier, météo, nouvelles)
    Display,
    /// iPhone — accès distant IA
    Mobile,
}

impl Args {
    pub fn parse() -> Self {
        Parser::parse()
    }

    /// Retourne l'adresse complète `host:port`
    pub fn addr(&self) -> String {
        format!("{}:{}", self.host, self.port)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_args_default() {
        let args = Args::try_parse_from(["gaia-rust-core"]).unwrap();
        assert_eq!(args.port, 8080);
        assert_eq!(args.host, "0.0.0.0");
        assert!(args.config.is_none());
        assert_eq!(args.log_level, "info");
    }

    #[test]
    fn test_args_custom_port() {
        let args = Args::try_parse_from(["gaia-rust-core", "--port", "9090"]).unwrap();
        assert_eq!(args.port, 9090);
    }

    #[test]
    fn test_args_addr() {
        let args = Args::try_parse_from(["gaia-rust-core", "--host", "127.0.0.1", "--port", "8080"]).unwrap();
        assert_eq!(args.addr(), "127.0.0.1:8080");
    }

    #[test]
    fn test_node_role_parse() {
        let args = Args::try_parse_from(["gaia-rust-core", "--role", "rag"]).unwrap();
        match args.role {
            NodeRole::Rag => (),
            _ => panic!("Expected Rag role"),
        }
    }

    #[test]
    fn test_args_config() {
        let args = Args::try_parse_from(["gaia-rust-core", "--config", "gaia.json"]).unwrap();
        assert_eq!(args.config, Some("gaia.json".to_string()));
    }

    #[test]
    fn test_help_flag() {
        let result = Args::try_parse_from(["gaia-rust-core", "--help"]);
        assert!(result.is_err()); // clap returns Err for --help
    }
}